import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Add a "Normal Distribution" curve for comparison
from scipy.stats import norm


# 1. Fetch Data
tickers = ["BTC-USD", "ETH-USD", "LTC-USD", "XRP-USD", "SOL-USD", "USDT-USD"]
data = yf.download(tickers, start="2021-01-01", end="2022-07-01")["Close"]
returns = data.pct_change().dropna()

# 2. We inject the 10% annual yield into the daily USDT returns immediately
usdt_yield_daily = 0.07 / 365
returns["USDT-USD"] = returns["USDT-USD"] + usdt_yield_daily

# 3. Set weights (Static):
# weights = np.array([-0.1, -0.1, -0.1, -0.1, 1.3, 0.1])
# returns["Portfolio"] = returns.dot(weights)

# 3. Set weights (Dynamic):
# --- 1. SETUP REGIME INDICATORS ---
# 200-Day Moving Average for Trend
ma_200 = data.rolling(window=200).mean()
# 180-Day (6 month) Annualized Volatility
vol_180 = returns.rolling(window=180).std() * np.sqrt(365)

# --- 2. DEFINE YOUR WEIGHT SETS ---
weights_bull = np.array([0.25, 0.25, 0.10, 0.25, 0.05, 0.10]) # Long-heavy
weights_winter = np.array([-0.1, -0.1, -0.1, -0.1, 1.3, 0.1]) # Your Short strategy

# --- 3. THE BACKTEST LOOP ---
backtest_returns = []

# We start from day 200 so the indicators are ready
for i in range(200, len(returns)):
    current_date = returns.index[i]
    
    # REGIME DETECTION: Is BTC above its 200-day MA?
    # (Using BTC as the market anchor)
    if data['BTC-USD'].iloc[i] > ma_200['BTC-USD'].iloc[i]:
        current_weights = weights_bull
    else:
        current_weights = weights_winter
        
    # APPLY VOLATILITY CAP: 
    # If portfolio vol is too high, move 50% of the risky weights to USDT
    if vol_180['BTC-USD'].iloc[i] > 1.20: # 120% Vol hurdle
        current_weights = current_weights * 0.5
        current_weights[4] += 0.5 # Add the 50% safety back to USDT (index 4)
    
    # Calculate daily return for this specific day with these specific weights
    daily_ret = returns.iloc[i, :6].dot(current_weights)
    backtest_returns.append(daily_ret)

# Convert to Series for Page 1 & 2
returns["Portfolio"] = pd.Series(backtest_returns, index=returns.index[200:])

# 4. Cummalative Wealth Index
initial_investment = 1000
wealth_index = initial_investment * (1 + returns).cumprod()

# 5. Calculate Annualized Returns (Compounded)
# Formula: ((Total Return + 1) ^ (365 / days)) - 1
days_passed = len(returns)
total_returns = (1 + returns).prod() - 1
annualized_returns = (1 + total_returns) ** (365 / days_passed) - 1

# 6. Annualized Sharpe Ratio
# Note: Use 0.10 (10%) as a decimal for calculations
rf_annual = 0.10
rf_daily = rf_annual / 365
excess_returns = returns - rf_daily
sharpe = (excess_returns.mean() / excess_returns.std()) * np.sqrt(365)

# 5. Correlation Matrix
corr_matrix = returns.drop(columns=["Portfolio"]).corr()

# 6. Visualizations
plt.style.use("dark_background")
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(18, 14))

# --- Plot 1: Wealth Index ---
for column in wealth_index.columns:
    if column == "Portfolio":
        wealth_index[column].plot(ax=ax1, linewidth=3, zorder=10)
    else:
        wealth_index[column].plot(ax=ax1, linewidth=0.5, zorder=1)
ax1.set_title("Wealth Index (Growth of $1k incl. 10% USDT Yield)", color="cyan", pad=15)
ax1.grid(alpha=0.1)

# --- Plot 2: Correlation Heatmap ---
cax = ax2.imshow(corr_matrix, cmap="RdYlGn", aspect="auto")
fig.colorbar(cax, ax=ax2)
ax2.set_xticks(np.arange(len(corr_matrix.columns)))
ax2.set_yticks(np.arange(len(corr_matrix.columns)))
ax2.set_xticklabels(corr_matrix.columns, rotation=45)
ax2.set_yticklabels(corr_matrix.columns)
ax2.set_title("Asset Correlation Matrix", color="cyan")

# --- Label the Heatmap with correletion coefficient ---
for i in range(len(corr_matrix.columns)):
    for j in range(len(corr_matrix.columns)):
        ax2.text(
            j,
            i,
            f"{corr_matrix.iloc[i, j]:.2f}",
            ha="center",
            va="center",
            color="black",
            fontweight="bold",
        )

