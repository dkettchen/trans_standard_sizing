from code_folder.src.refactor.read_all_data import read_all_data

from code_folder.src.refactor.ranked_torso_measurements import ranked_torso_measurements
from code_folder.src.refactor.transmasc_chest_comparison import transmasc_chest_comparison
from code_folder.src.refactor.fit_change import fit_change
from code_folder.src.refactor.fit_issues import get_fit_issues
from code_folder.src.refactor.rating_height import rating_height
from code_folder.src.refactor.suggestions import parse_suggestions
from code_folder.src.refactor.calculate_cup_sizes import calculate_cup_sizes, cups_by_height, transition_related_cup_sizes
from code_folder.src.refactor.crotch_volume import crotch_volume

from code_folder.lookup import charts_folder
from code_folder.src.refactor.vis_fit_issues import vis_fit_issues
from code_folder.src.refactor.vis_cup_sizes import vis_cup_sizes

# switch for turning vis on or off to speed up running time if no vis is needed
vis_things = True

# get all our clean data, both from TSS and from gen pop data
data = read_all_data()

# TODO implement various processing funcs that will take that data & extract what we want to investigate from it

# TODO differentiate between data points we need to process vs ones we just need to select certain columns for
    # -> process ones should be saved as new files
    # -> column ones should have some means of automatically retrieving the columns/config they need from full data files

# TODO I also wanna check some of the ANSUR data against the NHANES data bc I am sus of the ANSUR data
# -> compare f.e. the waist & hip measurements

## processed data:

# what is people's biggest, middlest and smallest torso measurement
ranked_torso_measurements(data)
    # creates 4 files with the following naming format: torso_measurements_{specific info}.csv
    # in processed files folder

# chest measurements for transmascs
transmasc_chest_comparison(data)
    # creates 4 files with the following naming format: transmasc_chest_measurements_{case}.csv|.json
    # in processed files folder

# how did fit change
fit_change(data)
    # only trans data
    # separate by trans direction
    # count each combo
# -> also extract percentages for certain cases 
    # ex ppl who fit well or very well & how it changed for them

# fit issues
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
rating_height(data)
    # two files, one for each direction with 
    # how people rated themselves by afab & amab standards (short, average, tall)
    # and their actual height to compare

# suggestions
parse_suggestions(data, print_info=False)
    # one file with counts for different items for transmascs & transfemmes respectively

# compare cup sizes between transfemmes & cis women
calculate_cup_sizes(data)
    # 4 files
    # one for each data set w underbust measurements' actual cup sizes & average measurments per cup size
    # one comparing all of their cup sizes & percentages, as well as proportionally adjusted cup sizes of the transfemmes
if vis_things:
    cup_sizes_fig = vis_cup_sizes()
    cup_sizes_fig.write_image(
        f"{charts_folder}/cup_sizes.png",
        width=1200,
        height=500,
    )
# TODO is there any way we can get a bell curve to go with each trace to make it look nicer???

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

## just columns:

# crotch volume
    # only trans data
    # just count the responses for that question
crotch_volume(data)

# torso proportions
    # vis all available torso measurements
    # -> just need to find correct columns for each data set
        # -> no need to save as a separate data file I think

# proportions by reported pre-transition fit -> one diagram for each category, 
# so we can see if the shapes align more closely for f.e. very well folks

# various ratios
    # -> all just raw measurements I think, so should be fine with just columns

# quadrants comparing biggest or average torso measurement & height 
# -> as grading assumes going from small/small to big/big 
# & I wanna see just how many ppl won't be served by that I guess
