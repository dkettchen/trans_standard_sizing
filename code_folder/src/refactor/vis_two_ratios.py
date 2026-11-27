# vis any measurement in relation to height & relation to avg torso circ
# -> to figure out which measurements are proportional to height & which are proportional to body size

import pandas as pd
from code_folder.src.refactor.find_column import find_column
from plotly.subplots import make_subplots
import plotly.graph_objects as go
from code_folder.utils.calculate_trendline import calculate_trendline

def vis_ratios(data:pd.DataFrame, measurement:str):
    """
    visualises the given measurement compared to height & average torso circumference 
    in a two-plot scatter graph including a trend line for each plot

    returns a dict with one figure for each trans direction
    """

    fig_dict = {}

    for direction in data["TSS"][2026]["measurements"]:
        # for nipple distance, separate by pre & post top surgery
        if measurement == "nipple distance" and (
            (" - " in direction and "transmasc" not in direction) \
            or direction == "transmasc" \
            or "binder" in direction
        ):
            continue
        elif measurement != "nipple distance" and " - " in direction: # skip sub categories
            continue
        df = data["TSS"][2026]["measurements"][direction].dropna(how="all", axis=1)

        # get base columns to make our comparison values
        renaming_dict = find_column(df, {
            "circumference": ["chest", "waist", "hip"], 
            "other": ["height"]
        })

        # remove "REQUIRED" suffix from other columns
        for col in df:
            if "REQUIRED" in col and col not in renaming_dict:
                renaming_dict[col] = col[:-11]
            if "outseam from natural waist (side)" in col:
                renaming_dict[col] = "outseam"
            elif "distance from clavicle to natural waist (front)" in col:
                renaming_dict[col] = "clavicle to waist"
            elif "nipple/bust point distance" in col:
                renaming_dict[col] = "nipple distance"
            elif "rise to natural waist" in col:
                renaming_dict[col] = "rise"
            elif "high hip/low waist circumference" in col:
                renaming_dict[col] = "low waist"

        # rename columns
        df = df.rename(columns=renaming_dict)
        # add average circumference
        df["avg_circ"] = (df["chest"]+df["waist"]+df["hip"]) / 3

        # ensure requested measurement exists in columns already
        if measurement not in df.columns:
            raise ValueError(f"Couldn't find a column for: {measurement} - Available columns include: {df.columns}")

        # get relevant columns
            # measurement, height, average circumference
            # ensure no nan values left
        df = df.get(["height", "avg_circ", measurement]).dropna(how="any")


        # make two sub-plot figure
        fig = make_subplots(rows=1, cols=2, subplot_titles=("vs height", "vs average torso circumference"))

        counter = 1
        for comp_meas in ["height", "avg_circ"]:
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
            title=f"{measurement.capitalize()} proportional to height or body circumference",
            showlegend=False
        )

        fig_dict[direction] = fig

    return fig_dict