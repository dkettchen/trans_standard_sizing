from re import sub, split
import pandas as pd
from code_folder.lookup import processed_data_folder

# items to look for and what does and does not count towards them for parsing
items = {
    "yes": {
        "pants": [
            "pant", "trouser", "bottom", "chino", "cargo", 
            "jean", "jogger", "slack", 
            "suit", "3-piece", "three piece","formal",
        ],
        "shorts": [
            "shorts", "trunks"
        ],
        "underwear bottoms": [
            "trunks", "boxer", "underwear", "panty", "panties", "brief", "underpants"
        ],
        "bra": [
            "bra",
        ],
        "lingerie": [
            "lingerie", "sexy", 
        ],
        "swimwear": [
            "swim", "speedo", "bikini",
        ],
        "dress": [
            "dress", "maxi", "pinafore",
        ],
        "shirt": [
            "shirt", "button-up", "long-sleeve", "suit", "3-piece", "three piece","formal", "button-down",
        ],
        "t-shirt": [
            "t-shirt",
        ],
        "skirt": [
            "skirt"
        ],
        "waistcoat": [
            "waistcoat", "vest", "3-piece", "three piece",
        ],
        "jacket": [
            "coat", "jacket", "blazer", "suit","formal",
        ],
        "suitwear": [
            "suit", "dress shirt", "dress trouser", "dress pant", 
            "waistcoat", "vest", "button-up", "shirt", "formal",
            "tux", "sport coat", "3-piece", "three piece",
        ],
        "jumpsuit": [
            "overall", "jumpsuit", "dungaree", "romper",
        ],
        "sportswear/athleisure": [
            "sport", "legg", "jogg", "jersey", "track", "runn", "gym",
        ],
        "tank top": [
            "tank", "spaghetti"
        ],
        "blouse": [
            "blouse"
        ],
        "tops": [
            "top", "shirt", "blouse", "upper body",
        ],
        "shoes": [
            "shoe", "flats",
        ],
        "nightwear": [
            "pyjama", "pajama",
        ]
        # shoes (shouldn't be here but I guess we'll count it if people put it)
        # scrubs / workwear
        # adjustable waists (this is not a garment babes)
        # alternative clothes
        # extra designs
        # extra bits
        # longer sleeves

        


    },
    "no": {
        "pants": [
            "panty", "panties", "boxer shorts", "underpants", "shorts",
            "suited", "jumpsuit", "t-shirt", "shirt dress", "swim", "track",
            "jacket","button-up shirt",
        ],
        "shorts": [
            "boxer shorts",
        ],
        "underwear bottoms": [
            "swim"
        ],
        "bra": [

        ],
        "lingerie": [

        ],
        "swimwear": [

        ],
        "dress": [
            "dress shirt", "dress trouser", "dress pant",
        ],
        "shirt": [
            "t-shirt", "shirt dress",
            "suited", "jumpsuit", "t-shirt", "shirt dress", "swim", "track",
            "jacket", "suit style trousers","scooped neck","turtleneck",
        ],
        "t-shirt": [

        ],
        "skirt": [

        ],
        "waistcoat": [
            "suited", "jumpsuit", "t-shirt", "shirt dress", "swim", "track",
            "jacket", "suit style trousers"
        ],
        "jacket": [
            "waistcoat", "suit style trousers", "suited", "jumpsuit", "t-shirt", "shirt dress", "swim",
            "button-up shirt", "formal trousers",
        ],
        "suitwear": [
            "suited", "jumpsuit", "t-shirt", "shirt dress", "swim", "track",
        ],
        "jumpsuit": [

        ],
        "sportswear/athleisure": [
            "sport coat", # this is a blazer apparently
        ],
        "tank top": [

        ],
        "blouse": [

        ],
        "tops": [

        ],
        "shoes": [

        ],        
        "nightwear": [

        ]
    }
}

