"""
I FOUND CAESAR DATA FINALLY AAAAHHH https://humanshape.org/CAESAR/ 
You can download that shit for free unlike the models, idk how I missed that before

NOTES:
- there is sampling involved
- US was chosen bc biggest population in NATO, netherlands bc tallest, italian bc shortest
    - file only seems to include US one tho, I guess the others only did scans, not normal measurements hm

- the men's data doesn't have an underbust measurement
- the waist measurement is unspecified, simply labelled as "preferred" (ok bud sure)
"""
from re import split, sub
import pandas as pd
from code_folder.src.parsing_gen_pop_data.column_lookup import CAESAR

# filepaths to reuse
files_folder = "code_folder/files"
raw_folder = f"{files_folder}/gen_pop_data/CAESAR"
raw_legend_filepath = f"{raw_folder}/legend_raw.txt"
legend_filepath = f"{raw_folder}/legend.csv"
CAESAR_Anthro_US = f"{raw_folder}/CAESAR_Anthro_US.csv"
USExtractedAnthro = f"{raw_folder}/USExtractedAnthro.csv"
clean_folder = f"{files_folder}/gen_pop_data_clean"

# step 1: format our legend into csv
def format_legend():
    """
    reads in the raw txt file of the legend table copied from the pdf documentation (I) 
    and formats it into a nice, clean csv file instead
    """

    # read in txt raw file
    with open(raw_legend_filepath, "r") as txt_file:
        raw_data = txt_file.readlines()

    header_row = None
    all_rows = []

    for raw_l in raw_data:
        # remove newlines
        line = raw_l.strip()

        # if it's a row
        if line[0].isnumeric():
            # extract index number
            index_number = split(r"\s", line)[0]

            if header_row in line:
                line = line[:-len(header_row)]
                if line.isnumeric():
                    continue

            # remove number from line
            line = line[len(index_number)+1:]
            index_number = int(index_number)

            # identify first column (is all caps) & separate from remainder
            for i in range(len(line)):
                char = line[i]
                if char.upper() != char:
                    first_col = line[:i-2]
                    second_part = line[i-1:]
                    break

            # easier to just write out the rows that have a second column
            # -> split into second & third col data
            if index_number in [1, 8, 10, 13, 14, 15, 16, 18, 25, 27, 28, 29, 41, 42, 43, 44, 49, 58, 59, 60, 61]:
                split_part = None
                # often the ending bit is repeated in both columns -> split by that & reattach it
                for ending in [", Sitting", "Circumference", "Length", "Breadth", "Height"]:
                    if ending in second_part:
                        split_part = [(i + ending).strip() for i in split(ending,second_part) if len(i.strip())>1]
                        break
                # for some of them, the ending is only in the second column not the third -> remove it from the third
                if split_part and " ".join(split_part) != second_part:
                    ending = split(r"\s", split_part[0])[-1]
                    split_part[1] = split_part[1][:-len(ending)]
                
                if split_part:
                    second_col = split_part[0]
                    third_col = split_part[1]
            else: # otherwise all of the second part is the third column -> no second column data
                second_col = None
                third_col = second_part

            final_cols = [index_number, first_col, second_col, third_col]

        else: # if it's the header row
            header_row = line

            index_number = split(r"\s", line)[0]
            line = line[len(index_number)+1:]

            split_part = [(i + " Name").strip() for i in split(" Name", line) if len(i.strip())>1]

            final_cols = [index_number] + split_part

        if len(all_rows) > 1 and final_cols[0] != all_rows[-1][0] + 1:
            continue
        all_rows.append(final_cols)

    df = pd.DataFrame(all_rows[1:], columns=all_rows[0]).set_index("No.")

    df.to_csv(legend_filepath)

# step 2: format actual data
def read_caesar():
    """
    - reads in caesar files
    - removes (mm) suffixes from columns
    - retrieves relevant columns
    - renames columns to be closer to naming convention of other files
    - writes new files
    """
    # read in legend
    legend = pd.read_csv(legend_filepath).set_index("No.", drop=True)

    df_list = []

    # read in files
    for filepath in [CAESAR_Anthro_US, USExtractedAnthro]:

        df = pd.read_csv(filepath).dropna(how="all", axis=1)
        # remove (mm) suffix from columns
        df = df.rename(columns={c: sub(r" \(mm\)","",c) for c in df.columns})

        # turn mm into cm
        for col in list(legend["Data File Name"]) + [
            "Reported Height",
            "Spine-to-Shoulder",
            "Spine-to-Elbow",
            "Shoulder to Wrist",
            "Shoulder to Elbow",
            "Armscye Circumference",
            "Chest Circumference Under Bust",
            "Chest Girth at Scye",
            "Face Length",
            "Sitting Height",
            "TTR 1",
            "TTR 2",
            "TTR 3",
            "Total Crotch Length"
        ]:
            if "weight" in col.lower(): # weight is not in mm
                continue
            if col in df.columns:
                df[col] = df[col].apply(lambda x : x/10)

        second_renaming_dict = {}
        for col in df:
            if col in CAESAR["to_compare"] and col not in CAESAR["renaming_dict"]:
                if col.upper() != col:
                    second_renaming_dict[col] = col.lower()

        df = df.get(
            [col for col in CAESAR["to_compare"] if col in df.columns]
        ).rename(columns=CAESAR["renaming_dict"]).rename(columns=second_renaming_dict)

        df_list.append(df.set_index("ID", drop=True))

    # combine two files' data
    combo_df = df_list[0].join(df_list[1])

    # make sure all numbers are rounded to 1 decimal point
    for col in combo_df.columns:
        if col not in ["gender", "age"]:
            combo_df[col] = combo_df[col].apply(lambda x : round(x, 2))

    # separate by gender
    for gender in ["male", "female"]:
        gender_df = combo_df.where(combo_df["gender"].str.lower() == gender).dropna(how="all")
        gender_df["gender"] = gender_df["gender"].apply(lambda x : x[0].upper())
        
        # save to files
        gender_df.to_csv(f"{clean_folder}/CAESAR_2002_{gender}_in_cm.csv")


    # CAESAR_Anthro_US cols not in legend's Data File Name column:
        # Gender
        # Recorder
        # Measurer
        # Age
        # Race
        # Reported Height
        # Reported Weight
        # Spine-to-Shoulder
        # Spine-to-Elbow
        # Shoulder to Wrist
        # Shoulder to Elbow
        # Armscye Circumference
        # Chest Circumference Under Bust
        # Chest Girth at Scye
        # Face Length
        # Sitting Height
        # TTR 1
        # TTR 2
        # TTR 3
        # Total Crotch Length
        # BMI
        # SH/S
        # Waist/Hip
        # Chest/Waist
    # all USExtractedAnthro's columns are included

if __name__ == "__main__":
    # format_legend()
    read_caesar()