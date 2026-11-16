import pandas as pd
import plotly.graph_objects as go
from code_folder.lookup import processed_data_folder
from plotly.subplots import make_subplots

colours = {
    "transfemme": ["hotpink","crimson"],
    "transmasc": ["lightskyblue","royalblue"],
}

def vis_crotch_volume():
    """
    returns a two plot pie chart visualising the amount of people who reported 
    extra or no extra crotch volume for each trans direction
    """

    # read in data
    filepath = f"{processed_data_folder}/crotch_volume.csv"
    df = pd.read_csv(filepath, index_col="crotch volume")

    # make subplot fig & add subplot titles
    fig = make_subplots(
        rows=1, cols=2, 
        specs=[[{'type':'domain'}, {'type':'domain'}]], 
        subplot_titles=[c.capitalize()+"s" for c in df.columns]
    )

    counter = 1

    for col in df.columns:
        labels = df.index

        # rename labels to be more specific
        new_labels = []
        for label in labels:
            if col == "transmasc":
                if label == "No":
                    new_label = "Usually no extra <br>volume"
                else:
                    new_label = "Habitually packing <br>or bottom surgery"
            elif col == "transfemme":
                if label == "No":
                    new_label = "Habitually tucking <br>or bottom surgery"
                else:
                    new_label = "Usually extra <br>volume"
            new_labels.append(new_label)

        # get colours in desired order
        palette = colours[col][::-1]

        # add pie trace for this direction
        fig.add_trace(
            go.Pie(
                labels=new_labels, 
                values=df[col], 
                name=col,
                marker_colors=palette,
                textinfo="label+percent",
            ),
            1, counter
        )
        
        counter += 1

    # add title
    fig.update_layout(title="Crotch volume by direction", showlegend=False)
    # make sure the title is placed right
    fig.update_annotations(y = -0.1)

    return fig

