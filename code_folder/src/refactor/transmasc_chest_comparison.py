from code_folder.lookup import processed_data_folder
from re import split
from code_folder.src.process_data_points.cup_sizes import calculate_cup
from code_folder.utils.convert_unit import convert_measurement
from code_folder.utils.standard_deviation import standard_deviation
from json import dump

def transmasc_chest_comparison(data:dict):
    """
    takes full data

    isolates transmasc chest data & calculates various data points

    writes new files all prefixed by "transmasc_chest_measurements":
    - saves data for the following cases:
        - post-op (chest) - data from people who have had top surgery
        - binder - data from people who haven't had top surgery and provided binder chest measurements
        - bust - data from people who haven't had top surgery and provided unbound chest measurements
    - "{prefix}_complete_{case}.csv" files contain the following columns: 
        - Timestamp - unique identifier
        - {relevant chest case} circumference - measurement in cm
        - underbust circumference - measurement in cm
        - cup size - letter cup size calculated from difference between chest and underbust 
        (chests are generally always bigger than their underbust even when flat-chested. 
        I measured some of these people in person, I can attest to post-op people literally flatter-chested 
        than myself (whose post-op measurements came out to an A cup) still ending up with a ~B cup here)
        - difference - how much bigger the chest is than the underbust in cm 
        (ex. if chest is 100 and underbust is 95, difference will be 5)
        - ratio - ratio between chest and underbust (ex. if chest is 100 and underbust is 95, ratio will be 1.05)
    - the "{prefix}_averages.json" file contains summary information:
        - {
            case: {
                "averages_complete_data": { # averages from data where both measurements were provided
                    "{case} circumference": float, # average chest measurement
                    "underbust circumference": float, # average underbust measurement
                    "difference": float, # average difference between them
                    "ratio": float # average ratio between them
                },
                "averages_all_data_for_surgery_status": { # averages for all participants of this surgery status
                    "{case} circumference": float, # all provided chest measurements even if no underbust
                    "underbust circumference": float # all provided underbust measurements even if no chest
                },
                "standard_deviation_complete_data": { # standard deviation for each item where both measurements were provided
                    "{case} circumference": float, # standard deviation for chest measurement
                    "underbust circumference": float, # standard deviation for underbust measurement
                    "difference": float, # standard deviation for difference
                    "ratio": float # standard deviation for ratio
                },
                "standard_deviation_all_data_for_surgery_status": { # standard deviation for all data of surgery status
                    "{case} circumference": float, # standard deviation for all chest measurements of this type
                    "underbust circumference": float # standard deviation for all underbust measurements of this surgery status
                }
            },

            ...

            "summary": {
                "average_bust_to_post-op_chest_difference": float,
                "average_binder_ease_required": float,
                "standard_deviation_for_binder_ease": float,
                "reasonable_binder_ease_max": float,
                # each of these is followed by a comment explaining what the data point describes
            }
        }
    """

    avg_dict = {}

    # get for each measurement separately bc only one chest measurement was mandatory 
    # -> not everyone will have provided everything, so we want to maximise the data points we CAN get
        # ex. if someone provided bust but not binder or vice versa
    for data_case in ["post-op chest", "binder", "bust"]:

        # get relevant data
        if data_case == "post-op chest": yn = ""
        else: yn = "no "
        surgery = data["TSS"][2026]["measurements"][f"transmasc - {yn}top surgery"]

        # make sure required columns weren't removed by cleaning 
        # to ensure averages will be correctly calculated for full data
        if data_case != "post-op chest":
            surgery = surgery.where(surgery["underbust circumference"].notna()).dropna(how="all")
        else:
            surgery = surgery.where(surgery[f"{data_case} circumference"].notna()).dropna(how="all")

        # get subset that provided all needed data for this
        get_columns = [f"{data_case} circumference","underbust circumference"]
        comp = surgery.get(get_columns).dropna(how="any")

        # add cup sizes for everyone's ratios
            # I suspect that due to how cup sizes are calculated
            # if chest gets bigger on T, the diff between chest & underbust level may be bigger than it would be on E
            # ex. I remember the people we measured at MVP, and the corresponding responses are A-C cups, with most being Bs
                # those mfs were flatter than me post-op 
                    # my measurements have been around a 2cm diff since top surgery -> would be an A cup
                # -> it must literally just be the shape of the ribcage as expanded on T
        comp["cup size"] = convert_measurement(comp, "cm").rename(columns={
            get_columns[0]: "bust", 
            get_columns[1]: "underbust"
        }).apply(calculate_cup, axis=1)

        comp["difference"] = comp[get_columns[0]] - comp[get_columns[1]]
        comp["difference"] = comp["difference"].apply(round, args=[2])

        comp["ratio"] = comp[get_columns[0]] / comp[get_columns[1]]
        comp["ratio"] = comp["ratio"].apply(round, args=[2])

        comp.to_csv(f"{processed_data_folder}/transmasc_chest_measurements_complete_{split(r"\s",data_case)[0]}.csv")

        avg_dict[data_case] = {
            "averages_complete_data" : comp.get(
                get_columns + ["difference", "ratio"]
            ).mean().apply(round, args=[2]).to_dict(),

            "averages_all_data_for_surgery_status" : surgery.get(
                get_columns
            ).mean().apply(round, args=[2]).to_dict(),

            "standard_deviation_complete_data": comp.get(
                get_columns + ["difference", "ratio"]
            ).apply(standard_deviation).to_dict(),

            "standard_deviation_all_data_for_surgery_status": surgery.get(
                get_columns
            ).apply(standard_deviation).to_dict(),

        }

    avg_dict["summary"] = {
        "average_bust_to_post-op_chest_difference": \
            round(avg_dict["bust"]["averages_complete_data"]["difference"] \
            - avg_dict["post-op chest"]["averages_complete_data"]["difference"], 2),
        "average_bust_to_post-op_chest_difference - comment" : "average difference in cm between post-op chests and unbound busts"\
            +" (on average people go down around 2 cup sizes with top surgery)",

        "average_binder_ease_required": \
            round(avg_dict["binder"]["averages_complete_data"]["difference"] \
            - avg_dict["post-op chest"]["averages_complete_data"]["difference"], 2),
        "average_binder_ease_required - comment" : "average difference in cm between post-op chests and bound chests",

        "standard_deviation_for_binder_ease": \
            round(avg_dict["binder"]["standard_deviation_complete_data"]["difference"] \
            - avg_dict["post-op chest"]["standard_deviation_complete_data"]["difference"], 2),
        "standard_deviation_for_binder_ease - comment" : "standard deviation difference between post-op chests and bound chests",
    }
    avg_dict["summary"]["reasonable_binder_ease_max"] = avg_dict["summary"]["average_binder_ease_required"] \
        + avg_dict["summary"]["standard_deviation_for_binder_ease"]
    avg_dict["summary"]["reasonable_binder_ease_max - comment"] = "if you add roughly this much ease, "\
        +"it should be able to accomodate most bound chests, without messing up look for post-op ones'"

    with open(f"{processed_data_folder}/transmasc_chest_measurements_averages.json", "w") as json_file:
        dump(avg_dict, json_file, indent=4)



    # TODO
    # compare averages between fully provided data & full data
    # -> if close enough we can just use the complete data's averages in assumption that it's correct





        # -> save to new file as it'll be sub-100 values
    # -> also chest ratios & averages to demonstrate that it's only like 2cm difference on average!
