from code_folder.src.refactor.read_all_data import read_all_data

from code_folder.src.refactor.ranked_torso_measurements import ranked_torso_measurements
from code_folder.src.refactor.transmasc_chest_comparison import transmasc_chest_comparison
from code_folder.src.refactor.fit_change import fit_change
from code_folder.src.refactor.fit_issues import get_fit_issues
from code_folder.src.refactor.rating_height import rating_height
from code_folder.src.refactor.suggestions import parse_suggestions
from code_folder.src.refactor.calculate_cup_sizes import calculate_cup_sizes, cups_by_height, transition_related_cup_sizes
from code_folder.src.refactor.check_cups_against_abrathatfits import check_cups
from code_folder.src.refactor.crotch_volume import crotch_volume
from code_folder.src.refactor.find_size_meas import find_size_meas
from code_folder.src.refactor.chest_v_hip import chest_v_hip

from code_folder.lookup import charts_folder
from code_folder.src.refactor.vis_chest_v_hip import vis_chest_v_hip
from code_folder.src.refactor.vis_fit_issues import vis_fit_issues
from code_folder.src.refactor.vis_cup_sizes import vis_cup_sizes
from code_folder.src.refactor.vis_torso_proportions import vis_torso_proportions
from code_folder.src.refactor.vis_letter_sizes import vis_letter_sizes
from code_folder.src.refactor.vis_crotch_vol import vis_crotch_volume
from code_folder.src.refactor.vis_two_ratios import vis_ratios
from code_folder.src.refactor.vis_scars import vis_scars
from code_folder.src.refactor.vis_scar_placement import vis_scar_placement

from re import sub

# switch for turning vis on or off to speed up running time if no vis is needed
vis_things = False
print(f"Visualisation is turned {'on' if vis_things else 'off'}")

# get all our clean data, both from TSS and from gen pop data
print("Reading in all data...")
data = read_all_data()

# TODO implement various processing funcs that will take that data & extract what we want to investigate from it

# TODO differentiate between data points we need to process vs ones we just need to select certain columns for
    # -> process ones should be saved as new files
    # -> column ones should have some means of automatically retrieving the columns/config they need from full data files

print("Processing data...")

## processed data:

# what is people's biggest, middlest and smallest torso measurement
print("Ranking torso measurements...")
ranked_torso_measurements(data)
    # creates 4 files with the following naming format: torso_measurements_{specific info}.csv
    # in processed files folder
print("Comparing chest and hip circumference...")
# is chest or hip bigger & what is the difference between them
chest_v_hip(data)
if vis_things:
    for data_case in ["biggest", "difference"]:
        fig = vis_chest_v_hip(data_case)
        fig.write_image(
            f"{charts_folder}/chest_v_hip_{data_case}.png",
            width=1000,
            height=600,
        )

# chest measurements for transmascs
print("Comparing transmasc chest measurements...")
transmasc_chest_comparison(data)
    # creates 4 files with the following naming format: transmasc_chest_measurements_{case}.csv|.json
    # in processed files folder

# how did fit change
print("Checking how fit changed...")
fit_change(data)
    # only trans data
    # separate by trans direction
    # count each combo
# -> also extract percentages for certain cases 
    # ex ppl who fit well or very well & how it changed for them

# fit issues
print("Checking for fit issues...")
get_fit_issues(data)
    # creates files for fit issues by direction in total & by height category (short, average, tall)
    # a file of the numbers those height categories were calculated as
    # and a file of the average number of fit issues for each direction's total & categories
if vis_things:
    fit_issues_fig_dict = vis_fit_issues()
    for direction in fit_issues_fig_dict:
        for c in fit_issues_fig_dict[direction]:
            fig = fit_issues_fig_dict[direction][c]

            fig.write_image(
                f"{charts_folder}/fit_issues_{direction}_{c}.png",
                width=1000,
                height=500,
            )

# rating height
print("Checking how height was rated...")
rating_height(data)
    # two files, one for each direction with 
    # how people rated themselves by afab & amab standards (short, average, tall)
    # and their actual height to compare

# suggestions
print("Parsing suggestions...")
parse_suggestions(data, print_info=False)
    # one file with counts for different items for transmascs & transfemmes respectively

# compare cup sizes between transfemmes & cis women
print("Calculating cup sizes...")
calculate_cup_sizes(data)
    # 4 files
    # one for each data set w underbust measurements' actual cup sizes & average measurments per cup size
    # one comparing all of their cup sizes & percentages, as well as proportionally adjusted cup sizes of the transfemmes
if vis_things: # TODO is there any way we can get a bell curve to go with each trace to make it look nicer???
    cup_sizes_fig = vis_cup_sizes()
    cup_sizes_fig.write_image(
        f"{charts_folder}/cup_sizes.png",
        width=1200,
        height=500,
    )
cups_by_height(data)
    # calculate cup sizes for height increments with more than 1 person across all data sets
        # (ie between 165 and 185 in these data sets)
        # -> to compare cup sizes of cis women & transfemmes of same height
        # makes one file for each increment, with % of that height respondants of relevant data set that had each cup size
if vis_things:
    cup_sizes_by_height_fig_dict = vis_cup_sizes("by_height")
    for incr in cup_sizes_by_height_fig_dict:
        fig = cup_sizes_by_height_fig_dict[incr]
        fig.write_image(
            f"{charts_folder}/cup_sizes_{incr}.png",
            width=1200,
            height=500,
        )
