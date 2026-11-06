import pandas as pd

def height_increments(srs:pd.Series):
    """
    identifies which 5cm height increment the heights in the given series fall into

    returns a new series with height increment values ("[low height]-[high height]" -> ex. "170-185")
    """

    # amount of cm we're looking for increments of
    increment = 5

    # from bottom to top of nearest increment
    increments = srs.apply(lambda x: f"{int(x-x%increment)}-{int(x-x%increment+increment)}")

    return increments

