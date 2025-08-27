import numpy as np
import pandas as pd
from typing import Tuple, Dict, Optional
from dataclasses import dataclass
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from datetime import timedelta

# -------------------------------
# Data classes for config
# -------------------------------
@dataclass
class CostConfig:
    ordering_cost_per_order: float = 50.0
    holding_cost_rate: float = 0.18  # 18% of unit cost per year if unit_cost given
    holding_cost_per_unit_year: Optional[float] = None  # direct per-unit cost/year overrides rate
    service_level_z: float = 1.65  # ~95%

@dataclass
class ForecastConfig:
    freq: str = "D"
    forecast_horizon: int = 30
    seasonal: Optional[str] = "add"  # 'add'/'mul'/None
    seasonal_periods: Optional[int] = 7
    trend: Optional[str] = "add"  # 'add'/'mul'/None
    damped_trend: bool = True
    min_history_points: int = 20


# -------------------------------
# ABC Analysis
# -------------------------------
def abc_analysis(sales_df: pd.DataFrame, revenue_col: str = "revenue", sku_col: str = "sku_id",
                 thresholds: Tuple[float, float] = (0.80, 0.95)) -> pd.DataFrame:
    df = sales_df.groupby(sku_col, as_index=False)[revenue_col].sum()
    df = df.sort_values(revenue_col, ascending=False).reset_index(drop=True)
    df["cum_revenue"] = df[revenue_col].cumsum()
    df["cum_share"] = df["cum_revenue"] / df[revenue_col].sum()
    tA, tB = thresholds
    def label(x):
        if x <= tA: return "A"
        if x <= tB: return "B"
        return "C"
    df["abc_class"] = df["cum_share"].apply(label)
    return df


# -------------------------------
# EOQ
# -------------------------------
def eoq(annual_demand: float, ordering_cost: float, holding_cost_per_unit_year: float) -> float:
    import numpy as _np
    if annual_demand <= 0 or ordering_cost <= 0 or holding_cost_per_unit_year <= 0:
        return _np.nan
    return _np.sqrt((2.0 * annual_demand * ordering_cost) / holding_cost_per_unit_year)


# -------------------------------
# Safety Stock + ROP
# -------------------------------
def rop_with_safety(daily_mean: float, daily_std: float, lead_time_days: float, z: float) -> float:
    import numpy as _np
    if lead_time_days is None or _np.isnan(lead_time_days) or lead_time_days <= 0:
        lead_time_days = 1.0
    if daily_mean is None or _np.isnan(daily_mean):
        daily_mean = 0.0
    if daily_std is None or _np.isnan(daily_std):
        daily_std = 0.0
    return daily_mean * lead_time_days + z * daily_std * _np.sqrt(lead_time_days)


# -------------------------------
# Lead time analysis
# -------------------------------
def compute_lead_time(purchase_df: pd.DataFrame, order_col="order_date", receipt_col="receipt_date",
                      supplier_col="supplier_id") -> pd.DataFrame:
    df = purchase_df.copy()
    df = df.dropna(subset=[order_col, receipt_col])
    df["lead_time_days"] = (pd.to_datetime(df[receipt_col]) - pd.to_datetime(df[order_col])).dt.days
    by_supplier = df.groupby(supplier_col)["lead_time_days"].agg(["count","mean","median","std","min","max"]).reset_index()
    by_supplier = by_supplier.rename(columns={
        "count":"orders", "mean":"lt_mean", "median":"lt_median", "std":"lt_std", "min":"lt_min", "max":"lt_max"
    })
    return by_supplier


# -------------------------------
# Forecasting helpers
# -------------------------------
def prepare_timeseries(df: pd.DataFrame, date_col: str, qty_col: str, freq: str = "D") -> pd.Series:
    ts = df[[date_col, qty_col]].dropna()
    ts[date_col] = pd.to_datetime(ts[date_col])
    ts = ts.groupby(date_col)[qty_col].sum().sort_index()
    ts = ts.asfreq(freq, fill_value=0)
    return ts

def ets_forecast(ts: pd.Series, cfg: 'ForecastConfig'):
    import pandas as _pd
    import numpy as _np
    if len(ts.dropna()) < cfg.min_history_points:
        # Not enough data
        return _pd.Series(index=_pd.date_range(ts.index[-1] + _pd.tseries.frequencies.to_offset(cfg.freq),
                                             periods=cfg.forecast_horizon, freq=cfg.freq),
                         dtype=float), None
    model = ExponentialSmoothing(
        ts,
        trend=cfg.trend,
        damped_trend=cfg.damped_trend,
        seasonal=cfg.seasonal,
        seasonal_periods=cfg.seasonal_periods,
        initialization_method="estimated"
    )
    fit = model.fit(optimized=True)
    fc_index = _pd.date_range(ts.index[-1] + _pd.tseries.frequencies.to_offset(cfg.freq),
                             periods=cfg.forecast_horizon, freq=cfg.freq)
    fc = _pd.Series(fit.forecast(cfg.forecast_horizon), index=fc_index, name="forecast")
    return fc, fit


# -------------------------------
# Inventory KPIs
# -------------------------------
def inventory_turnover(cogs: float, avg_inventory_value: float) -> float:
    import numpy as _np
    if avg_inventory_value <= 0: return _np.nan
    return cogs / avg_inventory_value

def days_of_inventory(ending_inventory: float, avg_daily_cogs: float) -> float:
    import numpy as _np
    if avg_daily_cogs <= 0: return _np.nan
    return ending_inventory / avg_daily_cogs
