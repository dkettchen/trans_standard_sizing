import pandas as pd
from re import split
from code_folder.lookup import processed_data_folder

def fit_change(data):
    """
    where pre-transition fit and change to fit were provided, 
    counts each combination between the two for each direction

    saves counts to a file

    saves a json with additional calculated stats
    """

    # prep df & ensure all indexes are present
    total_counts = pd.DataFrame(
        index=pd.Index([
            ("Very poorly", "Better"),
            ("Very poorly", "Neutral"),
            ("Very poorly", "Worse"),
            ("Poorly", "Better"),
            ("Poorly", "Neutral"),
            ("Poorly", "Worse"),
            ("Well", "Better"),
            ("Well", "Neutral"),
            ("Well", "Worse"),
            ("Very well", "Better"),
            ("Very well", "Neutral"),
            ("Very well", "Worse"),
        ], tupleize_cols=True)
    )
    
    # count how many people were in each combo in the actual data
    for gender in data["TSS"][2026]["standard_sizing"]:
        ## get data
        df = data["TSS"][2026]["standard_sizing"][gender]
        # isolate relevant columns
        fit_cols = df.get(["how well did standard sizing fit pre-transition","how did that change"])
        # rename to simplify column names
        fit_cols = fit_cols.rename(columns={ 
            "how well did standard sizing fit pre-transition": "pre-transition fit",
            "how did that change": "change",
        })
        # remove any entries that didn't have an applicable value for either of these
        fit_cols = fit_cols.where(
            fit_cols["change"] != "Not applicable"
        ).dropna(how="any")

        # simplify & shorten values
        fit_cols["pre-transition fit"] = fit_cols["pre-transition fit"].apply(
            lambda x: "Poorly" if "Poorly" in x else x
        )
        fit_cols["pre-transition fit"] = fit_cols["pre-transition fit"].apply(
            lambda x: "Well" if "Somewhat well" in x else x
        )
        fit_cols["change"] = fit_cols["change"].apply(
            lambda x: x[8:].capitalize() if "For the" in x else x
        )
        fit_cols["change"] = fit_cols["change"].apply(
            lambda x: x[:-2] if "Neutral" in x else x
        )
        # add counter column so it has something that isn't the dual-index
        fit_cols["count"] = 1

        # count the combinations
        counts = fit_cols.groupby(["pre-transition fit", "change"]).count()
        total_counts[gender] = counts

    # reset index columns
    reset_counts = total_counts.reset_index(
        names=["pre-transition fit", "change"]
    )

    # now we calculate things

    calculated_values = pd.DataFrame()

    # get ref values from base counts
    for i,j in total_counts.index:
        new_col = f"Ref - {"/".join([i,j]).capitalize()}"
        calculated_values[new_col] = total_counts.loc[(i, j)]

    # count total number of people who provided applicable values
    calculated_values["Total"] = total_counts.sum()

    # check for combos
    for qual in ["well", "poorly"]:
        # get totals
        calculated_values[f"Total (very {qual})"] = reset_counts.where(reset_counts["pre-transition fit"] == f"very {qual}".capitalize()).sum()
        calculated_values[f"Total ({qual})"] = reset_counts.where(reset_counts["pre-transition fit"] == qual.capitalize()).sum()
        # combo of both very well/poor & well/poor
        calculated_values[f"{qual.capitalize()} or very {qual}"] = calculated_values[f"Total (very {qual})"] + calculated_values[f"Total ({qual})"]

        # for those who were either, how many changed for the worse/neutral/better
        for change in ["worse", "neutral", "better"]:
            calculated_values[f"{change.capitalize()} (very {qual}/{qual})"] = reset_counts.where(
                (reset_counts["pre-transition fit"].str.lower().str.contains(qual)) & (
                    reset_counts["change"] == change.capitalize()
                )
            ).dropna(how="all").sum()

        # for those who were either, how many changed for the worse/better OR neutrally
        for change in ["worse", "better"]:
            calculated_values[f"Neutral or {change} ({qual})"] = calculated_values[f"Ref - {qual.capitalize()}/{change}"].fillna(0) + calculated_values[f"Ref - {qual.capitalize()}/neutral"].fillna(0)
            calculated_values[f"Neutral or {change} (very {qual})"] = calculated_values[f"Ref - Very {qual}/{change}"].fillna(0) + calculated_values[f"Ref - Very {qual}/neutral"].fillna(0)

            calculated_values[f"Neutral or {change} (very {qual}/{qual})"] = calculated_values[f"{change.capitalize()} (very {qual}/{qual})"] + calculated_values[f"Neutral (very {qual}/{qual})"]

    calculated_values = calculated_values.transpose()
    directions = list(calculated_values.columns)

    # calculate percentages
    for gender in directions:
        calculated_values[f"% of total {gender}"] = round((calculated_values[gender] / calculated_values.loc["Total",gender]) * 100, 2)

        for qual in ["very well", "well", "poorly", "very poorly"]:
            sub_total = calculated_values.loc[f"Total ({qual})",gender]
            if sub_total == 0:
                continue
            temp_col = calculated_values[gender]
            # cut down to only relevant ref values
            temp_col = temp_col.where(
                (calculated_values.index.str.lower().str.contains(qual)) # & (calculated_values.index.str.contains("Ref"))
            )
            if "very" not in qual:
                temp_col = temp_col.where(
                    ~(calculated_values.index.str.lower().str.contains("very"))
                )
            temp_col = temp_col.dropna(how="all")

            percentages = round((temp_col / sub_total) * 100, 2)
            for row in percentages.index:
                calculated_values.loc[row, f"% of ref fit {gender}"] = percentages[row]
        
        for qual in ["well", "poorly"]:
            sub_total = calculated_values.loc[f"{qual.capitalize()} or very {qual}", gender]
            if sub_total == 0:
                continue
            temp_col = calculated_values[gender]
            # cut down to only relevant ref values
            temp_col = temp_col.where(
                (calculated_values.index.str.lower().str.contains(f"very {qual}/{qual}")) & ~(calculated_values.index.str.contains("Ref"))
            )
            temp_col = temp_col.dropna(how="all")

            percentages = round((temp_col / sub_total) * 100, 2)
            for row in percentages.index:
                calculated_values.loc[row, f"% of ref fit {gender}"] = percentages[row]

    # return 0s back to NaN
    calculated_values = calculated_values.where(calculated_values != 0)

    # save to file
    calculated_values.to_csv(f"{processed_data_folder}/how_did_fit_change.csv")
