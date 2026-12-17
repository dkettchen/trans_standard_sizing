import pandas as pd
from code_folder.lookup import processed_data_folder
import plotly.graph_objects as go
from code_folder.utils.calculate_trendline import calculate_trendline
import plotly.express as px

ratio_colours = ["deeppink", "forestgreen", "dodgerblue"]
palette = px.colors.qualitative.Plotly * 3

def vis_letter_sizes():
    """
    visualises average torso circumference measurements and ratios for each letter size

    returns a nested dict with both figures for each trans direction
    """
    fig_dict = {}

    for direction in ["transmasc", "transfemme"]:
        df = pd.read_csv(f"{processed_data_folder}/letter_sizes_measurements_{direction}.csv").set_index("letter_sizes")

        avg_meas = df.get(["chest", "underbust", "waist", "low waist", "hip"]).iloc[::-1]
        art_meas = df.get(["artificial chest", "artificial underbust", "artificial waist", "artificial low waist", "artificial hip"]).iloc[::-1]
        ratios = df.get(["waist_to_chest", "waist_to_hip", "chest_to_hip"])

        meas_fig = go.Figure()
        meas_fig.update_yaxes(range=[60,125])
        meas_fig.update_layout(
            title=f"Average circumference measurements by letter size ({direction})"
        )

        art_fig = go.Figure()
        art_fig.update_yaxes(range=[60,125])
        art_fig.update_layout(
            title=f"Artificial vs average circumference measurements by letter size ({direction})",
            showlegend=False
        )

        ratio_fig = go.Figure()
        ratio_fig.update_yaxes(range=[0.7,1.05])
        ratio_fig.update_layout(
            title=f"Average ratios by letter size ({direction})"
        )
        
        counter_1 = 0
        for letter_size in avg_meas.index:
            # add each data set's points
            meas_fig.add_trace(
                go.Scatter(
                    x = avg_meas.columns,
                    y = avg_meas.loc[letter_size],
                    mode = "lines+markers",
                    name = letter_size,
                    marker_color = palette[counter_1],
                )
            )
            art_fig.add_trace(
                go.Scatter(
                    x = avg_meas.columns,
                    y = avg_meas.loc[letter_size],
                    mode = "lines+markers",
                    name = "average " + letter_size,
                    marker_color = palette[counter_1],
                )
            )
            art_fig.add_trace(
                go.Scatter(
                    x = avg_meas.columns,
                    y = art_meas.loc[letter_size],
                    mode = "lines+markers",
                    name = "artificial " + letter_size,
                    marker_color = "black" if letter_size != "M" else "red", 
                        # mark M with a different colour as we don't have a legend for this one
                )
            )
            counter_1 += 1

        counter_2 = 0
        for ratio in ratios.columns:
            ratio_fig.add_trace(
                go.Scatter(
                    x = ratios.index,
                    y = ratios[ratio],
                    mode = "lines+markers",
                    name = ratio,
                    marker_color = ratio_colours[counter_2],
                    opacity = 0.5
                )
            )
            # make sure it doesn't round as that messes it up here (due to <1 small numbers)
            trendline = calculate_trendline([i for i in range(len(ratios))], list(ratios[ratio]), round_values=False)
            ratio_fig.add_trace(
                go.Scatter(
                    x = ratios.index,
                    y = trendline,
                    mode = "lines",
                    name = f"{ratio} - trendline",
                    marker_color = ratio_colours[counter_2],

                )
            )
            counter_2 += 1


        fig_dict[direction] = {
            "measurements": meas_fig,
            "artificial sizes": art_fig,
            "ratios": ratio_fig,
        }
    return fig_dict