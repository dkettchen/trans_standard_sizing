# vis any measurement in relation to height & relation to avg torso circ
# -> to figure out which measurements are proportional to height & which are proportional to body size

import pandas as pd
from code_folder.src.refactor.find_column import find_column
from plotly.subplots import make_subplots
import plotly.graph_objects as go
from code_folder.utils.calculate_trendline import calculate_trendline

def vis_scars(data:pd.DataFrame, measurement:str):
    """
    visualises the given post-op transmasc scar measurement compared to height & chest circumference 
    in a two-plot scatter graph including a trend line for each plot

    returns a fig
    """
    df = data["TSS"][2026]["measurements"]["transmasc - top surgery"].dropna(how="all", axis=1)

    # get base columns to make our comparison values
    renaming_dict = find_column(df, {
        "circumference": ["chest"], 
        "other": ["height"]
    })

    for col in df:
        if "scar" in col:
            if "between" in col:
                renaming_dict[col] = col[9:-28]
            else:
                renaming_dict[col] = col[14:-26]

    # rename columns
    df = df.rename(columns=renaming_dict)

    # ensure requested measurement exists in columns already
    if measurement not in df.columns:
        raise ValueError(f"Couldn't find a column for: {measurement} - Available columns include: {df.columns}")

    # get relevant columns
        # measurement, height, average circumference
        # ensure no nan values left
    df = df.get(["height", "chest", measurement]).dropna(how="any")


    # make two sub-plot figure
    fig = make_subplots(rows=1, cols=2, subplot_titles=("vs height", "vs chest circumference"))

    counter = 1
    for comp_meas in ["height", "chest"]:
        # add trace comparing measurement to height/avg circ
        fig.add_trace(
            go.Scatter(x=df[comp_meas], y=df[measurement], mode="markers"),
            row=1, col=counter
        )
        # add trendline
        trend = calculate_trendline(list(df[comp_meas]), list(df[measurement]))
        fig.add_trace(
            go.Scatter(x=df[comp_meas], y=trend, mode="lines", opacity=0.5),
            row=1, col=counter
        )

        counter += 1

    fig.update_layout(
        title=f"Transmasc scar measurement: {measurement}",
        showlegend=False
    )

    return fig