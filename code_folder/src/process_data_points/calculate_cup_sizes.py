import pandas as pd
from code_folder.lookup import clean_gen_pop_folder, separated_files_folder, processed_data_folder
from code_folder.utils.calculate_cup import calculate_cup
from code_folder.utils.convert_unit import convert_measurement
from re import split
from string import ascii_uppercase
from typing import Literal

CAESAR_2002_female_data_file = f"{clean_gen_pop_folder}/CAESAR_2002_female_in_cm.csv"
ANSUR_1988_female_data_file = f"{clean_gen_pop_folder}/ANSUR_1988_female_in_cm.csv"
transfemme_data_file = f"{separated_files_folder}/measurements_in_cm_Transfemme.csv"

# TODO add CAESAR data to reading ref data func
# TODO document & refactor this func to replace original attempt's file


renaming_dict = {
    "underbust circumference":"underbust",
    "bust circumference (standing/no binder)":"bust",
    "chest circumference":"bust",
    "height (REQUIRED)":"height",
    "overbust circumference":"overbust",
}

def actual_cup(data:pd.DataFrame, unit:Literal["cm", "inch"]="cm"):
    """
    calculate actual cup size (accounting for ribcage angle)
    
    df must contain the following columns: ["bust", "underbust-overbust", "underbust"]

    returns a series to add as a "cup_size" column
    """

    df = data.copy()

    # save original bust measurement
    df["bust_og"] = df["bust"]

    # create an adjusted bust measurement for calculations
        # torsos usually expand in girth as they go up the ribcage
        # but the angle varies -> for some people it will be nearly parallel, while others expand significantly
        # -> the boobs may be sitting on a wider part of the chest than the underbust for most people but not all
            # source: our post-op transmascs whose utter boob-less flatness I've witnessed with my own eyes 
            # still range between an A and C cup on average! (not even a single AA and even one D!)
            # -> sometimes cup sizes aren't actually reflective of the "cup" itself! (which is what we're interested in)
        # -> if we check the difference between the overbust & underbust 
        # and use it to approximate the width of the boob height chest, 
        # we should be able to get a more accurate cup size for people's actual "cups"!
        # -> substract a fraction of the diff between under & over bust from bust measurement to calculate the cup
    df["bust"] = df["bust_og"] - df["underbust-overbust"]/2
        # this number gives us a median C-D cup for cis women, and a more even average for underbust-overbust distance
        # -> looks like more reliable results!

    # get a copy for calculations
    inch_df = df.copy()

    # if the measurements are in "cm", turn them into inches before we calculate the cup
    if unit == "cm":
        # turn measurements into inches if we didn't already save them like that
        for col in inch_df.columns:
            if "bust" not in col:
                continue
            inch_df[col] = inch_df[col].apply(convert_measurement, args=["cm"])

    # calculate bust size using our adjusted measurement
    return inch_df.apply(calculate_cup, axis=1)

def proportional_cup(data_dict:dict, sorting_order:dict):
    """
    creates a file with actual cup size counts for all three data sets, and a proportional cup size count for transfemmes

    proportional cup size is meant to represent how much smaller a certain cup size 
    would look on a proportionally bigger body

    it is calculated using the proportional size difference between 
    our average cis woman (CAESAR) and average transfemme's underbust measurement

    columns are cup sizes, indexes are each data set/point's count & % for that cup size
    """
    # get cis & trans average underbust
    avg_cis_underbust = data_dict["CAESAR_2002"]["avg_underbust"]
    avg_trans_underbust = data_dict["TSS_2026"]["avg_underbust"]

    # find their ratio to each other -> how much smaller is cis womens' underbust compared to transfemmes
    ratio = avg_cis_underbust / avg_trans_underbust

    # get transfemme full data
    trans_df = data_dict["TSS_2026"]["detail"].dropna(how="any")

    for col in trans_df:
        if "bust" not in col:
            continue
        # for relevant measurements, adjust them by ratio 
        # -> if they were proportionally cis-woman-sized, what would their cup size be
        # -> what does their cup size look like proportionally due to larger body
        trans_df[col] = trans_df[col].apply(lambda x: x * ratio)

    # calculate cup with adjusted measurements
    trans_df["proportional_cup_size"] = actual_cup(trans_df)

    # make sure it sorts correctly
    trans_df["cup_size"] = pd.Categorical(trans_df["cup_size"], sorting_order, ordered=True)

    # create a new df to summarise
    proportional_df = pd.DataFrame(index=sorting_order.keys())
    # count actual cup sizes
    for key in data_dict:
        proportional_df[f"actual_cup_size_{key}"] = data_dict[key]["summary"]["size_count"]
    # count proportional cup sizes
    proportional_df["proportional_cup_size_TSS_2026"] = trans_df.groupby("proportional_cup_size").count()["height"]
    # clean up
    proportional_df = proportional_df.dropna(how="all").fillna(0).astype(int)

    # add percentages
    order_list = []
    for col in proportional_df:
        total = proportional_df[col].sum()
        proportional_df[f"{col}_%"] = proportional_df[col].apply(lambda x: round((x/total) * 100, 2))
        order_list.extend([col, f"{col}_%"])
    
    # order columns & transpose
    proportional_df = proportional_df.get(order_list).transpose()

    # print to file
    proportional_df.to_csv(f"{processed_data_folder}/cup_sizes_proportional.csv")


