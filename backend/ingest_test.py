from backend.app.config import settings
from backend.app.pipelines.data_ingestion import fetch_data

all_tickers = settings.DEFAULT_TICKERS + settings.DEFAULT_CRYPTO + settings.DEFAULT_FOREX
for t in all_tickers:
    try:
        df = fetch_data(t)
        print(f"{t} rows {len(df)} cols {list(df.columns)}")
    except Exception as e:
        print(f"{t} ERROR {e}")
