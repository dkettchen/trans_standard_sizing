import pandas as pd
from code_folder.lookup import processed_data_folder

# height x average torso measurement sizes I came up with for now!

increment_height = 5 # increment between sizes
increment_width = 4 # increment between sizes
transmasc_transfemme_height_diff = 12 # transfemme sizes are 12cm taller than transmasc
transmasc_transfemme_circ_diff = 4 # transfemme sizes are 4cm wider than transmasc

transmasc_min_height = 147 # min height
transfemme_max_height = 194 # max height
transmasc_medium_circ = 96 # transmasc M -> transfemme is 100

def compile_size_lookup():
    """
    returns a df with letter sizes and 
    their corresponding average torso measurement for each direction
    sorted in ascending order

    columns are direction, index is letter size
    """

    size_dict = {}

    for direction in ["transmasc", "transfemme"]:
        size_dict[direction] = {}

        # get medium circumference
        counter = transmasc_medium_circ
        # if transfemme, add diff to get right number
        if direction == "transfemme":
            counter += transmasc_transfemme_circ_diff
        
        size_dict[direction]["M"] = counter

        s_counter = counter
        l_counter = counter
        
        for size in ["", "X", "XX", "3X", "4X"]:
            s_counter -= increment_width
            l_counter += increment_width

            size_dict[direction][f"{size}S"] = s_counter
            size_dict[direction][f"{size}L"] = l_counter

    # return as a df, sorted in order
    return pd.DataFrame(size_dict).sort_values("transmasc")

# TODO assign sizes to cis data too so we can compare?

def find_size_meas(data):
    """
    assigns letter sizes based on each respondent's average torso measurement

    then finds average measurements (chest, (natural) waist, hip, height) 
    and ratios between chest, waist and hip, as well as counts and % of total for each letter size

    saves that info to a csv file labelled as letter_sizes_measurements_{direction}.csv
    """

    size_lookup = compile_size_lookup()

    for direction in data["TSS"][2026]["measurements"]:
        if " - " in direction:
            continue
        df = data["TSS"][2026]["measurements"][direction]

        renaming_dict = {}
        # rename & get torso measurements
        for col in df.columns:
            if "circumference" in col:
                if "waist" in col:
                    if "low" not in col:
                        renaming_dict[col] = "waist"
                    else:
                        renaming_dict[col] = "low waist"
                if "chest" in col or "bust" in col:
                    if "under" in col:
                        if "snug" not in col and "tight" not in col:
                            renaming_dict[col] = "underbust"
                    elif "over" in col and "(" not in col:
                        renaming_dict[col] = "overbust"
                    elif "fe" in direction:
                        if "lying down" not in col and "bent over" not in col and "padded bra" not in col:
                            renaming_dict[col] = "chest"
                    elif "chest" in col and ("post-op" not in col or "binder" in col):
                        renaming_dict[col] = "chest"
                if "hip" in col and "waist" not in col:
                    renaming_dict[col] = "hip"

            elif "height" == col[:6] and "increment" not in col:
                renaming_dict[col] = "height"

        df = df.dropna(how="all", axis=1).rename(columns=renaming_dict)
        
        # get main measurements & height
        measurements_list = ["chest", "underbust", "waist", "low waist", "hip"]
        get_columns = measurements_list + ["height"]
        df = df.get(get_columns)

        df["avg_torso_meas"] = (df["chest"] + df["waist"] + df["hip"]) / 3

        df["biggest_torso_meas"] = df.get(["chest", "waist", "hip"]).apply(
            lambda x: x.max(), axis=1
        )
        df["smallest_torso_meas"] = df.get(["chest", "waist", "hip"]).apply(
            lambda x: x.min(), axis=1
        )
        
        # exclude outlier value(s)
        df = df.where(
            (df["avg_torso_meas"] < 150) & (df["height"] < 200) & (df["height"] > 140)
        ).dropna(how="all")

        letter_srs = {}

        for i in df.index:
            row = df.loc[i]
            letter_size = size_lookup[direction].where(
                size_lookup[direction] > row["avg_torso_meas"]
            ).dropna(how="all").first_valid_index()
            letter_srs[i] = letter_size

        # make sure it sorts by letter sizes
        sorting_order = {j: i for i,j in enumerate(list(size_lookup.index))}
        df["letter_sizes"] = pd.Categorical(pd.Series(letter_srs), sorting_order, ordered=True)

        height_counter = transmasc_min_height
        if direction == "transfemme":
            height_counter += transmasc_transfemme_height_diff
        max_height = transfemme_max_height
        if direction == "transmasc":
            max_height -= transmasc_transfemme_height_diff

        height_increments = []
        while height_counter + increment_height <= max_height:
            height_increments.append([height_counter, height_counter + increment_height])
            height_counter += increment_height

        # get average measurements for each letter size
        avg_meas = df.groupby("letter_sizes").mean().apply(round, args=[2]).get(get_columns)
        avg_meas["count"] = df.groupby("letter_sizes").count()["height"]
        avg_meas["%"] = ((avg_meas["count"] / avg_meas["count"].sum()) * 100).apply(round, args=[2])
        # add ratios between the measurements
        for a, b in [["waist", "chest"], ["waist", "hip"], ["chest", "hip"]]:
            avg_meas[f"{a}_to_{b}"] = (avg_meas[a] / avg_meas[b]).apply(round, args=[4])
        
        # calculate increments & articial measurements based on them
        # remove sizes that didn't have enough people to make a good average
        rep_meas = avg_meas.where(avg_meas["count"] >= 3).dropna(how="all")

        total_sizes = len(rep_meas)
        increment = (rep_meas.get(measurements_list).iloc[-1] - rep_meas.get(measurements_list).iloc[0]) / (total_sizes-1)
        increment = increment.apply(lambda x: round(x*20) / 20) # round to nearest 0.05
        for col in increment.index:
            incr = increment[col]
            biggest_size = rep_meas[col].max()
            biggest_size = round(biggest_size*2) / 2
            art_sizes = []
            # start from biggest size & increment down from there
            # add half an increment to ensure average person in that size can fit comfortably
            curr_size = biggest_size + round(incr/2*20)/20
            for i in range(total_sizes):
                art_sizes.append(round(curr_size,2))
                curr_size -= incr
            art_sizes = art_sizes[::-1]
            rep_meas[f"artificial {col}"] = art_sizes

        # low waist has too much variation, 
        # but the most consistent shape seems to be a straight-ish line between waist & hip
        # so we just replace it
        rep_meas["artificial low waist"] = ((rep_meas["artificial waist"] + rep_meas["artificial hip"]) / 2).apply(round, args=[2])

        # save average measurements to file
        rep_meas.to_csv(f"{processed_data_folder}/letter_sizes_measurements_{direction}.csv")




