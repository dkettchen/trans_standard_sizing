from code_folder.src.refactor.read_clean_data import read_all_data
from code_folder.src.refactor.ranked_torso_measurements import ranked_torso_measurements
from code_folder.src.refactor.transmasc_chest_comparison import transmasc_chest_comparison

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
    # only transmasc data
    # need to differentiate columns between post-op, pre-op binder & pre-op no binder
    # also underbust for comparison
    # -> remove anyone who didn't provide underbust
        # -> save to new file as it'll be sub-100 values
# -> also chest ratios & averages to demonstrate that it's only like 2cm difference on average!

# crotch volume
    # only trans data
    # just count the responses for that question

# how did fit change
    # only trans data
    # separate by trans direction
    # count each combo
# -> also extract percentages for certain cases 
    # ex ppl who fit well or very well & how it changed for them

# fit issues
    # only trans data
    # separate by trans direction
    # counts for each issue
        # -> save as new file

# rating height
    # only trans data
        # -> can save as a separate file 
        # bc we need to do some organising of the data & it's only like 4 columns total

# suggestions
    # only trans data
    # count relevant items
        # -> save as new file

## just columns:

# torso proportions
    # vis all available torso measurements
    # -> just need to find correct columns for each data set
        # -> no need to save as a separate data file I think

# various ratios
    # -> all just raw measurements I think, so should be fine with just columns