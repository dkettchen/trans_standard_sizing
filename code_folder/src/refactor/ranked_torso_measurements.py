import pandas as pd
from code_folder.lookup import processed_data_folder

def rank_measurements(row, which:str="all"):
    chest = row["chest"]
    waist = row["waist"]
    hip = row["hip"]

    ranking = {}

    # if chest is biggest
    if chest > waist and chest > hip:
        ranking["biggest"] = "chest"
        # if hip is smallest
        if waist > hip:
            ranking["middle"] = "waist"
            ranking["smallest"] = "hip"
        # if waist is smallest
        elif hip > waist:
            ranking["middle"] = "hip"
            ranking["smallest"] = "waist"
        # if waist and hip are same
        else:
            ranking["smallest"] = "waist & hip"
    # if waist is biggest
    elif waist > chest and waist > hip:
        ranking["biggest"] = "waist"
        # if hip is smallest
        if chest > hip:
            ranking["middle"] = "chest"
            ranking["smallest"] = "hip"
        # if chest is smallest
        elif hip > chest:
            ranking["middle"] = "hip"
            ranking["smallest"] = "chest"
        # if chest and hip are same
        else:
            ranking["smallest"] = "chest & hip"
    # if hip is biggest
    elif hip > chest and hip > waist:
        ranking["biggest"] = "hip"
        # if waist is smallest
        if chest > waist:
            ranking["middle"] = "chest"
            ranking["smallest"] = "waist"
        # if chest is smallest
        elif waist > chest:
            ranking["middle"] = "waist"
            ranking["smallest"] = "chest"
        # if chest and waist are same
        else:
            ranking["smallest"] = "chest & waist"
    # if two biggest meas are same
    elif chest == hip and chest > waist:
        ranking["biggest"] = "chest & hip"
        ranking["smallest"] = "waist"
    elif chest == waist and chest > hip:
        ranking["biggest"] = "chest & waist"
        ranking["smallest"] = "hip"
    elif hip == waist and waist > chest:
        ranking["biggest"] = "waist & hip"
        ranking["smallest"] = "chest"
    # otherwise print
    else:
        print("Couldn't figure out order?", row)
    
    # add middle for equal ones
    if "middle" not in ranking:
        if "&" in ranking["smallest"]:
            ranking["middle"] = ranking["smallest"]
        elif "&" in ranking["biggest"]:
            ranking["middle"] = ranking["biggest"]
        else:
            print("Can't find middle value?", ranking, row)

    # return based on case
    if which=="all":
        return ranking
    return ranking[which]

    # new_row = pd.series(ranking)

    # return new_row

