from code_folder.lookup import processed_data_folder
import pandas as pd
import plotly.graph_objects as go
from re import split
from string import ascii_uppercase
import os

colours = {
    "ANSUR": "coral",
    "CAESAR": "darkorange",
    "TSS_actual": "firebrick",
    "TSS_proportional": "deeppink",

    "Neither":"mediumseagreen",
    "Progesterone":"steelblue",
    "Breast Augmentation":"mediumvioletred",
    "Both":"purple",
}

def vis_cup_sizes(data_case="proportional"):
    """
    returns fig visualising cup sizes of cis women & transfemmes
    
    x is cup sizes, y is % of people with that cup size in the relevant data set

    data_cases can be 
    - proportional: returns fig visualising total cup sizes including actual & transfemme proportional sizes
    - by_height: returns dict with figs for each height increment
    - transfemme_categories: returns fig visualising cup sizes of transfemmes 
    who have/have not had mammoplasty and/or are/are not on progesterone
    """

    if data_case == "proportional":

        # retrieve data from our file
        filepath = f"{processed_data_folder}/cup_sizes_proportional.csv"
        df = pd.read_csv(filepath, index_col=0)

        # exclude outlier values -> anything that's several sizes away from the rest
        new_cols = ["AA",]
        counter = 0
        for col in df.columns:
            if col == "AA":
                continue
            if col == ascii_uppercase[counter]:
                new_cols.append(col)
                counter += 1
        df = df.get(new_cols)

        fig = go.Figure()

        trace_dict = {}

        x = df.columns
        for i in df.index:
            if "%" not in i:
                continue
            row = df.loc[i]

            split_id = split(r"_",i)
            if "TSS" in split_id:
                gender = f"transfemmes ({split_id[0]} cup size)"
                colour = colours[f"{split_id[-3]}_{split_id[0]}"]
            else:
                gender = f"cis women ({split_id[-3]} ({split_id[-2]}))"
                colour = colours[split_id[-3]]

            trace = go.Scatter(
                x = x,
                y = row,
                mode = "lines+markers",
                name = gender,
                marker_color = colour,
            )

            trace_dict[gender] = trace
        
        for t in trace_dict:
            if "cis women" in t:
                fig.add_trace(trace_dict[t])

        for t in trace_dict:
            if "trans" in t:
                fig.add_trace(trace_dict[t])

        fig.update_layout(title="% of fem respondants with this cup size")

        return fig

    elif data_case == "by_height":
        # TODO can we make it so it's always the same cup sizes even if we have 0 for a certain height?

        all_files = [f"{processed_data_folder}/{file}" for file in os.listdir(processed_data_folder) \
                    if "cup_sizes_fem_by_height" in file]
        
        fig_dict = {}

        for filepath in all_files:
            # retrieve data from our file
            df = pd.read_csv(filepath, index_col=0).transpose()

            height_increment = split(r"[_\.]",filepath)[-2]

            # exclude outlier values -> anything that's several sizes away from the rest
            new_cols = []
            if "AA" in df.columns:
                new_cols.append("AA")
            counter = 0
            if df.columns[0] not in ["A", "AA"]: # if it doesn't start on A, adjust the 
                for letter in ascii_uppercase:
                    if letter == df.columns[0]:
                        break
                    counter += 1
            for col in df.columns:
                if col == "AA":
                    continue
                if col == ascii_uppercase[counter]:
                    new_cols.append(col)
                    counter += 1
            df = df.get(new_cols).fillna(0)

            fig = go.Figure()

            # make sure that it's the same range of cup sizes every time
            x = ["AA"] + [l for l in ascii_uppercase[:10]]
            df = pd.DataFrame(df,columns=x)

            for i in df.index:
                row = df.loc[i]

                split_id = split(r"_",i)
                study = split_id[0]

                if "TSS" in i:
                    gender = "transfemmes"
                    colour = colours[f"{study}_actual"]
                else:
                    gender = f"cis women {study}"
                    colour = colours[study]

                trace = go.Scatter(
                    x = x,
                    y = row,
                    mode = "lines+markers",
                    name = gender,
                    marker_color = colour,
                )

                fig.add_trace(trace)

            fig.update_layout(title=f"% of {height_increment}cm tall fem respondants with this cup size")

            fig_dict[height_increment] = fig
        
        return fig_dict

    elif data_case == "transfemme_categories":

        # retrieve data from our file
        filepath = f"{processed_data_folder}/cup_sizes_transfemmes.csv"
        df = pd.read_csv(filepath, index_col=0)

        # exclude outlier values -> anything that's several sizes away from the rest
        new_cols = ["AA",]
        counter = 0
        for col in df.columns:
            if col == "AA":
                continue
            if col == ascii_uppercase[counter]:
                new_cols.append(col)
                counter += 1
        df = df.get(new_cols)

        fig = go.Figure()

        x = df.columns
        for i in df.index:
            if "%" not in i:
                continue
            row = df.loc[i]

            if "Mammo:No/Pro:No" in i:
                label = "Neither"
            elif "Mammo:No/Pro:Yes" in i:
                label = "Progesterone"
            elif "Mammo:Yes/Pro:No" in i:
                label = "Breast Augmentation"
            else:
                label = "Both"

            trace = go.Scatter(
                x = x,
                y = row,
                mode = "lines+markers",
                name = label,
                marker_color = colours[label],
            )

            fig.add_trace(trace)

        fig.update_layout(title="Impact of progesterone and/or breast augmentation surgery on transfemme cup size (%)")

        return fig