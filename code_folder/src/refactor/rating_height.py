import pandas as pd
import os
from code_folder.lookup import processed_data_folder
TSS_FOLDER = "code_folder/files/separated_data"

def rating_height(data):
    """
    retrieves data on what TSS respondents rated their height as (short, tall, average)
    
    writes a file for each direction with whether the person rated themself short, tall 
    or average by afab and amab standards, as well as their actual height

    the files are in the processed data folder and labelled: height_ratings_{direction}.csv
    """

    # TODO refactor get all data func to work for all data, not just meas data
    demo_filepaths = {
        "TSS": {
            2026: {file[15:-4].lower(): f"{TSS_FOLDER}/{file}" for file in os.listdir(TSS_FOLDER) if "demographic_qs" in file}
        }
    }

    for direction in ["transmasc", "transfemme"]:
        
        # also read in demo data
        demo = pd.read_csv(demo_filepaths["TSS"][2026][direction], index_col="Timestamp")
        # get height rating columns
        demo = demo.get(
            [c for c in demo.columns if "extra" in c]
        ).fillna("No")

        rating = pd.DataFrame(index=demo.index, columns=["afab", "amab", "height"])
        # add height data
        demo["height"] = data["TSS"][2026][direction]["height (REQUIRED)"]
        rating["height"] = demo["height"]

        def get_rating(row, direction, agab):
            """
            takes row with extra tall and extra short columns, the transition direction, 
            and the birth sex we want the rating for
            
            returns if the person rated their height tall, short or average compared to that birth sex

            if someone skipped the question entirely, that will be rated as "average"
            """

            if (direction == "transmasc" and agab == "afab") or (direction == "transfemme" and agab == "amab"):
                target = "trans standards"
            else:
                target = "cis standards"

            tall = False
            short = False
            if target in row["extra tall"] or "both" in row["extra tall"].lower():
                tall = True
            if target in row["extra short"] or "both" in row["extra short"].lower():
                short = True
            if short and tall:
                raise ValueError("Can't be tall and short by the same standards.")
            
            if short:
                return "short"
            elif tall:
                return "tall"
            else:
                return "average"
        
        for col in ["afab", "amab"]:
            rating[col] = demo.apply(get_rating, args=[direction, col], axis=1)
        
        rating.to_csv(f"{processed_data_folder}/height_ratings_{direction}.csv")
