###################################################################
#
# --- SCRIPT: eda_feature_correlation.py ---
#
# GOAL: Create a function that compute Pearson and Spearman's
#       correlation between each couple of features.
#
# INPUT: dataset to use for EDA (data_train_eda) and a list
#        of features between which measure the correlation.
#
# OUTPUT:
#   1. correlation function
#
###################################################################


import polars as pl
import numpy as np
from scipy.stats import spearmanr
from plotnine import *


def correlation(
    df: pl.DataFrame,
    features: list[str]
    ):

    # 1. Selected numerical columns to calculate correlation
    # between
    df_num = df.select(features)
    
    # 2. Create long format matrix for Pearson
    matrix_pearson = (
        df_num.corr()
        .with_columns(pl.Series("var_y", features))
        )
        
    long_pearson = (
        matrix_pearson
        .unpivot(
            index="var_y",
            on=features,
            variable_name="var_x",
            value_name="corr"
            )
        .with_columns(pl.lit("Pearson").alias("method"))
        )

    # 3. Calculate a numpy array 2D with Spearman's results.
    spearman_results = spearmanr(df_num.to_numpy())
    # Note that spearman_results contains both correlation
    # coefficient matrix (.statistic) and p-values (.pvalue).

    spearman_stat = (
        np.atleast_2d(
            np.asarray(
                spearman_results.statistic,
                dtype=float)
                )
        )
    # Note 1 | spearman_stat is the plain matrix 2D (k x k)
    # included in .statistic and formatted as an array NumPy float
    # which is ready to be transformed into a pl.DataFrame
    #
    # Note 2 | Defensive 2D array guard (np.atleast_2d) ensures a
    # 2D k x k matrix even in edge cases.
    # It's clearly redundant for standard multi-column inputs
    # (k >= 2), where spearmanr(...).statistic is already 2D.
  
    # 4. Create long format matrix for Spearman
    matrix_spearman = (
        pl.DataFrame(spearman_stat, schema=features)
        .with_columns(pl.Series("var_y", features))
    )
 
    long_spearman = (
        matrix_spearman
        .unpivot(
            index="var_y",
            on=features,
            variable_name="var_x",
            value_name="corr"
            )
        .with_columns(pl.lit("Spearman").alias("method"))
        )

    # 5. Append two dataset for faceting
    df_corr_long = pl.concat([long_pearson, long_spearman])
    
    # 6. Plot
    correlation_plot = (
        ggplot(df_corr_long, aes(x="var_x", y="var_y", fill="corr"))
        + geom_tile()
        + geom_text(aes(label="corr"), format_string="{:.2f}", size=8)
        + scale_fill_gradient2(
            low="#3b82f6",
            mid="white",
            high="#ef4444",
            midpoint=0,
            limits=(-1, 1)
            )
        + facet_wrap("~method")
        + labs(x=None, y=None, fill="Corr", title="Pearson vs Spearman's correlation")
        + theme_minimal()
        + theme(axis_text_x=element_text(rotation=45, ha="right"))
        )
        
    # 7. Return final outcome
    return correlation_plot

