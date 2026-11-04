import pandas as pd
from string import ascii_uppercase

# TODO test!
def calculate_cup(row:pd.Series):
    """
    takes a row with "bust" and "underbust" values in inches
    
    returns the calculated cup size in letter size
    """
    difference = row["bust"] - row["underbust"]

    counter = 0.5

    if difference <= counter:
        return "AA"
    
    for letter in ascii_uppercase:
        if difference > counter and difference <= counter + 1:
            return letter
        counter += 1

