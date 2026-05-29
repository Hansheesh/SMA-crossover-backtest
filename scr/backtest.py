import os
import math
import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt

TICKER = input("What is the ticker symbol of the stock you would like to search?")
START_DATE = input("Start date in this format year-month-date: ")
END_DATE = input("End date in this format year-month-date: ")
SHORT_WINDOW = 20
LONG_WINDOW = 50
INITIAL_CAPITAL = int(input("What is your starting portfolio value? "))
COMMISSION = 0.001

# creates output folder if it does not already exist
os.makedirs("outputs", exist_ok=True) 

# download historical data of that particular stock
data = yf.download( 
    TICKER,
    start = START_DATE,
    end = END_DATE,
    auto_adjust = True # adjust prices for splits / dividends
)

# checks if columns are multi-level
# This is important as somtimes data.columns can be a MultiIndex with multiple levels 
# and not a normal one-level list of column names

# A MultiIndex is a hierarchical index where each label can have more than one level 
# --> pandas provide get_level_values(level) specifically to pull out one chosen level from it
# --> simplifies the column structure
if isinstance(data.columns, pd.MultiIndex):

    # extracts just only one level from that structure into a regular Index. 
    data.columns = data.columns.get_level_values(0) #

# keep only Close price, remove missing rows -> make safe copy
data = data[["Close"]].dropna().copy()

data["SMA_short"] = data["Close"].rolling(SHORT_WINDOW).mean() # short rolling avg 
data["SMA_long"] = data["Close"].rolling(LONG_WINDOW).mean() # long rolling avg

# Initialize single column with 0 = no long position
data["signal"] = 0

# Only start generating signals after enough data exists
data.loc[data.index[LONG_WINDOW:], "signal"] = (

    # buy when short SMA > long SMA (LOGIC)
    data["SMA_short"].iloc[LONG_WINDOW:] > data["SMA_long"].iloc[LONG_WINDOW:]

).astype(int) # converts True/False into 1/0

# Today's position is based on yesterday's signal
# We enter the trade today, not yesterday
# -> we need to shift signal by 1 day to avoid bias
data["position"] = data["signal"].shift(1).fillna(0)

# 1 whenever a buy or sell switch happens else 0
data["trade"] = data["signal"].diff().abs().fillna(0)

# daily stock return
data["market_return"] = data["Close"].pct_change().fillna(0)

# daily strategy return
data["strategy_return"] = (

    # market returns when in positions subtract the commission when a trade happens
    data["position"] * data["market_return"] - data["trade"] * COMMISSION
)

# We want to turn daily returns into a running portfolio value over time
# The key idea is compounding INSTEAD of adding returns
# You multiply the portfolio by each day's growth factor
# cumprod means cumulative product: day 1(1.02), day 2(1.02 * 0.99)

# buy and hold portfolio value
data["buy_hold_equity"] = INITIAL_CAPITAL * (1 + data["market_return"]).cumprod()

# SMA strategy portfolio value
data["strategy_equity"] = INITIAL_CAPITAL * (1 + data["strategy_return"]).cumprod()

# updating the highest portfolio value seen so far
data["rolling_peak"] = data["strategy_equity"].cummax() 

# The code below shows how far the portfolio has fallen from its best point so far
# E.g. if portfolio grows to 12,000 and later drops to 9,600, the drawdown = -0.20
# this MATTERS because a strategy can still end with a good final return but suffers a very painful drop in the middle
# Total return tells you how much you made
# Drawdown tell syou how bad things got before recovery
# Max drawdown tells you the worst loss an investor would have to sit through
data["drawdown"] = data["strategy_equity"] / data["rolling_peak"] - 1

# points where strategy enters long (buy)
# this means today's signal is 1 but yesterday's signal was 0
buy_signals = data[(data["signal"] == 1 ) & (data["signal"].shift(1) == 0)] 

# points where strategy enters short (sell)
# this means today's signal is 0 but yesterday's signal was 1
sell_signals = data[(data["signal"] == 0) & (data["signal"].shift(1) == 1)]

# take the last/ final portfolio value of SMA strategy over time at the end of the backtest
total_return = data["strategy_equity"].iloc[-1] / INITIAL_CAPITAL - 1

# take the last/ final portfolio value of BUY & HOLD strategy over time at the end of the backtest
buy_hold_return = data["buy_hold_equity"].iloc[-1] / INITIAL_CAPITAL - 1

