import pandas as pd
from typing import Literal

def rename_bust(data:pd.DataFrame, direction:Literal["transmasc","transfemme"]):
    """
    takes df with at least "bust circumference (standing/no binder)" column
    
    renames "bust circumference (standing/no binder)" column to 
    "bust circumference" for transmascs, and 
    "bust circumference (standing)" for transfemmes
    
    returns new df
    """
    new_col = "bust circumference"

    if direction == "transfemme":
        new_col += " (standing)"

    return data.rename(columns={
        "bust circumference (standing/no binder)" : new_col
    })

def separate_transmasc_chests(transmasc_data:pd.DataFrame):
    """
    takes a dataframe of transmasc measurement data with at least the following columns:
    ["chest circumference (post-op or binder)", "front chest"]

    adds new columns separating pre- and post-op chest circumference and front chest measurements

    the new columns are called: 
    ["binder circumference", "post-op chest circumference", "front chest (binder)", "front chest (post-op)"]

    the combined chest circumference and front chest columns are retained as is

    returns new df
    """

    new_df = transmasc_data.copy()

    # separate pre & post op chest measurements
    # chest
    new_df["binder circumference"] = new_df["chest circumference (post-op or binder)"].where(
        new_df["top surgery"] == "No")
    new_df["post-op chest circumference"] = new_df["chest circumference (post-op or binder)"].where(
        new_df["top surgery"] == "Yes")
    # front chest
    new_df["front chest (binder)"] = new_df["front chest"].where(
        new_df["top surgery"] == "No")
    new_df["front chest (post-op)"] = new_df["front chest"].where(
        new_df["top surgery"] == "Yes")

    return new_df