import pandas as pd
import plotly.graph_objects as go
from code_folder.lookup import processed_data_folder
from re import sub

colours = {
    "chest" :      ["mediumseagreen","seagreen",],
    "hip":         ["hotpink","deeppink",],
    "waist":       ["cornflowerblue","royalblue",],
    "chest & hip": ["orange","darkorange",],
    "waist & hip": ["gold","goldenrod",],
}

def vis_ranked_torso_measurements(data_case = "biggest"):
    """
    visualises ranked torso measurements data for the relevant data case
    
    - "biggest": returns a fig visualising the data as a grouped bar chart
    - ""
    """

    if data_case == "biggest":
        filepath = f"{processed_data_folder}/torso_measurements_biggest.csv"
        df = pd.read_csv(filepath)

        fig = go.Figure()

        for meas in df["biggest"].unique():
            temp_df = df.where(df["biggest"] == meas).dropna(how="all")
            x = temp_df.apply(lambda x : f"{sub(" - ", " <br>",x["gender"]).capitalize()} <br>({x["study"]} {int(x["year"])})", axis=1)
            y = temp_df["%"]

            palette = colours[meas][::-1]
            palette = [palette[0]] + palette*10

            fig.add_trace(go.Bar(
                x=x,
                y=y,
                name=meas,
                text=y.apply(round, args=[2]),
                textposition="outside",
                textfont_size=10,
                marker_color=palette
            ))

        fig.update_layout(
            barmode='group',
            title="Biggest measurement out of chest, waist, and hip (%)",
        )
        
        return fig
