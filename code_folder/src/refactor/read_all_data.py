from typing import Literal
import os
from re import split
import pandas as pd
from code_folder.lookup import separated_files_folder as TSS_FOLDER, clean_gen_pop_folder as GEN_POP_FOLDER
from code_folder.src.refactor.rename_and_separate_chest_measurements import separate_transmasc_chests, rename_bust
from code_folder.utils.height_increment import height_increments

def get_all_filepaths(study:Literal["TSS", "ANSUR", "NHANES", "CAESAR"], year:int=None):
    """
    takes a study acronym and optionally a year the study took place in

    the available studies are:
    - TSS (2026)
    - ANSUR (1988, 2012)
    - NHANES (we currently only have the 2013-2023 data, as it has limited measurement data)
    - CAESAR (2002)

    gets all clean/separated filepaths for the requested study's data

    for studies with multiple years, if a year is provided, it'll only get the file(s) from that year

    for studies with data other than just measurements, it'll also get the other files - ex. for TSS, this includes
    "demo", "standard_sizing" and "survey_origin"

    for all studies it structures the returned dict as follows:
    {year:int : {
            "measurements" : {gender:str : filepath:str}
            any other data:str : {gender:str : filepath:str} | filepath:str (if no gender separation)
    }}
    """

    files = {}
    if study == "TSS":
        for file in os.listdir(TSS_FOLDER):
            # split file name
            split_file_name = split(r"[_\.]",file)

            # extract direction from filename
            if "Trans" in split_file_name[-2]:
                # get transfemme/transmasc item & make it all lower case
                direction = split_file_name[-2].lower()
            else: direction = ""

            if 2026 not in files:
                files[2026] = {}

            # add filepaths to dict
            if "measurements_in_cm" in file: # measurements
                if "measurements" not in files[2026]:
                    files[2026]["measurements"] = {}
                files[2026]["measurements"][direction] = f"{TSS_FOLDER}/{file}"
            elif "demo" in file: # demo data
                if "demo" not in files[2026]:
                    files[2026]["demo"] = {}
                files[2026]["demo"][direction] = f"{TSS_FOLDER}/{file}"
            elif "standard_sizing" in file: # standard sizing data
                if "standard_sizing" not in files[2026]:
                    files[2026]["standard_sizing"] = {}
                files[2026]["standard_sizing"][direction] = f"{TSS_FOLDER}/{file}"
            elif "survey_origin" in file:
                # there's only one survey origin file for everyone
                files[2026]["survey_origin"] = f"{TSS_FOLDER}/{file}"

    elif study == "ANSUR":
        # if a year was specified retrieve it
        years = [1988, 2012]
        if year and year in years:
            years = [year]

        for y in years:
            files[y] = {"measurements":{}}
            for file in os.listdir(GEN_POP_FOLDER):
                if "ANSUR" in file and str(y) in file:
                    # split file name
                    split_file_name = split(r"[_\.]",file)
                    gender = split_file_name[-4]

                    files[y]["measurements"][gender] = f"{GEN_POP_FOLDER}/{file}" 

    elif study == "NHANES":
        for file in os.listdir(GEN_POP_FOLDER): 
            if "NHANES" in file:
                # split file name
                split_file_name = split(r"[_\.]",file)
                year_group = split_file_name[-5]
                gender = split_file_name[-4]

                # if year was provided, only get that year's data, skip all others
                if year and str(year) not in year_group:
                    continue

                if year_group not in files:
                    files[year_group] = {
                        "start": int(year_group[:4]),
                        "end": int(year_group[-4:]),
                        "measurements": {}
                    }

                files[year_group]["measurements"][gender] = f"{GEN_POP_FOLDER}/{file}"
    
    elif study == "CAESAR":
        year = 2002
        files[year] = {"measurements":{}}
        for file in os.listdir(GEN_POP_FOLDER):
            if "CAESAR" in file:
                # split file name
                split_file_name = split(r"[_\.]",file)
                gender = split_file_name[-4]

                files[year]["measurements"][gender] = f"{GEN_POP_FOLDER}/{file}" 

    return files

