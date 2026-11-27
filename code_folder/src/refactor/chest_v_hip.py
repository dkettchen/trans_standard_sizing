from code_folder.src.refactor.find_column import find_column
import pandas as pd
from code_folder.lookup import processed_data_folder
from re import sub

def chest_v_hip(data):
    """
    saves a file labelled as chest_v_hip.csv 
    with what percentage of people in each data set 
    had chest or hip as biggest measurement (or both same measurement)
    and with the average amount of cm between hip and chest measurement

    for pre-op transmascs, saves separate rows for binder & bust measurement
    
    for total transmascs, counts "chest" column (ie chest & binder)
    """
    results_df = pd.DataFrame(index=["chest", "hip", "same", "average difference", "total respondents"])

    for study in data:
        for year in data[study]:
            for gender in data[study][year]["measurements"]:
                # skip transfemme sub categories except for the two totals & neither 
                # -> gives us 3 categories same as transmascs
                if "only" in gender or "and" in gender:
                    continue

                # get data
                full_df = data[study][year]["measurements"][gender]

                if gender == "transmasc - no top surgery":
                    chests = ["chest", "bust"]
                else:
                    chests = ["chest"]

                for chest in chests:

                    df = full_df.copy()

                    # rename columns & get only chest & hip
                    renaming_dict = find_column(df, {"circumference": [chest, "hip"]})
                    df = df.rename(columns=renaming_dict).get([chest, "hip"])

                    # skip if we have no data
                    if type(df) != pd.DataFrame:
                        continue
                    df = df.dropna(how="any")
                    if len(df) == 0:
                        continue

                    # figure out which measurement is biggest
                    df["biggest"] = df.apply(
                        lambda x: "chest" if x[chest] > x["hip"] else "hip" if x["hip"] > x[chest] else "same", 
                        axis=1
                    )

                    # get difference between hip & chest
                    df["difference"] = df["hip"] - df[chest]

                    # what % of respondents had biggest measurement as chest, hip or both same
                    percent_biggest = df.groupby("biggest").count()[chest]
                    percent_biggest = percent_biggest.apply(
                        lambda x: (x/len(df)) * 100
                    ).apply(round, args=[2])
                    # how much bigger was chest than hip on average
                    avg_difference = round(df["difference"].mean(), 2)

                    # save results to one series
                    percent_biggest["average difference"] = avg_difference
                    percent_biggest["total respondents"] = len(df)

                    # format gender label
                    if gender == "transmasc - no top surgery":
                        specific = gender + f" ({chest if chest == "bust" else "binder"})"
                    elif gender in ["male", "female"]:
                        specific = f"cis {'wo' if 'fe' in gender else ''}men"
                    else:
                        specific = gender
                    if "trans" in specific:
                        specific = sub("masc", "mascs", specific)
                        specific = sub("femme", "femmes", specific)

                    # add as column to df
                    results_df[f"{study} ({year}) - {specific}"] = percent_biggest

    # format df
    results_df = results_df.transpose()
    results_df["total respondents"] = results_df["total respondents"].astype(int)
    results_df.index.name = "study (year) - gender"
    # save to file
    results_df.to_csv(f"{processed_data_folder}/chest_v_hip.csv")
