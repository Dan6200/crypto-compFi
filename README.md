# Multi-Asset Crypto Backtester (Regime-Switching)

A quantitative finance tool built in Python to backtest portfolio strategies across major crypto assets (BTC, ETH, SOL, LTC, XRP) and stablecoins. This program simulates a "Paper Fund" that dynamically adjusts its exposure based on market volatility and trend regimes, specifically optimized for **Binance Perpetual Futures** trading.

## 🚀 Features

- **Dynamic Regime Switching:** Automatically toggles between "Bull" and "Winter" weight allocations based on the 200-day Moving Average.
- **Volatility Targeting:** Uses a 6-month rolling volatility measure to de-risk the portfolio during "Black Swan" events.
- **Yield-Bearing Cash:** Simulates a 10% APY on USDT holdings (Binance Earn/Flexible Staking) to accurately reflect opportunity cost.
- **Advanced Risk Metrics:**
- **Annualized Sharpe Ratio:** Quality score of returns relative to a 10% risk-free hurdle.
- **Maximum Drawdown (MDD):** Measures the "Pain Index" or peak-to-trough loss.
- **Underwater Plot:** Visualizes how long and deep the portfolio stays in the red.
- **Rolling Volatility:** Tracks the "shakiness" of the fund over time.

- **Friction Modeling:** Accounts for trading fees and estimated bid-ask spreads to provide a "Net" performance view.

---

## 🛠️ System Design & Math

### 1. The Sharpe Hurdle

Unlike traditional finance scripts that use , this system benchmarks against a **10% Risk-Free Rate**. This represents the real-world yield available to crypto traders via stablecoin lending.

### 2. Strategy Weights

The program supports complex weight allocations, including **Short Selling** during bear markets:

- **Bull Weights:** High exposure to SOL and BTC.
- **Winter Weights:** Net-short volatility assets while being 130% long on yield-bearing USDT.

### 3. Execution Logic

The backtest uses a daily loop to apply the **State Machine** logic:

1. **Detect Trend:** Is Price > 200-MA?
2. **Check Volatility:** Is 180-day Vol > 100%?
3. **Adjust Weights:** Rebalance and apply transaction "friction" (slippage + fees).

---

## 📊 Dashboard Views

The program generates a multi-page visual report:

- **Page 1: Performance:** Wealth Index, Annualized Returns, Correlation Matrix, and Sharpe Scores.
- **Page 2: Risk:** Underwater Drawdown chart and Max Drawdown comparisons.
- **Page 3: Distribution:** 30-day Rolling Volatility and Return Distribution (to spot "Fat Tails").

---

## 💻 Installation & Usage

### Prerequisites

- Python 3.8+
- Libraries: `pandas`, `numpy`, `yfinance`, `matplotlib`, `scipy`

### Quick Start

```bash
git clone https://github.com/Dan6200/crypto-compFi.git
cd crypto-compFi/backtesting/
python main.py

```

---

## 📝 Roadmap & Future Work

- [ ] **PostgreSQL Integration:** Connect to my [Custom Ethereum Indexer] to use on-chain liquidity depth for more accurate slippage.
- [ ] **Sortino Ratio:** Add downside-only risk measurement to better evaluate short-selling performance.
- [ ] **Live Bot Mode:** Connect to Binance API for real-time regime alerts.
