import yfinance as yf
def get_stock_price(ticker):
    return yf.download(ticker, period="2y", interval="1d")