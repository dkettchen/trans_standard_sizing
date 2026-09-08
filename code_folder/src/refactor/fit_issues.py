import pandas as pd
import os
from re import sub
from code_folder.lookup import processed_data_folder
TSS_FOLDER = "code_folder/files/separated_data"

def get_fit_issues(meas_data:dict):
    """
    counts how many people reported each fit issue, separated by direction and reported for both their total 
    and grouped by different height ranges (short, average, tall)

    height ranges are calculated by trans/birth sex standards, not in comparison to cis people. 
    The "average" range was selected so short transfemmes and tall transmascs line up 
    with the average range for the opposite birth sex (currently at ca 171cm)

    writes new files to processed data folder for each direction's total, short, average and tall members, 
    and one file of the height ranges for both directions that were used
    """

    # TODO refactor get all data func to work for all data, not just meas data
    fit_issues_filepaths = {
        "TSS": {
            2026: {file[19:-4].lower(): f"{TSS_FOLDER}/{file}" for file in os.listdir(TSS_FOLDER) if "standard_sizing_qs" in file}
        }
    }

    collector = {
        "heights": {},
        "issues_reported": {},
    }
    avg_range = 6.1 # this makes it so the short-average transfemme point is ca the same as average-tall transmasc point

    for direction in ["transmasc", "transfemme"]:

        # also read in fit issues data
        fit_issues = pd.read_csv(fit_issues_filepaths["TSS"][2026][direction], index_col="Timestamp")
        # get fit issue columns
        fit_issues = fit_issues.get(
            [c for c in fit_issues.columns if "fit issue" in c]
        )
        # shorten column names
        fit_issues = fit_issues.rename(columns={
            col: sub("fit issue with ", "", col) for col in fit_issues.columns
        })

        # add height data
        fit_issues["height"] = meas_data["TSS"][2026][direction]["height (REQUIRED)"]

        collector["heights"][direction] = {}
        collector["issues_reported"][direction] = {}
        collector[direction] = {}

        def rate_height(height, avg_height, avg_range):
            """rates given height based on average height and average range as short, tall, or average"""
            if height < avg_height + avg_range and height > avg_height - avg_range:
                return "average"
            elif height < avg_height - avg_range:
                return "short"
            elif height > avg_height + avg_range: 
                return "tall"

        # add height rating
        avg_height = round(fit_issues["height"].mean(), 2)
        fit_issues["height_rating"] = fit_issues["height"].apply(rate_height, args=[avg_height, avg_range])

        def total_issues_reported(row):
            """counts how many total fit issues people reported"""
            total_issues = 0
            for i in row.index:
                if "height" in i or "issue" in i:
                    continue
                if row[i] in ["too small", "too big"]:
                    total_issues += 1
            return total_issues

        fit_issues["total_issues_reported"] = fit_issues.apply(total_issues_reported, axis=1)

        for dc in ["totals", "short", "average", "tall"]:

            df = fit_issues
            # get only current height category
            if dc not in ["totals"]:
                df = df.where(df["height_rating"] == dc).dropna(how="all")

            total_length = len(df)
            # if dc == "totals": 
            #     direction_total = total_length
            # # check how many ppl per each category
            # print(total_length, total_length / direction_total)

            counts_dict = {}
            # get counts for each fit issue
            for c in df.columns:
                if "height" in c or "issue" in c:
                    continue
                counts = df.groupby(c).count().rename(columns={"height": "count"})["count"]
                # turn into %
                counts = counts.apply(lambda x: round((x/total_length) * 100, 2))
                counts_dict[c] = counts

            # make into a df & transpose so too small/too big are the columns
            collector[direction][dc] = pd.DataFrame(counts_dict).transpose()

            # save heights we separated by
            if dc == "short":
                info = f"<{round(avg_height - avg_range, 2)}"
            elif dc == "tall":
                info = f">{round(avg_height + avg_range, 2)}"
            elif dc == "average":
                info = f"{round(avg_height - avg_range, 2)}-{round(avg_height + avg_range, 2)}"
            else:
                info = f"{df["height"].min()}-{df["height"].max()}"
            collector["heights"][direction][dc] = info 

            # save individual data
            collector[direction][dc].to_csv(f"{processed_data_folder}/fit_issues_{direction}_{dc}.csv")

            # check how many fit issues people reported in total
            avg_no_of_issues = df["total_issues_reported"].mean()
            collector["issues_reported"][direction][dc] = round(avg_no_of_issues, 2)

        collector["heights"][direction] = pd.Series(collector["heights"][direction])
    
    # make df from height ranges for both directions & save to a file
    pd.DataFrame(collector["heights"]).to_csv(f"{processed_data_folder}/fit_issues_height_ranges.csv")

    pd.DataFrame(collector["issues_reported"]).to_csv(f"{processed_data_folder}/fit_issues_average_number.csv")
