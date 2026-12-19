###################################################################
#
# --- SCRIPT: eda_data_describe.py ---
#
# GOAL: Create a function to analyse main stastics form eda 
#       train set main features.
#
# INPUT: data_train_eda
#
# OUTPUT:
#   1. eda_data_describe function
#
###################################################################


import polars as pl
import polars.selectors as cs
from great_tables import GT
from IPython.display import display


def eda_data_describe(df_polars: pl.DataFrame):

# select only columns to calculate statistics about
    df_target = (
        df_polars
        .select(
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "wind_speed_10m"
        )
    )

# describe function and transpose results
    df_polars_describe1 = (
        df_target.describe()
        .transpose(include_header=True, header_name="Statistics")
    )

# handle columns' names changes
    new_column_names = df_polars_describe1.row(0)[1:]
    old_column_names = [col for col in df_polars_describe1.columns if col.startswith("column_")]
    column_names_map = dict(zip(old_column_names, new_column_names))

# rename dataFrame
    df_polars_describe2 = (
        df_polars_describe1
        .rename(column_names_map)
        .slice(1)
    )

# cast numeric statistics columns to Float64 and calculate derived metrics
    numeric_stat_cols = [
        "count", "null_count", "mean", "std",
        "min", "25%", "50%", "75%", "max"
    ]

    df_numeric = df_polars_describe2.with_columns(
        pl.col(c).cast(pl.Float64, strict=False) for c in numeric_stat_cols
    )

    iqr_expr = pl.col("75%") - pl.col("25%")
    cv_expr = (
        pl.when((pl.col("mean").is_not_null()) & (pl.col("mean") != 0) & (pl.col("std").is_not_null()))
        .then(pl.col("std") / pl.col("mean"))
        .otherwise(None)
    )

    df_polars_describe3 = (
        df_numeric
        .with_columns(
            iqr=iqr_expr,
            cv=cv_expr,
            outlier_low=pl.col("25%") - 1.5 * iqr_expr,
            outlier_high=pl.col("75%") + 1.5 * iqr_expr,
        )
        .with_columns(
            cs.float().round(2) # rounding to two decimals
        )
    )

# split df_polars_describe3 into two sub-dataset to show them
# properly in the render.

    df_polars_describe3_part1 = (
        df_polars_describe3
        .select([
            "Statistics", "count", "null_count", "mean", "std", "min",
            "25%", "50%", "75%", "max", "iqr", "cv"
            ])
        )

    df_polars_describe3_part2 = (
        df_polars_describe3
        .select([
            "Statistics", "outlier_low", "outlier_high"
            ])
        )

# visualize via GT
    plot1 = (
        GT(df_polars_describe3_part1)
        .tab_header(
            title = "Statistics and dispersion"
        )
        .fmt_number(
            columns=cs.float(),
            decimals=2
        )
        .tab_options(
            table_width = "100%",
            table_font_size = "8pt",
            column_labels_font_weight = "bold",
            table_margin_left="0px"
        )
    )

    plot2 = (
        GT(df_polars_describe3_part2)
        .tab_header(
            title = "Outliers bounds"
        )
        .fmt_number(
            columns=cs.float(),
            decimals=2
        )
        .tab_options(
            table_width = "auto",
            table_font_size = "8pt",
            column_labels_font_weight = "bold",
            table_margin_left="0px",
            table_margin_right="auto",   
            heading_align="left"         
        )
    )

    display(plot1)

    display(plot2)