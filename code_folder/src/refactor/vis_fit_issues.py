import pandas as pd
import plotly.graph_objects as go
from code_folder.lookup import processed_data_folder, gender_categories, suffix
from re import sub

colours = {
    "transfemme": ["hotpink","crimson"],
    "transmasc": ["lightskyblue","royalblue"],
}

def vis_fit_issues():
    """
    returns a dict of figures visualising fit issues for both directions, 
    both their totals and separated by height categories (short, average, tall),
    as a grouped bar chart
    """

    fig_dict = {}

    for direction in ["transmasc", "transfemme"]:
        palette = colours[direction]

        # get totals and height category data
        data_dict = {
            c: pd.read_csv(f"{processed_data_folder}/fit_issues_{direction}_{c}.csv", index_col=0) for c in [
                "totals", "average", "tall", "short"
            ]
        }
        """dict with case (totals|average|tall|short) keys and df values"""

        for c in data_dict:
            counter = 0
            df = data_dict[c]

            # sort by most common complaint per direction (of totals -> to keep it consistent across other diagrams)
            if c == "totals":
                if direction == "transmasc":
                    sorted_index = list(df.sort_values(f'too big', ascending=False).index)
                else:
                    sorted_index = list(df.sort_values(f'too small', ascending=False).index)
            df = df.loc[sorted_index]

            # make figure
            x = [c if "circumference" not in c else sub("circumference", "circ.", c) for c in  df.index]
            fig = go.Figure(data=[
                go.Bar(name=f'too big', x=x, y=df[f'too big'], marker_color=palette[counter]),
                go.Bar(name=f'too small', x=x, y=df[f'too small'], marker_color=palette[counter+1]),
            ])
            # move colours up
            counter += 2

            # update graph
            fig.update_layout(
                barmode='group', 
                title=f"Reported fit issues by{f" {c}" if c != "totals" else ""} {direction}s (%)",
            )
            fig.update_yaxes(range=[0,100])

            if direction not in fig_dict:
                fig_dict[direction] = {}

            # save to dict
            fig_dict[direction][c] = fig

    # return both graphs in a dict
    return fig_dict