def calculate_boob_sizes():
    """
    creates files for cup sizes and average data for each data set, 
    as well as a file with just the cup sizes and the proportional cup sizes for the transfemmes 

    all files start with "cup_sizes_"

    the main summary files are named cup_sizes_fem_{study}_{year}.csv

    the proportional file is named cup_sizes_proportional.csv
    """

    data_dict = {}

    for filepath in [CAESAR_2002_female_data_file, ANSUR_1988_female_data_file, transfemme_data_file]:

        # read in file
        df = pd.read_csv(filepath)
        df = df.rename(columns=renaming_dict)
        df = df.get(["height", "underbust", "bust", "overbust"])

        # get ratios between underbust & bust & overbust respectively
        for meas_1, meas_2 in [
            ["underbust", "overbust"],
            ["underbust", "bust"],
        ]:
            df[f"{meas_1}-{meas_2}"] = df[meas_2] - df[meas_1]

        # calculate actual cup_size
        df["cup_size"] = actual_cup(df)

        # create new df to summarise the results
        new_df = pd.DataFrame()
        # how many people had each cup size?
        new_df["size_count"] = df.groupby("cup_size")["height"].count()
        # how much of the total population surveyed is that in %?
        new_df["% of total"] = round((new_df["size_count"] / new_df["size_count"].sum()) * 100, 2)

        # what is the average measurement for each cup size
        for meas in df.columns:
            if meas != "cup_size":
                new_df[f"avg_{meas}"] = df.groupby("cup_size")[meas].mean().apply(round, args=[2])

        # reorder columns
        first_cols = []
        second_cols = []
        for col in new_df.columns:
            if "-" in col:
                second_cols.append(col)
            else:
                first_cols.append(col)
        new_cols = first_cols + second_cols
        new_df = new_df.get(new_cols)

        # figure out which study the data is from
        if "trans" in filepath.lower():
            study = "TSS"
            year = 2026
        else:
            split_path = split(r"/", filepath)[-1]
            split_name = split(r"_", split_path)
            
            study = split_name[0]
            year = split_name[1]
        
        # ensure AA sorts correctly
        new_df = new_df.reset_index()
        sorting_order = {}
        counter = 0
        for l in ["AA"] + [l for l in ascii_uppercase]:
            sorting_order[l] = counter
            counter += 1
        new_df["cup_size"] = pd.Categorical(new_df["cup_size"], sorting_order, ordered=True)
        new_df = new_df.sort_values(by="cup_size").set_index("cup_size", drop=True)

        # save to dict
        data_dict[f"{study}_{year}"] = {
            "detail": df,
            "summary": new_df,
            "avg_underbust": df["underbust"].mean(),
        }

        # print summary info to files
        new_df.to_csv(f"{processed_data_folder}/cup_sizes_fem_{study}_{year}.csv")

    # calculate proportional cup size for transfemmes
    proportional_cup(data_dict, sorting_order)


if __name__ == "__main__":
    calculate_boob_sizes()