def parse_suggestions(data, print_info=False):
    """
    goes through all suggestions people gave in our questionnaire and counts the ones that describe certain items
    
    saves the final counts for transmascs and transfemmes to a file in the processed_data_folder
    """

    suggesto_count = {}
    
    for gender in data["TSS"][2026]["standard_sizing"]:
        if print_info:
            print("💘 Now parsing suggestions for:", gender)

        # make a dict for each direction
        suggesto_count[gender] = {}

        ## get data
        df = data["TSS"][2026]["standard_sizing"][gender]
        # isolate suggestions col
        suggestions_col = df["suggestions"]

        ## format suggestions
        # turn from string back to list
        parsed_col = suggestions_col.apply(
            lambda x: [] if type(x) != str else [v.lower() for v in split(r"([\"'], [\"'])", x[2:-2]) if v[1:3] != ", "]
        )
        # remove dashes for consistency
        parsed_col = parsed_col.apply(
            lambda x: [sub(r"-"," ", y) for y in x]
        )
        # reduce whitespaces to a single whitespace
        parsed_col = parsed_col.apply(
            lambda x: [sub(r"\s+"," ", y) for y in x]
        )
        # reintroduce dashes to make easier to identify
        for word in ["button-up", "button-down", "t-shirt", "long-sleeve", "3-piece"]:
            # t shirt -> t-shirt
            parsed_col = parsed_col.apply(
                lambda x: [sub(sub("-", " ", word),word, y) for y in x]
            )
            # tshirt -> t-shirt
            parsed_col = parsed_col.apply(
                lambda x: [sub(sub("-", "", word),word, y) for y in x]
            )

        first_round = True
        for item in items["yes"]:
            # add a counter for this item if there isn't one yet
            if item not in suggesto_count[gender]:
                suggesto_count[gender][item] = 0

            if print_info:
                print("🔁 Now checking for:", item)

            # for each response's suggestions
            for suggestions in parsed_col:
                if len(suggestions) == 0:
                    # count how many people didn't give any suggestions
                    if first_round: # only during first round to avoid duplicates
                        if "no_suggestions" not in suggesto_count[gender]:
                            suggesto_count[gender]["no_suggestions"] = 0
                        suggesto_count[gender]["no_suggestions"] += 1
                    continue

                for s in suggestions:

                    item_bool = False
                    # look for yes-words for this item in the suggestion
                    for word in items["yes"][item]:
                        if word in s:
                            item_bool = True
                            break
                    
                    # if yes-words were found, check that there is no no-word 
                    # that would disqualify it from being this item
                    if item_bool:
                        for word in items["no"][item]:
                            if word in s:

                                # if there were multiple items included, one that doesn't count and one that does
                                # -> needs to still be counted for the latter
                                if (item in ["pants","shorts"] and word == "boxer shorts" and "swim trunks" in s)\
                                or (item in ["underwear bottoms"] and word == "swim" and "boxer shorts" in s)\
                                or (item in ["shirt", "suitwear"] and word == "t-shirt" and "shirt" in sub("t-shirt", " ", s))\
                                or (item in ["suitwear", "shirt"] and word == "suited" and "button-up" in s)\
                                or (item in ["pants"] and word == "shorts" and "pant" in sub("shorts", " ", s))\
                                or (item in ["pants"] and word == "shorts" and "trouser" in sub("shorts", " ", s))\
                                or (item in ["pants"] and word == "button-up shirt" and "slacks" in s)\
                                or (item in ["jacket"] and word == "button-up shirt" and "blazer" in s)\
                                or (item in ["shirt", "pants"] and word == "jacket" and "suits" in s)\
                                or (item in ["shirt"] and word == "jacket" and "shirts" in s):
                                    continue

                                # if there was a genuine conflict found, report & flip bool
                                if print_info:
                                    print(f"❌ Found exclusion word for {item} in:", s, "-", word)
                                item_bool = False
                                break

                    # if item was found in suggestion, counter go up!
                    if item_bool:
                        suggesto_count[gender][item] += 1
                        if print_info:
                            print(s)

            if first_round: # conclude first round
                first_round = False

    # make plain counts into a dataframe
    suggesto_df = pd.DataFrame(suggesto_count)
    # save as a file
    suggesto_df.to_csv(f"{processed_data_folder}/suggestion_counts.csv", index=True)