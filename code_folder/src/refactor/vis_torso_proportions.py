from re import split
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# TODO do trans data by pre-transition fit -> to see if their standard sizing fit narrows down the shape the lines make

palette = px.colors.qualitative.Plotly

def vis_torso_proportions(data, data_case="all"):
    """visualises torso proportions as a line graph"""

    if "by_height" in data_case:
        title = f"Average torso measurement vs height"
        if "trans" in data_case:
            title += " (trans data only)"
        else:
            title += " (TSS & CAESAR data)"
        fig = go.Figure()
        fig.update_yaxes(range=[60,150])
        fig.update_xaxes(range=[140,200])
        fig.update_layout(
            title=title
        )
        counter = 0
    else:
        fig_dict = {}

    for study in data:
        if data_case in ["by_fit", "by_height_trans_only"] and study != "TSS": # we only want to look at trans data for this one
            continue
        elif study in ["NHANES"]: # doesn't have the right measurements
            continue
        elif data_case == "by_height" and study in ["ANSUR"]: 
            # I think it makes sense to use only the civilian data for this one 
            # -> to simplify graph
            continue
        for year in data[study]:
            for gender in data[study][year]["measurements"]:
                if "transmasc" in gender and gender != "transmasc": # don't separate by pre- and post-op transmascs
                    continue

                df = data[study][year]["measurements"][gender]

                renaming_dict = {}
                # rename & get torso measurements
                for col in df.columns:
                    if "circumference" in col:
                        if "waist" in col:
                            if "low" not in col:
                                renaming_dict[col] = "waist"
                            else:
                                renaming_dict[col] = "low waist"
                        if "chest" in col or "bust" in col:
                            if "under" in col:
                                if "snug" not in col and "tight" not in col:
                                    renaming_dict[col] = "underbust"
                            elif "over" in col and "(" not in col:
                                renaming_dict[col] = "overbust"
                            elif "fe" in gender:
                                if "lying down" not in col and "bent over" not in col and "padded bra" not in col:
                                    renaming_dict[col] = "bust"
                            elif "chest" in col and ("post-op" not in col or "binder" in col):
                                renaming_dict[col] = "chest"
                        if "hip" in col and "waist" not in col:
                            renaming_dict[col] = "hip"

                    elif "height" == col[:6] and "increment" not in col:
                        renaming_dict[col] = "height"

                df = df.dropna(how="all", axis=1).rename(columns=renaming_dict)

                # torso measurement vs height
                if "by_height" in data_case:
                        if "trans" not in gender:
                            gender = "cis " + gender
                        
                        # get main measurements & height
                        get_columns = [col for col in [
                            "chest","bust","waist","hip","height"
                        ] if col in df.columns]
                        df = df.get(get_columns)
                        # unify column names again
                        df = df.rename(columns={"bust":"chest"})

                        df["avg_torso_meas"] = (df["chest"] + df["waist"] + df["hip"]) / 3
                        df["biggest_torso_meas"] = df.get(["chest", "waist", "hip"]).apply(
                            lambda x: x.max(), axis=1
                        )
                        df["smallest_torso_meas"] = df.get(["chest", "waist", "hip"]).apply(
                            lambda x: x.min(), axis=1
                        )
                        # exclude outlier value(s)
                        df = df.where(
                            (df["avg_torso_meas"] < 150) & (df["height"] < 200) & (df["height"] > 140)
                        ).dropna(how="all")

                        # shorten cis data
                        if len(df) > 1000:
                            df = df.iloc[[i for i in range(len(df)) if i % 5 == 0]]

                        colour = palette[counter]

                        # add each data set's points
                        fig.add_trace(
                            go.Scatter(
                                x = df["height"],
                                y = df["avg_torso_meas"],
                                mode = "markers",
                                name = f"{gender}",
                                marker_color = colour,
                            )
                        )
                        fig.add_trace(
                            go.Scatter(
                                x = [df["height"].mean(),df["height"].mean()],
                                y = [60,150],
                                mode = "lines",
                                name = f"{gender} (avg height)",
                                marker_color = colour,
                            )
                        )
                        fig.add_trace(
                            go.Scatter(
                                x = [140,200],
                                y = [df["avg_torso_meas"].mean(), df["avg_torso_meas"].mean()],
                                mode = "lines",
                                name = f"{gender} (avg torso circ)",
                                marker_color = colour,
                            )
                        )
                        counter += 1

                else:
                    get_columns = [col for col in [
                        "overbust","chest","bust","underbust","waist","low waist","hip",
                    ] if col in df.columns]
                    df = df.get(get_columns)

                    if "chest" in get_columns:
                        complete_columns = ["overbust","chest","underbust","waist","low waist","hip",]
                    elif "bust" in get_columns:
                        complete_columns = ["overbust","bust","underbust","waist","low waist","hip",]

                    df = pd.DataFrame(df, columns=complete_columns)

                    # separate by pre-transition fit where available
                    if data_case == "by_fit":
                        fit_df = data[study][year]["standard_sizing"][split(" - ",gender)[0]]
                        df["pre-transition fit"] = fit_df["how well did standard sizing fit pre-transition"]
                        # simplify values
                        df["pre-transition fit"] = df["pre-transition fit"].apply(
                            lambda x: "Well" if type(x) == str and "Somewhat well" in x else x
                        ).apply(
                            lambda x: "Poorly" if type(x) == str and "Poorly" in x else x
                        )
                        
                        for fit in ["Very well", "Well", "Poorly", "Very poorly"]:
                            sub_set = df.where(df["pre-transition fit"] == fit).dropna(how="all")
                            sub_set.pop("pre-transition fit")
                            if len(sub_set) < 3:
                                continue

                            # make graph
                            fig = go.Figure()

                            for response in sub_set.index:
                                fig.add_trace(
                                    go.Scatter(
                                        x = sub_set.columns,
                                        y = sub_set.loc[response],
                                        mode = "lines+markers",
                                        connectgaps = True
                                    )
                                )

                            fig.update_yaxes(range=[55,175])
                            fig.update_layout(
                                showlegend=False,
                                title=f"Torso circumferences of {gender.lower()}s who fit standard sizing {fit.lower()} pre-transition"
                            )

                            fig_dict[f"{gender}_{fit.lower()}"] = fig

                    # check all responses
                    elif data_case == "all":

                        # shorten cis data
                        if len(df) > 1000:
                            df = df.iloc[[i for i in range(len(df)) if i % 5 == 0]]

                        # make graph
                        fig = go.Figure()

                        for response in df.index:
                            fig.add_trace(
                                go.Scatter(
                                    x = df.columns,
                                    y = df.loc[response],
                                    mode = "lines+markers",
                                    connectgaps = True
                                )
                            )

                        fig.update_yaxes(range=[55,175])
                        fig.update_layout(
                            showlegend=False,
                            title=f"Torso circumferences ({study} {year} {gender})"
                        )

                        fig_dict[f"{study}_{year}_{gender}"] = fig

    if "by_height" in data_case:
        return fig
    else:
        return fig_dict