def read_in_filepath(
    filepath:str, 
    study:Literal["TSS", "ANSUR", "NHANES", "CAESAR"], 
    gender:Literal["male", "female", "transmasc", "transfemme"],
    subject:Literal["measurements", "demo", "standard_sizing", "survey_origin"]
):
    """
    reads in the given file and prepares it 
    according to the relevant study/gender case, 
    including things like setting the index where included, 
    separating transmasc chest measurements, 
    renaming trans bust measurements based on gender case, 
    and adding height increments for easier comparisons

    returns a df
    """

    # read into df
    df = pd.read_csv(filepath)

    # set index col if any
    if study == "TSS":
        df = df.set_index("Timestamp")
    elif study in ["NHANES", "CAESAR"]:
        df = df.set_index("ID")

    if subject == "measurements":
        # add differentiated columns for transmasc chest measurements
        if gender == "transmasc":
            df = separate_transmasc_chests(df)
        # rename bust circumference for trans data
        if "trans" in gender:
            df = rename_bust(df, gender)

        # add height increment column for all measurement data
        height_col = False
        # identify correct column
        for col in df.columns:
            if len(col) >= 6 and col[:6].lower() == "height":
                height_col = col
                break
        if height_col:
            df["height_increment"] = height_increments(df[height_col])

    return df

def read_all_data():
    """
    reads in all available clean/separated data from this (TSS) and our reference studies (ANSUR and NHANES currently)
    
    returns a nested dict with the following format:
    {study:str : {year:int : {
        subject:str : {gender:str : df:pd.DataFrame} | df:pd.DataFrame (if gender isn't differentiated)
    }, ... }, ... }

    subject is at minimum "measurements" in cm, but TSS also includes 
    its other data like "demo", "standard_sizing", and "survey_origin"(co-ed)
    """
    
    # get filepaths
    CLEAN_MEAS_FILEPATHS = {
        "TSS": get_all_filepaths("TSS"),
        "ANSUR": get_all_filepaths("ANSUR"),
        "NHANES": get_all_filepaths("NHANES"),
        "CAESAR": get_all_filepaths("CAESAR"),
    }

    data = {}

    # iterate through all files
    for study in CLEAN_MEAS_FILEPATHS:
        data[study] = {}
        for year in CLEAN_MEAS_FILEPATHS[study]:
            data[study][year] = {"measurements":{}}
            for subject in CLEAN_MEAS_FILEPATHS[study][year]:
                if subject not in ["measurements", "demo", "standard_sizing", "survey_origin"]:
                    continue

                if subject != "survey_origin": # for cases where there is gender differentiated data
                    if subject not in data[study][year]:
                        data[study][year][subject] = {}
                    for gender in CLEAN_MEAS_FILEPATHS[study][year][subject]:

                        # read in relevant data
                        filepath = CLEAN_MEAS_FILEPATHS[study][year][subject][gender]
                        df = read_in_filepath(filepath, study, gender, subject)

                        data[study][year][subject][gender] = df

                        # add transmasc sub categories for top surgery separately too
                        if gender == "transmasc" and subject == "measurements":
                            data[study][year][subject]["transmasc - no top surgery"] = df.where(df["top surgery"] == "No").dropna(how="all")
                            data[study][year][subject]["transmasc - top surgery"] = df.where(df["top surgery"] == "Yes").dropna(how="all")

                        # add transfemme sub categories for progesterone & mammoplasty
                        if gender == "transfemme" and subject == "measurements":
                            # people who had neither
                            data[study][year][subject]["transfemme - no progesterone or breast augmentation"] = df.where(
                                (df["progesterone"] == "No") & (df["breast augmentation"] == "No")
                            ).dropna(how="all")
                            # people who had progesterone (total)
                            data[study][year][subject]["transfemme - progesterone"] = df.where(df["progesterone"] == "Yes").dropna(how="all")
                            # people who had mammoplasty (total)
                            data[study][year][subject]["transfemme - breast augmentation"] = df.where(df["breast augmentation"] == "Yes").dropna(how="all")
                            # people who only had progesterone
                            data[study][year][subject]["transfemme - progesterone only"] = df.where(
                                (df["progesterone"] == "Yes") & (df["breast augmentation"] == "No")
                            ).dropna(how="all")
                            # people who only had mammoplasty
                            data[study][year][subject]["transfemme - breast augmentation only"] = df.where(
                                (df["progesterone"] == "No") & (df["breast augmentation"] == "Yes")
                            ).dropna(how="all")
                            # people who had both
                            data[study][year][subject]["transfemme - progesterone and breast augmentation"] = df.where(
                                (df["progesterone"] == "Yes") & (df["breast augmentation"] == "Yes")
                            ).dropna(how="all")

                else: # for survey origin which isn't gender differentiated
                    # read in relevant data
                    filepath = CLEAN_MEAS_FILEPATHS[study][year][subject]
                    df = read_in_filepath(filepath, study, None, subject)

                    data[study][year][subject] = df

    return data




