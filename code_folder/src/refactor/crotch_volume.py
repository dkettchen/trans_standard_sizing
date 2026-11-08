import pandas as pd
from code_folder.lookup import processed_data_folder

def crotch_volume(data):
    """
    counts the crotch volume (Extra or No) for transmascs & transfemmes
    and saves it to a file called crotch_volume.csv
    """
    demo_dict = data["TSS"][2026]["demo"]

    count_df = pd.DataFrame()
    for direction in demo_dict:
        df = demo_dict[direction]

        count_df[direction] = df.groupby("crotch volume").count()["standard HRT"]

    count_df.to_csv(f"{processed_data_folder}/crotch_volume.csv")


