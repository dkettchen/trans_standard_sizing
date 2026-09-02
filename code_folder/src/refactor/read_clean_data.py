import os
import pandas as pd
from copy import deepcopy
from code_folder.src.refactor.rename_and_separate_chest_measurements import separate_transmasc_chests, rename_bust

# get all relevant cleaned files
TSS_FOLDER = "code_folder/files/separated_data"
GEN_POP_FOLDER = "code_folder/files/gen_pop_data_clean"
CLEAN_MEAS_FILEPATHS = {
    "TSS": {
        2026: {file[19:-4].lower(): f"{TSS_FOLDER}/{file}" for file in os.listdir(TSS_FOLDER) if "measurements_in_cm" in file}
    },
    "ANSUR": {
        year: {file[11:-10]: f"{GEN_POP_FOLDER}/{file}" for file in os.listdir(
            GEN_POP_FOLDER
        ) if "ANSUR" in file and str(year) in file} for year in [1988, 2012]
    },
    "NHANES": {}
}
"""
filepaths for each study's clean measurements data

dict structure is as follows:
{
    study acronym : {
        year:int | year_period:str : {
            gender : filepath to relevant csv file
        }
    }
}

current studies included are 
- TSS
- ANSUR
- NHANES

all files are in cm
"""
for file in os.listdir(GEN_POP_FOLDER): 
    if "NHANES" in file:
        year_group = file[7:16]
        if year_group not in CLEAN_MEAS_FILEPATHS["NHANES"]:
            CLEAN_MEAS_FILEPATHS["NHANES"][year_group] = {
                "start": int(year_group[:4]),
                "end": int(year_group[-4:])
            }
        CLEAN_MEAS_FILEPATHS["NHANES"][year_group][file[17:-10]] = f"{GEN_POP_FOLDER}/{file}"

# read in all our clean data
def read_all_data():
    """
    reads in all clean data 

    separates and renames trans chest measurement columns as needed

    returns a dict in same format as CLEAN_MEAS_FILEPATHS except with dfs instead of filepaths
    """
    data = deepcopy(CLEAN_MEAS_FILEPATHS)

    # iterate through all files
    for study in CLEAN_MEAS_FILEPATHS:
        data[study] = {}
        for year in CLEAN_MEAS_FILEPATHS[study]:
            data[study][year] = {}
            for gender in CLEAN_MEAS_FILEPATHS[study][year]:
                # start & end years are in there too for nhanes
                if gender not in ["male", "female", "transmasc", "transfemme"]:
                    continue

                # read in relevant data
                filepath = CLEAN_MEAS_FILEPATHS[study][year][gender]
                df = pd.read_csv(filepath)

                # set index col if any
                if study == "TSS":
                    df = df.set_index("Timestamp")
                elif study == "NHANES":
                    df = df.set_index("ID")

                # add differentiated columns for transmasc chest measurements
                if gender == "transmasc":
                    df = separate_transmasc_chests(df)
                # rename bust circumference for trans data
                if "trans" in gender:
                    df = rename_bust(df, gender)

                data[study][year][gender] = df

                # add transmasc sub categories separately too
                if gender == "transmasc":
                    data[study][year]["transmasc - no top surgery"] = df.where(df["top surgery"] == "No").dropna(how="all")
                    data[study][year]["transmasc - top surgery"] = df.where(df["top surgery"] == "Yes").dropna(how="all")

    return data

