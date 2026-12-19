##################################################################
#
# --- SCRIPT: eda_univar_plot.py ---
#
# GOAL: Create a function to plot time series
#
# INPUT: generic pl.Dataframe
#
# OUTPUT:
#   1. plot_univar function
#
###################################################################

# call libraries
import polars as pl
from plotnine import *

# create function
def plot_univar(
    df: pl.DataFrame,
    col: str):
    return(
        ggplot(df, aes(x = "time", y = col))
        + geom_line(size=0.5)
        + labs(
            title = f"{col} (real)",
            x = "Time",
            y = col
            )
        + theme_minimal()
        + theme(plot_title = element_text(size = 7, weight="bold"))
    ) 

    