transition_related_cup_sizes(data)
    # - transfemmes grouped by 
        # - whether they've had surgery or no 
        # - whether they're on progesterone or no
if vis_things:
    cup_sizes_fig = vis_cup_sizes("transfemme_categories")
    cup_sizes_fig.write_image(
        f"{charts_folder}/cup_sizes_transfemmes.png",
        width=1200,
        height=500,
    )
check_cups(data) # for transfemmes who supplied all abrathatfits required measurements, 
                 # get their measurements & the cup sizes we calculated for them


# get prospective sizes of people to check their actual measurements by size
print("Assigning letter sizes...")
find_size_meas(data)
if vis_things:
    letter_size_fig_dict = vis_letter_sizes()
    for direction in letter_size_fig_dict:
        meas_fig = letter_size_fig_dict[direction]["measurements"]
        art_fig = letter_size_fig_dict[direction]["artificial sizes"]
        ratio_fig = letter_size_fig_dict[direction]["ratios"]

        meas_fig.write_image(
            f"{charts_folder}/letter_sizes_average_measurements_{direction}.png",
            width=800,
            height=500,
        )
        art_fig.write_image(
            f"{charts_folder}/letter_sizes_artificial_measurements_{direction}.png",
            width=800,
            height=500,
        )
        ratio_fig.write_image(
            f"{charts_folder}/letter_sizes_average_ratios_{direction}.png",
            width=800,
            height=500,
        )

# TODO add other torso measurement (ie low waist, underbust, etc) to prep for grading

## just columns:

# crotch volume
    # only trans data
    # just count the responses for that question
print("Checking for reported crotch volume...")
crotch_volume(data)
if vis_things:
    fig = vis_crotch_volume()
    fig.write_image(
        f"{charts_folder}/crotch_volume.png",
        width=800,
        height=500,
    )

# torso proportions
    # vis all available torso measurements
    # -> just need to find correct columns for each data set
        # -> no need to save as a separate data file I think
if vis_things:
    print("Visualising torso proportions...")
    torso_fig_dict = vis_torso_proportions(data)
    for c in torso_fig_dict:
        fig = torso_fig_dict[c]
        fig.write_image(
            f"{charts_folder}/torso_proportions_{c}.png",
            width=1000,
            height=500,
        )

# proportions by reported pre-transition fit -> one diagram for each category, 
# so we can see if the shapes align more closely for f.e. very well folks
if vis_things:
    print("Visualising torso proportions by reported pre-transition fit...")
    torso_fig_dict = vis_torso_proportions(data, "by_fit")
    for c in torso_fig_dict:
        fig = torso_fig_dict[c]
        fig.write_image(
            f"{charts_folder}/torso_proportions_{c}.png",
            width=1000,
            height=500,
        )

# various ratios
if vis_things:
    print("Comparing measurements to height and to body circumference...")
    print("Warning: this one takes a while!")
    for meas in [
        "shoulder",
        "chest", 
        "waist",
        "low waist",
        "hip", 
        "underbust circumference",

        "front width",
        "back width",
        "shoulder width (front)",
        "shoulder width (back)",
        "clavicle to waist",
        "nipple distance",

        "arm length",
        "wrist circumference",
        "elbow circumference",
        "bicep circumference",

        "inseam",
        "outseam",
        "rise",
        "ankle circumference",
        "calf circumference",
        "knee circumference",
        "thigh circumference",

        "head circumference",
        "neck circumference",
        "base of neck circumference",
    ]:
        print("Comparing: ",meas)
        fig_dict = vis_ratios(data, meas)
        for direction in fig_dict:
            fig = fig_dict[direction]
            fig.write_image(
                f"{charts_folder}/ratios/ratios_{meas}_{direction}.png",
                width=1000,
                height=600,
            )

# transmasc scar measurements compared to chest & height
    # make a new func bc it's only transmascs & we only need to look at chest not full torso measurements
if vis_things:
    print("Compare transmasc scar measurements to height and chest circumference")
    for scar_meas in [
        'clavicle to inner end', 
        'between inner ends',
        'clavicle to outer end', 
        'between outer ends',
        'clavicle to the lowest/bending/middle point',
        'between lowest/bending/middle points',
    ]:
        fig = vis_scars(data, scar_meas)
        fig.write_image(
            f"{charts_folder}/ratios/transmasc_scar_ratios_{sub("/", "_",scar_meas)}.png",
            width=1000,
            height=600,
        )
# transmasc scar placement visualised
print("Visualising transmasc scar placement...")
scar_fig = vis_scar_placement(data)
scar_fig.write_image(
    f"{charts_folder}/transmasc_scar_shapes.png",
    width=800,
    height=800,
)

# quadrants comparing biggest or average torso measurement & height 
# -> as grading assumes going from small/small to big/big 
# & I wanna see just how many ppl won't be served by that I guess
if vis_things:
    print("Visualising torso proportions by height...")
    height_fig = vis_torso_proportions(data, "by_height")
    height_fig.write_image(
        f"{charts_folder}/torso_vs_height.png",
        width=800,
        height=800,
    )
    trans_only_height_fig = vis_torso_proportions(data, "by_height_trans_only")
    trans_only_height_fig.write_image(
        f"{charts_folder}/torso_vs_height_trans_only.png",
        width=800,
        height=800,
    )