# converts the total return into an annualized return ( 20% return over 5 monthts is not the same as 20% return over 5 years)
# len(data) is the number of trading days in your dataset
# 252 is the usual approximation of the number of trading days in one year
# 252 / len(data) adjust the growth to 1 year scale
ann_return = (1 + total_return) ** (252/ len(data)) - 1

# we want to calculate the annulized volatility.
# Volatility is the standard deviation, and the standard deviation is the square root of variance
# -> so the T-day votality is the product of the square root of T days and the standard deviation
ann_vol = data["strategy_return"].std() * np.sqrt(252)

# Sharpe ratio measures return relative to risk
# Here, "risk" is represented by volatility
# so you divide annualized return by annualized volatility
# Higher Sharpe ratio usually mean better risk_adjusted performance
sharpe = ann_return / ann_vol if ann_vol != 0 else np.nan

# worst drawdown (most negative value via min())
max_drawdown = data["drawdown"].min() 

# counts the number of trades made via a signal change
num_trades = int(data["trade"].sum())

# create a table of summary metrics
metrics = pd.DataFrame({
    "metric": [
        "ticker",
        "start_date",
        "end_date",
        "short_window",
        "long_window",
        "initial_capital",
        "commission",
        "strategy_total_return",
        "buy_hold_return",
        "annualized_return",
        "annualized_volatility",
        "sharpe_ratio",
        "max_drawdown",
        "number_of_trades",
        "final_equity"
    ],
    # some values are rounded for readability
    "value": [
        TICKER,                           # ticker used
        START_DATE,                       # start date
        END_DATE,                         # end date
        SHORT_WINDOW,                     # short SMA window
        LONG_WINDOW,                      # long SMA window
        INITIAL_CAPITAL,                  # starting money
        COMMISSION,                       # commission assumption
        round(total_return, 6),           # total return rounded 
        round(buy_hold_return, 6),        # buy-and-hold return rounded
        round(ann_return, 6),             # annualized return rounded
        round(ann_vol, 6),                # annualized volatility rounded
        round(sharpe, 6) if not math.isnan(sharpe) else np.nan,  # Sharpe ratio if valid
        round(max_drawdown, 6),           # max drawdown rounded
        num_trades,                       # number of trades
        round(data["strategy_equity"].iloc[-1], 2)  # final portfolio value
    ]
})

# save metric table to CSV file in the outputs folder
metrics.to_csv("outputs/metrics.csv", index=False)

plt.figure(figsize=(14, 7))                                      # create first chart
plt.plot(data.index, data["Close"], label="Close", alpha=0.7)    # plot closing price
plt.plot(data.index, data["SMA_short"], label=f"SMA {SHORT_WINDOW}", linewidth=1.5)  # plot short SMA
plt.plot(data.index, data["SMA_long"], label=f"SMA {LONG_WINDOW}", linewidth=1.5)    # plot long SMA
plt.scatter(buy_signals.index, buy_signals["Close"], marker="^", s=100, label="Buy", color="green")   # mark buy signals
plt.scatter(sell_signals.index, sell_signals["Close"], marker="v", s=100, label="Sell", color="red") # mark sell signals
plt.title(f"{TICKER} SMA Crossover Signals")   # chart title
plt.xlabel("Date")                             # x-axis label
plt.ylabel("Price")                            # y-axis label
plt.legend()                                   # show legend
plt.grid(alpha=0.3)                            # light grid
plt.tight_layout()                             # reduce clipping
plt.savefig("outputs/price_signals.png", dpi=200)  # save chart as PNG
plt.close()                                    # close figure

plt.figure(figsize=(14, 7))                                       # create second chart
plt.plot(data.index, data["strategy_equity"], label="Strategy Equity", linewidth=2)   # plot SMA portfolio value
plt.plot(data.index, data["buy_hold_equity"], label="Buy & Hold", linewidth=2, alpha=0.8)  # plot benchmark
plt.title(f"{TICKER} Strategy vs Buy & Hold")  # chart title
plt.xlabel("Date")                             # x-axis label
plt.ylabel("Portfolio Value")                  # y-axis label
plt.legend()                                   # show legend
plt.grid(alpha=0.3)                            # light grid
plt.tight_layout()                             # reduce clipping
plt.savefig("outputs/equity_curve.png", dpi=200)  # save chart as PNG
plt.close()                                    # close figure

print(metrics)  # print summary metrics in terminal
print("\nFiles saved to outputs/: metrics.csv, price_signals.png, equity_curve.png")  # confirmation message