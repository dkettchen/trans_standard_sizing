import pandas as pd
from copy import deepcopy

# ✅ TESTED
def find_column(df:pd.DataFrame, measurements:dict):
    """
    takes a data set's measurement df and a dict of desired measurements whose columns we want to identify

    dict contents should have the following structure:
    - for circumferences {"circumference": ["bust", "waist", etc], ...}
    - for other measurements {"other": ["height", etc], ...}

    returns a renaming dict to apply to the df to relabel the found columns as their simplified label
    ex. {"chest circumference (post-op or binder)": "chest"}

    if the column is already labelled as requested, it will not be included in the returned dict

    ex. to retrieve hip circumference and height: {"circumference":["hip"], "other":["height"]}
    -> {column_name: "hip", column_name: "height"}
    
    This util is intended for easy to identify common measurements like various circumferences, inseam, height, etc, 
    not some of the more particular ones in some of our data sets like distances between different bits etc. 
    Those should be identified individually, as they will be used less often in our calculations.

    currently tested for the following measurements: 
    - circumferences:
        - "hip"
        - "waist" (unspecified or natural)
        - "low waist"
        - "chest" 
            (renames fem busts to chest, 
            selects transfemme standing bust
            selects non-top transmascs' binder measurement over unbound bust)
        - "bust" 
            (renames all chests to bust, 
            selects transfemme standing bust
            selects non-top transmascs' unbound bust measurement over binder, 
            selects unbound bust column over shared chest column for general transmasc set, 
            renames chest to bust for post-op transmasc subset)
        - "underbust"
        - "overbust"
        - "head"
        - "neck"
        - "base of neck"
        - "bicep"
        - "elbow"
        - "wrist"
        - "hand"
        - "thigh"
        - "knee
        - "ankle"
    - other measurements:
        - "height"
        - "shoulder" (= neck to shoulder point)

    in the following data sets: NHANES, CAESAR, ANSUR, TSS (where the relevant measurement is present)

    """

    if type(df) != pd.DataFrame:
        raise TypeError("df must be a dataframe.")
    if type(measurements) != dict:
        raise TypeError("measurements must be a dict.")
    for key in measurements:
        if key not in ["circumference", "other"]:
            raise ValueError('Keys must be "circumference" and/or "other"')
        if type(measurements[key]) != list:
            raise TypeError("Key values must be lists.")
        for item in measurements[key]:
            if type(item) != str:
                raise TypeError("List items must be strings.")
    
    # if both chest & bust are requested, treat as chest
    copy_meas = deepcopy(measurements)
    if "circumference" in copy_meas and "bust" in copy_meas["circumference"] and "chest" in copy_meas["circumference"]:
        copy_meas["circumference"] = [col for col in copy_meas["circumference"] if col != "bust"]

    renaming_dict = {}

    # remove empty columns
    new_df = df.dropna(how="all", axis=1)

    for col in new_df.columns:
        if "circumference" in copy_meas and "circumference" in col:
            for meas in copy_meas["circumference"]:
                if meas in col or (meas == "chest" and "bust" in col) or (meas == "bust" and "chest" in col):
                    if meas == "hip" and "high hip" in col:
                        continue
                    elif meas == "waist" and "low waist" in col:
                        continue
                    elif meas in ["chest", "bust"]:
                        if "under" in col or "over" in col or "lying down" in col or "padded bra" in col:
                            continue
                        if "post-op chest circumference" in col: # skip the post-op only one entirely
                                continue
                        if meas == "chest":
                            # prioritise general transmasc chest circ over post-op specific one
                            if "chest circumference (post-op or binder)" in renaming_dict and "bust" in col:
                                continue
                            if "bust circumference" in renaming_dict and "chest circumference" in col:
                                renaming_dict.pop("bust circumference")
                        elif meas == "bust":
                            # prioritise pre-op transmascs' unbound bust measurement if bust was requested
                            if "bust circumference" in renaming_dict and "chest circumference" in col:
                                continue
                            if "chest circumference (post-op or binder)" in renaming_dict and "bust" in col:
                                renaming_dict.pop("chest circumference (post-op or binder)")
                    elif meas == "underbust":
                        # skip extra bra measurements
                        if "snug" in col or "tight" in col:
                            continue
                    elif meas == "neck":
                        if "base" in col:
                            continue

                    # print(col)
                    renaming_dict[col] = meas

        elif "other" in copy_meas and "circumference" not in col:
            for meas in copy_meas["other"]:
                if meas in col and meas != col:
                    if meas == "height":
                        if col[:6] != "height" or "increment" in col:
                            continue
                    elif meas == "shoulder":
                        if "to" in col:
                            continue
                        # ensure it's the neck to shoulder point measurement not the shoulder point to shoulder point one
                        if new_df[col].mean() > 30:
                            continue
                    
                    # print(col)
                    renaming_dict[col] = meas

    return renaming_dict

if __name__ == "__main__":
    from code_folder.src.refactor.read_all_data import read_all_data

    # get all our clean data, both from TSS and from gen pop data
    data = read_all_data()

    for study in data:
        for year in data[study]:
            for gender in data[study][year]["measurements"]:
                df = data[study][year]["measurements"][gender]
                print(study, year, gender)

                find_column(df, {
                    "other": [""]
                })