import pandas as pd
NASDAQ_URL="https://www.nasdaqtrader.com/dynamic/symdir/nasdaqlisted.txt"; OTHER_URL="https://www.nasdaqtrader.com/dynamic/symdir/otherlisted.txt"
def load_tickers():
    n=pd.read_csv(NASDAQ_URL, sep="|").iloc[:-1][["Symbol","Security Name"]]
    o=pd.read_csv(OTHER_URL, sep="|").iloc[:-1][["ACT Symbol","Security Name"]].rename(columns={"ACT Symbol":"Symbol"})
    return pd.concat([n,o], ignore_index=True).dropna().drop_duplicates(subset="Symbol").sort_values("Security Name")