def ranked_torso_measurements(all_data):
    """
    rank chest, waist and hip measurements from biggest to smallest
    
    created files:
    - average measurements where relevant measurement is biggest or smallest (torso_measurements_ranked_averages.csv)
    - counts and percentages of orders of torso measurements (torso_measurements_ranked.csv)
    - counts and percentages of which torso measurement is biggest (torso_measurements_biggest.csv)
    - counts and percentages of which torso measurement is smallest (torso_measurements_smallest.csv)
    """

    data = {}
    averages = {}

    # go through all data
    for study in all_data:
        # studies without all required measurements
        if study in [
            "NHANES", # NHANES doesn't have chest measurements
        ]:
            continue

        data[study] = {}
        averages[study] = {}
        for year in all_data[study]:
            data[study][year] = {}
            averages[study][year] = {}
            for gender in all_data[study][year]:

                # start & end years are in there too for nhanes 
                # & we want to select which transmasc data we are using
                if gender not in ["male", "female", "transmasc - no top surgery", "transmasc - top surgery", "transfemme"]:
                    continue

                # unpack data & drop any empty columns
                df = all_data[study][year][gender].dropna(how="all", axis=1)
                if "transmasc" in gender: # excluding this value here for now until we can fix it in cleaning
                    df = df.mask(df["hip circumference (REQUIRED)"] == 65).dropna(how="all")

                # find correct measurement columns
                chest = None
                for col_name in [
                    "chest circumference",
                    "binder circumference", # transmasc data
                    "post-op chest circumference", # transmasc data
                    "bust circumference",
                    'bust circumference (standing)', # transfemme data
                ]:
                    if col_name in df.columns:
                        chest = col_name
                        break
                if not chest:
                    print(df.columns, gender)

                waist = None
                for col_name in [
                    "natural waist circumference",
                    "natural waist circumference (REQUIRED)", # trans data
                    "waist circumference",
                ]:
                    if col_name in df.columns:
                        waist = col_name
                        break
                if not waist:
                    print(df.columns, gender)

                hip = None
                for col_name in [
                    "hip circumference",
                    "hip circumference (REQUIRED)", # trans data
                ]:
                    if col_name in df.columns:
                        hip = col_name
                        break
                if not hip:
                    print(df.columns, gender)

                height = None
                for col_name in [
                    "height",
                    "height (REQUIRED)", # trans data
                ]:
                    if col_name in df.columns:
                        height = col_name
                        break
                if not height:
                    print(df.columns, gender)


                # get those measurements
                rel_cols = df.get([chest, waist, hip, height]).dropna(how="any").rename(columns={
                    chest: "chest", waist: "waist", hip: "hip", height: "height",
                })

                # rank measurements
                for col in ["biggest", "middle", "smallest"]:
                    rel_cols[col] = rel_cols.apply(rank_measurements, axis=1, args=[col])
                
                # save averages we want to look at
                averages[study][year][gender] = {
                    "avg chest where biggest": round(rel_cols["chest"].where(
                        rel_cols["biggest"] == "chest"
                    ).dropna(how="all").mean(), 2),
                    "avg chest where smallest": round(rel_cols["chest"].where(
                        rel_cols["smallest"] == "chest"
                    ).dropna(how="all").mean(), 2),

                    "avg waist where biggest": round(rel_cols["waist"].where(
                        rel_cols["biggest"] == "waist"
                    ).dropna(how="all").mean(), 2),
                    "avg waist where smallest": round(rel_cols["waist"].where(
                        rel_cols["smallest"] == "waist"
                    ).dropna(how="all").mean(), 2),

                    "avg hip where biggest": round(rel_cols["hip"].where(
                        rel_cols["biggest"] == "hip"
                    ).dropna(how="all").mean(), 2),
                    "avg hip where smallest": round(rel_cols["hip"].where(
                        rel_cols["smallest"] == "hip"
                    ).dropna(how="all").mean(), 2),

                    "avg height": round(rel_cols["height"].mean(), 2),
                }

                # count for each combo
                total = len(rel_cols)
                counts = rel_cols.groupby(
                    ["biggest", "middle", "smallest"]
                ).count().get(["chest"]).rename(
                    columns={"chest":"count"}
                ).reset_index()

                # counts of full combos
                counts["%"] = counts["count"].apply(lambda x: round((x / total) * 100, 2))
                
                # counts of what biggest & smallest meas is
                biggest = counts.groupby("biggest").sum().get(["count", "%"]).sort_values(by="%", ascending=False)
                smallest = counts.groupby("smallest").sum().get(["count", "%"]).sort_values(by="%", ascending=False)
    
                # save data
                data[study][year][gender] = {
                    "count": counts,
                    "biggest": biggest,
                    "smallest": smallest,
                }

    averages_df = pd.DataFrame()
    for study in averages:
        for year in averages[study]:
            for gender in averages[study][year]:
                averages_df[f"{study}_{year}_{gender}"] = averages[study][year][gender]
    averages_df.transpose().to_csv(f"{processed_data_folder}/torso_measurements_ranked_averages.csv")
    # NOTE
    # 80s data once again looking way different from ours, while 2012 data much closer to our values -> more reliable
    # as expected, the ones where waist is biggest meas and where hip is smallest meas are on bigger folks
        # all smallest waist averages are under 95 and all biggest waists avgs are over 110
            # with smallest waists on american military women and biggest waists on our transmascs so far
                # -> compare waist sizes to our NHANES waist & hip data?
                # -> could we do a data point where we check for proportional data 
                # (ex if ppl have above or below for one measurement, what do their other measurements look like?)
        # transmascs are significantly bigger than cis men where chest is biggest (around 120 instead of around 104)
        # cis men's chest is bigger if smallest both than where it's biggest for cis men and where it's smallest for transmascs
            # -> presumably bc on cis men chest can only be smallest if fat on belly and hip, 
            # while hip is nigh-always big on transmascs
        # transfemme hip is bigger than anyone else's where it's biggest
            # bigger chest & narrower hip bones than afabs, but also boobs where cis men don't have those
            # -> makes it harder for hip to be biggest, so I guess it needs to be on a bigger person
            # or this is simply the amount that transfemme hip fat compares to cis men?
    # also transfemme averages are all more hour-glass shaped than the cis male ones
    # our trans ppl are also slightly taller than american military personnel apparently lol
        # with transmascs being around 10cm shorter than the cis men
        # and transfemmes being around 15cm taller than the cis women

    # combine ranked data
    collect_data = {
        "count": [],
        "biggest": [],
        "smallest": [],
    }
    for study in data:
        for year in data[study]:
            for gender in data[study][year]:
                for d in ["count", "biggest", "smallest"]:

                    df = data[study][year][gender][d]
                    df["study"] = study
                    df["year"] = year
                    df["gender"] = gender

                    collect_data[d].append(df)
    # concat & save
    for d in ["count", "biggest", "smallest"]:
        final_df = pd.concat(collect_data[d])
        final_df = final_df.sort_values(by=["study", "year", "gender", "%"], ascending=False)

        if d == "count":
            filename = "ranked"
        else:
            filename = f"{d}"
        final_df.to_csv(f"{processed_data_folder}/torso_measurements_{filename}.csv")
    # NOTE
    # for anyone other than cis men, the biggest order category is hip-chest-waist 
    # (for cis men it's the second biggest category after chest-hip-waist)
    # for nearly everyone waist is the smallest measurement for 90% of people
        # the only exception is post-op transmascs, where sometimes it's the chest instead 
        # (18% chest smallest and only 80% waist smallest)