from code_folder.lookup import processed_data_folder
from re import split
from code_folder.src.process_data_points.cup_sizes import calculate_cup
from code_folder.utils.convert_unit import convert_measurement

def transmasc_chest_comparison(data:dict):
    """
    takes full data

    isolates transmasc chest data

    writes new files
    """

    # get for each measurement separately bc only one chest measurement was mandatory 
    # -> not everyone will have provided everything, so we want to maximise the data points we CAN get
        # ex. if someone provided bust but not binder or vice versa
    for data_case in ["post-op chest", "binder", "bust"]:

        # get relevant data
        if data_case == "post-op chest": yn = ""
        else: yn = "no "
        surgery = data["TSS"][2026][f"transmasc - {yn}top surgery"]

        # get subset that provided all needed data for this
        get_columns = [f"{data_case} circumference","underbust circumference"]
        comp = surgery.get(get_columns).dropna(how="any")

        # add cup sizes for everyone's ratios
            # I suspect that due to how cup sizes are calculated
            # if chest gets bigger on T, the diff between chest & underbust level may be bigger than it would be on E
        comp["cup size"] = convert_measurement(comp, "cm").rename(columns={
            get_columns[0]: "bust", 
            get_columns[1]: "underbust"
        }).apply(calculate_cup, axis=1)

        comp.to_csv(f"{processed_data_folder}/transmasc_chest_measurements_complete_{split(r"\s",data_case)[0]}.csv")

        print(data_case, comp.shape)

    # TODO
    # compare averages between fully provided data & full data
    # -> if close enough we can just use the complete data's averages in assumption that it's correct





        # -> save to new file as it'll be sub-100 values
    # -> also chest ratios & averages to demonstrate that it's only like 2cm difference on average!
