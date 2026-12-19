###################################################################
#
# --- SCRIPT: ACF.py ---
#
# GOAL: Create a function to calculates and plot ACF
#
# INPUT: data_train_eda
#
# OUTPUT:
#   1. ACF_plot function
#
###################################################################


import polars as pl
import numpy as np
from statsmodels.tsa.stattools import acf, pacf
import plotnine as p9

def ACF_plot(
    df: pl.DataFrame,
    time_col: str,
    feature_col: str,
    nlags: int = 48      # 48 è il valore di default
    ): 

    # Make sure the series is ordered and contains no null values
    data_train_autocorrelation = (
        df
        .select(pl.col(time_col, feature_col))
        .sort(pl.col(time_col))
        .drop_nulls(pl.col(feature_col))
    )

    y = (
        data_train_autocorrelation
        .select(pl.col(feature_col))
        .to_series()
        .to_numpy()
    )

    if len(y) <= nlags:
        raise ValueError(f"Serie troppo corta ({len(y)}) per nlags={nlags}.")

    acf_vals = acf(y, nlags=nlags, fft=False)
    pacf_vals = pacf(y, nlags=nlags, method="ywm")
    conf_bound = 1.96 / np.sqrt(len(y))

    df_corr = pl.DataFrame({
        "lag": list(range(nlags + 1)),
        "ACF": acf_vals,
        "PACF": pacf_vals,
    }).unpivot(
        index="lag",
        on=["ACF", "PACF"],
        variable_name="metric",
        value_name="value",
    )

    return (
        p9.ggplot(df_corr, p9.aes(x="lag", y="value"))
        + p9.geom_hline(yintercept=0, linetype="solid", alpha=0.4)
        + p9.geom_hline(yintercept=conf_bound, linetype="dashed", alpha=0.6)
        + p9.geom_hline(yintercept=-conf_bound, linetype="dashed", alpha=0.6)
        + p9.geom_linerange(p9.aes(ymin=0, ymax="value"))
        + p9.geom_point(size=1.5)
        + p9.facet_wrap("~metric", ncol=1)
        + p9.labs(
            title=f"ACF e PACF — {feature_col}",
            subtitle=f"Hourly lags (0–{nlags}) - threshold about ±1.96/√N",
            x="Lags (hours)",
            y="Correlation",
        )
        + p9.theme_minimal()
    )