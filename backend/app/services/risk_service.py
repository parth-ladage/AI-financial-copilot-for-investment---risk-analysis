"""
Risk analysis service — wraps the risk engine modules.
"""

from __future__ import annotations

import logging
import numpy as np
import yfinance as yf

from backend.app.models.schemas import RiskMetricsOut
from backend.app.pipelines.data_ingestion import fetch_data
from risk_engine.var_calculator import historical_var, parametric_var
from risk_engine.portfolio_risk import sharpe_ratio, sortino_ratio, max_drawdown, beta
from risk_engine.monte_carlo import monte_carlo_simulation

logger = logging.getLogger(__name__)


class RiskService:

    async def compute_risk(self, ticker: str, period: str, simulations: int) -> RiskMetricsOut:
        """Compute all risk metrics for a single ticker."""
        try:
            df = fetch_data(ticker, period)
            if df.empty:
                return RiskMetricsOut(ticker=ticker)

            # Flatten MultiIndex columns if present
            import pandas as pd
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            closes = df["Close"].dropna().values.astype(float)
            returns = np.diff(np.log(closes))

            var95 = historical_var(returns, 0.05)
            var99 = historical_var(returns, 0.01)

            sr = sharpe_ratio(returns)
            sort_r = sortino_ratio(returns)
            mdd = max_drawdown(closes)

            # Beta against S&P 500
            sp500 = fetch_data("^GSPC", period)
            if isinstance(sp500.columns, pd.MultiIndex):
                sp500.columns = sp500.columns.get_level_values(0)
            sp500_closes = sp500["Close"].dropna().values.astype(float) if not sp500.empty else np.array([])
            if len(sp500_closes) > 0 and len(closes) > 0:
                min_len = min(len(closes), len(sp500_closes))
                stock_ret = np.diff(np.log(closes[-min_len:]))
                market_ret = np.diff(np.log(sp500_closes[-min_len:]))
                b = beta(stock_ret, market_ret) if min_len > 1 else 0.0
            else:
                b = 0.0

            # Monte Carlo
            mc = monte_carlo_simulation(closes[-1], returns, simulations=simulations)

            return RiskMetricsOut(
                ticker=ticker,
                var_95=round(float(var95), 6),
                var_99=round(float(var99), 6),
                sharpe_ratio=round(float(sr), 4),
                sortino_ratio=round(float(sort_r), 4),
                max_drawdown=round(float(mdd), 4),
                beta=round(float(b), 4),
                monte_carlo_median=round(float(mc["median"]), 2),
                monte_carlo_5th=round(float(mc["p5"]), 2),
                monte_carlo_95th=round(float(mc["p95"]), 2),
            )
        except Exception as e:
            logger.error(f"Risk computation failed for {ticker}: {e}")
            return RiskMetricsOut(ticker=ticker)
