import pandas as pd
import plotly.graph_objects as go
from code_folder.lookup import processed_data_folder
from re import split

colours = {
    "chest" : "seagreen",
    "hip":    "deeppink",
    "same":   "darkslateblue",
}

palette = [
    "lightblue", "pink", "white",
    "red", "darkorange", "yellow"
]

def vis_chest_v_hip(data_case = "biggest"):
    """
    visualises ranked torso measurements data for the relevant data case
    
    - "biggest": returns a fig visualising for how many people chest or hip were the biggest measurement
    - "difference": returns a fig visualising the average difference between hip & chest for each gender category
    """

    filepath = f"{processed_data_folder}/chest_v_hip.csv"
    df = pd.read_csv(filepath)

    # separate info & set index
    # add year for ANSUR, else there is only one year available, so we can leave it out
    df["study"] = df["study (year) - gender"].apply(lambda x : " <br>".join(split(r"\s", x)[:2]) if "ANSUR" in x else split(r"\s", x)[0])
    df["gender_full"] = df["study (year) - gender"].apply(lambda x : " ".join(split(r"\s", x)[3:]))
    df["gender"] = df["gender_full"].apply(lambda x : split(r" - ", x)[0])
    
    ## add offset groups
    # remove total trans lines
    df = df.where((df["gender_full"] != "transmascs") & (df["gender_full"] != "transfemmes") ).dropna(how="all")
    df["offsetgroup"] = df["study"]
    df["offsetgroup"] = df["offsetgroup"].mask(df["gender"].str.contains("trans"), df["gender_full"])
    df["offsetgroup"] = df["offsetgroup"].mask(df["gender"] == "transmascs", df["offsetgroup"].apply(
        lambda x: "pre-op <br>" + split(r"\s", x)[-1][1:-1] if "(" in x else "post-op"
    ))
    df["offsetgroup"] = df["offsetgroup"].mask(df["gender"] == "transfemmes", df["offsetgroup"].apply(
        lambda x: " <br>".join(split(r"\s",split(r" - ", x)[-1])) if "no" not in x else "neither"
    ))
    
    # add numbers to match up placement between trans & cis data sets
    df["offsetgroup_no"] = 0
    counter = 1
    for study in df["study"].where(df["gender"].str.contains("cis")).dropna(how="all").unique():
        df.loc[df["study"] == study, "offsetgroup_no"] = counter
        counter += 1
    counter = 1
    for gender in df["gender_full"].where(df["gender"] == "transmascs").dropna(how="all"):
        df.loc[df["gender_full"] == gender, "offsetgroup_no"] = counter
        counter += 1
    counter = 1
    for gender in df["gender_full"].where(df["gender"] == "transfemmes").dropna(how="all"):
        df.loc[df["gender_full"] == gender, "offsetgroup_no"] = counter
        counter += 1

    df = df.set_index("study (year) - gender", drop=True).sort_values(by="gender", ascending=False)

    biggest_cols = ['hip','same','chest',]
    avg_col = 'average difference'

    if data_case == "biggest":
        big_df = df.get(biggest_cols + ["offsetgroup_no", "gender", "gender_full", "offsetgroup"]).fillna(0)

        # x -> transmasc transfemme cis women cis men
        # y -> number values
        # name -> chest/hip/same
        # offsetgroup -> study for cis ppl, gender for transmascs

        data = []

        for col in biggest_cols:
            for offset_no in big_df["offsetgroup_no"].unique():
                study_df = big_df.where(big_df["offsetgroup_no"] == offset_no).dropna(how="all")
                
                data.append(
                    go.Bar(
                        x = study_df["gender"],
                        y = study_df[col],
                        name = col,
                        offsetgroup = int(offset_no),
                        marker_color = colours[col],

                        text = study_df[col].apply(lambda x: str(x)+"%"+"<br>"+col),
                    )
                )

            # TODO figure out how to annotate each offset group individually bc auto version can't do it the way I want
            # we need study info for the cis ppl
            # chest status for the transmascs
            # and nothing for the transfemmes

        layout = go.Layout(
            title={
                'text': 'Is chest or hip circumference bigger? by gender category'
            },
            barmode='stack'
        )

    elif data_case == "difference":
        avg_df = df.get([avg_col, "offsetgroup_no", "gender", "gender_full", "offsetgroup"]).fillna(0)

        data = []

        for offset_no in avg_df["offsetgroup_no"].unique():
            study_df = avg_df.where(avg_df["offsetgroup_no"] == offset_no).dropna(how="all")
            
            data.append(
                go.Bar(
                    x = study_df["gender"],
                    y = study_df[avg_col],
                    name = avg_col,
                    offsetgroup = int(offset_no),
                    marker_color = [palette[offset_no - 1], palette[offset_no - 1], palette[offset_no - 1 + 3], palette[offset_no - 1 + 3]],

                    text = study_df[avg_col],
                )
            )

            # TODO figure out how to annotate each offset group individually bc auto version can't do it the way I want
            # we need study info for the cis ppl
            # chest status for the transmascs
            # and nothing for the transfemmes

        layout = go.Layout(
            title={
                'text': 'Average difference (cm) between hip and chest measurement by gender category'
            },
        )

    fig = go.Figure(data=data, layout=layout)

    # add annotations to identify data sets/sub sets for transmascs & cis people
    starting_point = 0.058
    x_counter = starting_point
    if data_case == "difference":
        y_counter = 0.35
    else: y_counter = 1

    sorted_df = df.sort_values("offsetgroup_no").sort_values(
        by="gender", 
        ascending=False
    )
    for text in sorted_df["offsetgroup"]:
        display_text = text
        if "progesterone" in display_text:
            display_text = "proges-<br>terone"
        if "augmentation" in display_text:
            display_text = "boob <br>job"

        fig.add_annotation(
            text=display_text,
            xref="paper", yref="paper",
            x=x_counter, 
            y=y_counter, 
            showarrow=False,
            align="center",
            xanchor="center",
            yanchor="top" if data_case == "difference" else "bottom"

        )
        x_counter += 0.0655

        if "post-op" in display_text or "CAESAR" in display_text or "boob" in display_text:
            x_counter += 0.0545
        
        if data_case == "difference" and ("CAESAR" in display_text or "pro" in display_text):
            y_counter = 0.45
        elif data_case == "difference" and "boob" in display_text:
            y_counter = 0.35

    # hide text if too big
    fig.update_traces(textposition='inside')
    fig.update_layout(uniformtext_minsize=8, uniformtext_mode='hide', showlegend=False)

    # cap off at 100
    if data_case == "biggest":
        fig.update_yaxes(range=[0,100])

    return fig