# --- Plot 3: Annualized Returns (REPLACED DAILY) ---
ann_rets_sorted = (annualized_returns * 100).sort_values()
colors_ret = ["gold" if x == "Portfolio" else "grey" for x in ann_rets_sorted.index]
bars3 = ax3.barh(ann_rets_sorted.index, ann_rets_sorted.values, color=colors_ret)
ax3.bar_label(bars3, fmt="%.1f%%", padding=5, color="white", fontweight="bold")
ax3.set_title("Annualized Return (%) - Compounded", color="cyan", fontsize=14)
ax3.axvline(0, color="white", linewidth=0.8)

# --- Plot 4: Sharpe Ratio with LABELS ---
sharpe_sorted = sharpe.sort_values()
colors = ["gold" if x == "Portfolio" else "grey" for x in sharpe_sorted.index]
bars = ax4.barh(sharpe_sorted.index, sharpe_sorted.values, color=colors)

# Adding the labels
ax4.bar_label(bars, fmt="%.2f", padding=5, color="white", fontweight="bold")
ax4.set_title("Annualized Sharpe Ratio (Target > 1.0)", color="cyan")
ax4.axvline(0, color="white", linewidth=0.8)

plt.tight_layout()
plt.show()

# --- CALCULATIONS FOR PAGE 2 ---

# 1. Calculate Drawdowns
# Drawdown = (Current Value / Running Maximum) - 1
cumulative_wealth = (1 + returns).cumprod()
running_max = cumulative_wealth.cummax()
drawdowns = (cumulative_wealth / running_max) - 1
max_drawdown = drawdowns.min()  # The worst point for each asset
mdd_stats = (drawdowns.min() * 100).sort_values(ascending=False)

# Volatility
rolling_vol = returns.rolling(window=30).std() * np.sqrt(365)

# --- 2. THE 2x2 GRID VIEW ---
fig_risk, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(20, 14))
plt.style.use("dark_background")

# TOP LEFT: Underwater Plot
for column in drawdowns.columns:
    if column == "Portfolio":
        # Make the Portfolio stand out
        drawdowns[column].plot(
            ax=ax1,
            color="gold",
            linewidth=3,
            label="Portfolio",
            zorder=10,  # Bring to front
        )
        # Add the shaded area only for portfolio
        ax1.fill_between(drawdowns.index, 0, drawdowns[column], color="gold", alpha=0.2)
    else:
        # Make other assets "background noise"
        drawdowns[column].plot(ax=ax1, alpha=0.3, linewidth=1, zorder=1)
ax1.fill_between(
    drawdowns.index,
    0,
    drawdowns["Portfolio"],
    color="gold",
    alpha=0.2,
    label="Portfolio Area",
)
ax1.set_title(
    "Underwater Plot: Percentage Drop from All-Time High", color="cyan", fontsize=14
)
ax1.set_ylabel("Drop from Peak (%)")
ax1.grid(alpha=0.1)
ax1.legend(loc="lower left", ncol=3)

# TOP RIGHT: Rolling Volatility
rolling_vol.drop(columns=["Portfolio"]).plot(ax=ax2, alpha=0.3, linestyle="--")
rolling_vol["Portfolio"].plot(ax=ax2, color="gold", linewidth=3, label="Portfolio")
ax2.set_title("30-Day Rolling Volatility", color="cyan", fontsize=14)
ax2.set_ylabel("Annualized Vol")
ax2.legend(loc="upper right", fontsize="small")

# BOTTOM LEFT: Max Drwdown Comparison
colors_mdd = ["gold" if x == "Portfolio" else "crimson" for x in mdd_stats.index]
bars_mdd = ax3.barh(mdd_stats.index, mdd_stats.values, color=colors_mdd)
ax3.bar_label(bars_mdd, fmt="%.1f%%", padding=5, color="white", fontweight="bold")
ax3.set_title("Maximum Drawdown (Worst Case)", color="cyan", fontsize=14)
ax3.axvline(0, color="white", linewidth=0.8)

# BOTTOM RIGHT: Return Distribution
portfolio_pct = returns["Portfolio"] * 100
ax4.hist(portfolio_pct, bins=50, color="gold", alpha=0.6, density=True)
# Add Normal Curve
mu, std = portfolio_pct.mean(), portfolio_pct.std()
x = np.linspace(portfolio_pct.min(), portfolio_pct.max(), 100)
ax4.plot(x, norm.pdf(x, mu, std), color="white", linestyle=":", label="Normal")
ax4.set_title("Portfolio Return Shape", color="cyan", fontsize=14)
ax4.set_xlabel("Daily Return %")

plt.tight_layout()
plt.show()
