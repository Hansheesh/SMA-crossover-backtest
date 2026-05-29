# SMA Crossover Backtest

This project implements a Simple Moving Average (SMA) crossover trading strategy in Python and compares its performance against a buy-and-hold benchmark

## Project Goal

The goal of this project is to:
- Learn how a basic-terend following strategy works
- Backtest the strategy on historical stock data
- Compare the strategy against simply buying and holding the stock
- Visualize trading signals and portfolio perfomance

## The Strategy

The strategy uses:
- A 20 day SMA as the short term trend indicator
- A 50 day SMA as the long term trend indicator

## Tools Ssed

- Python
- pandas
- numpy
- yfinance
- matplotlib

## Project Structure

sma-crossover-backtest/
│
├── main.py
├── README.md
├── requirements.txt
└── outputs/
    ├── metrics.csv
    ├── price_signals.png
    └── equity_curve.png

## How It Works
1. Download historical daata using 'yfinance'
2. Compute the 20-day and 50-day simple moving averages
3. Generate buy and sell signals based on crossover points
4. Calculate strategy returns and buy-and-hold returns
5. Plot:
- SMA crossover signals (buy & sell)
- Strategy equity vs buy-and-hold equity
6. Save summary metrics to a CSV file

## Installation

Clone this repository:
git clone https://github.com/hansheeesh/sma-crossover-backtest.git
cd sma-crossover-backtest

Install the required packages:

pip install -r requirements.txt

## How To Run

Run the Python Script:

python main.py

You will be prompted to enter:
- stock ticker
- start date
- end date
- initial portfoliio value

Example input:

Ticker: AAPL
Start date: 2020-01-01
End date: 2025-01-01
Initial capital: 10000

## Outputs

The program generates the following files inside the 'outputs/' folder:

- 'price_signals.png' -> stock price with SMA 20, SMA 50, and buy/sell markers
- 'equity_curve.png' -. strategy equity curve compared with buy-and-hold
- 'metrics.csv' -> summary performance metrics such as return, volatility, sharpe ratio, drawdown, and number of trades

## Example Interpretations

For the AAPL backtest from 2020 to 2025:
- The strategy generated multiple buy and sell signals across the full period
- The strategy reduced downside exposure during some falling periods
- However, buy-and-hold acheived a much higher final portfolio value over the same period

This suggests that while SMA crossover strategies can help manage downside risk, they may underperform in strong long-term uptrends where simply holding the stock captures more of the gains.

## Limitations

This is a simple educational backtest, so it has several limitations:
- fixed SMA windows only
- one simple comission assumption
- no slippage
- long-only strategy
- no parameter optimization
- no multi-stock portfolio testing

## Future Improvements?

Possible next steps:
- test different SMA window combinations
- add more stocks or ETFs
- include performance tables and more metrics
- compare multiple strategies
- build an interactive dashboard version

## Disclaimer

This project is for educational purposes only and does not constitue financial advice

## Author

Created by Hanson Tan Jun Xiang