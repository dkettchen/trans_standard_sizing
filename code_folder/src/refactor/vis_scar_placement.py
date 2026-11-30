# TODO
# we need to figure out how to do this but:
# - I want to visually represent the scar patterns we can gage from the info provided
    # - > triangulate points we asked for
    # - > vis in relation to clavicle to waist & chest circumference/front

# step 1: triangulate coordinates based on measurements from clavicle & middle line
# step 2: add chest area data -> either literal or proportional?
# step 3: visualise connected scar points, ideally with chest visual around it

import pandas as pd
from code_folder.src.refactor.find_column import find_column
from code_folder.utils.math_utils import get_side
import plotly.graph_objects as go
import numpy as np

# isolate scar data
def get_scar_data(data):
    """get only post-top scar measurement relevant data"""

    df = data["TSS"][2026]["measurements"]["transmasc - top surgery"].copy()

    # rename columns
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
        elif col == "distance from clavicle to natural waist (front) (REQUIRED)":
            renaming_dict[col] = "clavicle to natural waist"
        elif col == "natural waist to high hip/low waist distance (front)":
            renaming_dict[col] = "natural waist to low waist"
    df = df.rename(columns=renaming_dict)
    df["clavicle to low waist"] = df["clavicle to natural waist"] + df["natural waist to low waist"]

    # get scar & reference columns & remove incomplete rows
    scar_cols = [
        'clavicle to inner end', 
        'between inner ends',
        'clavicle to outer end', 
        'between outer ends',
        'clavicle to the lowest/bending/middle point',
        'between lowest/bending/middle points',
    ]
    scar_df = df.get(["height", "chest", "clavicle to low waist", "clavicle to natural waist"]+scar_cols).dropna(how="any")

    # assuming measuring mistakes if the halved end to end measurement is bigger or equal to clavicle to point
    # as it would need to not be straight across or asymmetrical for that to be the case
        # which may well just be about some chest mass being in the way, 
        # but we can't visualise that on a 2D surface in that case
    # print(len(scar_df)) # 33 atm
    scar_df = scar_df.mask(
        scar_df["clavicle to outer end"] <= scar_df["between outer ends"] / 2
    ).dropna(how="all")
    # print(len(scar_df)) # 28 -> so only 5 that got got

    return scar_df

# get coordinates for the points
def triangulate_scar_points(scar_data:pd.DataFrame):
    """
    returns a df of coordinates for each of the three points that are measured

    the numbers are measured from the clavicle i.e. top middle of the chest
    and are represented as the ratio compared to chest circumference and clavicle to natural waist distance respectively
    """

    df = scar_data.get(["height", "chest", "clavicle to natural waist"])

    for point in ["inner", "middle", "outer"]:

        # get relevant column names
        if point != "middle":
            clavicle_to_point_col = f"clavicle to {point} end"
            point_to_point_col = f"between {point} ends"
        else:
            clavicle_to_point_col = "clavicle to the lowest/bending/middle point"
            point_to_point_col = "between lowest/bending/middle points"

        # get coordinates
        x = scar_data[point_to_point_col] / 2
        y = scar_data.apply(
            lambda i: get_side(
                None, i[point_to_point_col] / 2, i[clavicle_to_point_col]
            ) if i[point_to_point_col] > 0 else i[clavicle_to_point_col], 
            axis=1
        )

        # save em to df as ratios compared to other measurements
        df[f"{point}_x"] = x / df["chest"]
        df[f"{point}_y"] = y / df["clavicle to natural waist"]
    
    return df

# visualise as a line graph
def visualise_scar_points(scar_coords):
    """
    produces a line graph visualising respondants' (simplified) scar shapes based on the measurements submitted
    """

    fig = go.Figure()

    for i in scar_coords.index:
        row = scar_coords.loc[i]

        fig.add_trace(
            go.Scatter(
                x = row.get([col for col in row.index if "_x" in col]),
                y = row.get([col for col in row.index if "_y" in col]),
            )
        )

    fig.update_traces(
        # hoverinfo='text+name', 
        mode='lines+markers'
    )
    fig.update_yaxes(
        range=[1,0],
        title_text="clavicle to natural waist"
    )
    fig.update_xaxes(
        range=[0,0.32],
        title_text="fraction of chest circumference"
    )
    fig.update_layout(
        showlegend=False,
        title="Transmasc scar shapes compared to chest dimensions"
    )

    return fig

def vis_scar_placement(data):
    """
    visualises scar shapes in relation to chest measurement as a line chart
    """
    # isolate relevant data
    scar_data = get_scar_data(data)

    # get points
    scar_coords = triangulate_scar_points(scar_data)

    # visualise as a line graph
    scars_fig = visualise_scar_points(scar_coords)

    return scars_fig