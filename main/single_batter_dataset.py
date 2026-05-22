from pybaseball import chadwick_register
import pandas as pd
import numpy as np

## load player ids that I can cross reference with data from other sources
id_table = chadwick_register()

cross = id_table[["key_mlbam", "key_bbref", "name_first", "name_last"]].dropna(subset=["key_mlbam", "key_bbref"])
cross["key_mlbam"] = cross["key_mlbam"].astype(int)

## baseball savant
bev = pd.read_csv("savant_leaderboards/batter_exitvelo_barrels_2015_2025.csv")
bex = pd.read_csv("savant_leaderboards/batter_percentile_ranks_2015_2025.csv")

base_sav = bev.merge(bex, on=["player_id", "season"], how="outer")

## lahman
bstand = pd.read_csv("lahman/Batting.csv")

bstand = bstand.merge(
    cross[["key_mlbam", "key_bbref"]],
    left_on="playerID",
    right_on="key_bbref",
    how="left"
)

## baseball reference
base_bbref = pd.read_csv("baseball_ref/br_batting_2015_2025.csv")

base_bbref["mlbID"] = base_bbref["mlbID"].astype(int)

## statcast
statcast21 = pd.read_csv("statcast/statcast_2021.csv")
statcast22 = pd.read_csv("statcast/statcast_2022.csv")
statcast23 = pd.read_csv("statcast/statcast_2023.csv")
statcast24 = pd.read_csv("statcast/statcast_2024.csv")
statcast25 = pd.read_csv("statcast/statcast_2025.csv")

statcast21 = statcast21[statcast21["description"] == "hit_into_play"]
statcast22 = statcast22[statcast22["description"] == "hit_into_play"]
statcast23 = statcast23[statcast23["description"] == "hit_into_play"]
statcast24 = statcast24[statcast24["description"] == "hit_into_play"]
statcast25 = statcast25[statcast25["description"] == "hit_into_play"]

statcast_cols = [
    "pitch_type", 
    "game_date",
    "game_year",
    "batter", 
    "launch_speed", 
    "launch_angle", 
    "effective_speed", 
    "delta_run_exp", 
    "bat_speed", 
    "estimated_slg_using_speedangle"
    ]

statcast21 = statcast21[statcast_cols]
statcast22 = statcast22[statcast_cols]
statcast23 = statcast23[statcast_cols]
statcast24 = statcast24[statcast_cols]
statcast25 = statcast25[statcast_cols]

scdfs = [statcast21, statcast22, statcast23, statcast24, statcast25]
combined_statcast = pd.concat(scdfs, ignore_index=True)

## large merge block, combine everything I did above here
savant_agg = base_sav

statcast_agg = combined_statcast.groupby(["batter", "game_year"]).agg(
    avg_launch_speed = ("launch_speed", "mean"),
    avg_launch_angle = ("launch_angle", "mean"),
    avg_bat_speed = ("bat_speed", "mean"),
    avg_effective_speed = ("effective_speed", "mean"),
    avg_delta_run_exp = ("delta_run_exp", "mean"),
    avg_est_slg = ("estimated_slg_using_speedangle", "mean"),
    balls_in_play = ("launch_speed", "count")
    ).reset_index()

features = savant_agg.merge(
    statcast_agg,
    left_on = ["player_id", "season"],
    right_on = ["batter", "game_year"],
    how = "left"
)

features = features.merge(
    bstand,
    left_on = ["player_id", "season"],
    right_on = ["key_mlbam", "yearID"],
    how = "left"
)

features = features.merge(
    base_bbref,
    left_on = ["player_id", "season"],
    right_on = ["mlbID", "Season"],
    how = "left"
)

## Get rid of duplicate columns, and rename
cols_to_drop = ["G_y", "AB_y", "R_y", "H_y", "2B_y", "3B_y", "HR_y", 
                "RBI_y", "BB_y", "IBB_y", "SO_y", "HBP_y", "SH_y", 
                "SF_y", "GDP", "SB_y", "CS_y"]
features = features.drop(columns=cols_to_drop)

features = features.rename(columns={
    "G_x": "G", "AB_x": "AB", "R_x": "R", "H_x": "H",
    "2B_x": "2B", "3B_x": "3B", "HR_x": "HR", "RBI_x": "RBI",
    "SB_x": "SB", "CS_x": "CS", "BB_x": "BB", "SO_x": "SO",
    "IBB_x": "IBB", "HBP_x": "HBP", "SH_x": "SH", "SF_x": "SF"
})

## drop irrelevent ones, (I can add something to get them back later this model is already finna be huge)
features = features.drop(columns=[
    "batter", "game_year", "yearID", "playerID", "key_mlbam", 
    "key_bbref", "mlbID", "Season", "Name", "player_name", 
    "last_name, first_name", "stint", "lgID", "Age", "#days", 
    "Lev", "Tm", "teamID"
])

## Remove if player has low number of plate appearances (gets rid of almost all pitchers, as well has batters that could skew any regression)
features = features[features["PA"] >= 100]

## Some more common analytical stuff not on the csv files
features["ISO"] = features["SLG"] - features["BA"]
features["KK/BB"] = features["SO"] / features["BB"]
features["BABIP"] = (features["H"] - features["HR"]) / (features["AB"] - features["SO"] - features["HR"] + features["SF"])

features = features.sort_values(["player_id", "season"])
delta_cols = ["ISO", "KK/BB", "BABIP", "chase_percent", "whiff_percent", 
              "hard_hit_percent", "avg_launch_speed", "avg_hit_speed"]

for col in delta_cols:
    features[col + "_Prev"] = features.groupby("player_id")[col].shift(1)
    features[col + "_Delta"] = features[col] - features[col + "_Prev"]

features["OPS_next"] = features.groupby("player_id")["OPS"].shift(-1)

features = features.sort_values(["season"])

features.loc[features["PA"] < 100, ["chase_percent", "chase_percent_Delta"]] = np.nan
features.loc[features["PA"] < 150, ["k_percent", "bb_percent", "KK/BB", "KK/BB_Delta", "whiff_percent", "whiff_percent_Delta"]] = np.nan
features.loc[features["PA"] < 200, ["gb", "fbld"]] = np.nan
features.loc[features["PA"] < 550, ["ISO", "ISO_Delta"]] = np.nan
features.loc[features["PA"] < 650, ["BABIP", "BABIP_Delta"]] = np.nan


features_training = features[(features["season"] <= 2023) & (features["season"] >= 2016)]
features_validation = features[features["season"] == 2024]
features_prediction = features[features["season"] == 2025]

features_training = features_training.dropna(subset=["OPS_next"])
features_validation = features_validation.dropna(subset=["OPS_next"])

drop_cols = ["player_id", "season", "OPS_next", 
             "ISO_Prev", "KK/BB_Prev", "BABIP_Prev", "chase_percent_Prev",
             "whiff_percent_Prev", "hard_hit_percent_Prev", 
             "avg_launch_speed_Prev", "avg_hit_speed_Prev", "year"]

X_train = features_training.drop(columns=drop_cols)
y_train = features_training["OPS_next"]

X_val = features_validation.drop(columns=drop_cols)
y_val = features_validation["OPS_next"]

features_training.to_csv("features_training.csv", index=False)
features_validation.to_csv("features_validation.csv", index=False)
features_prediction.to_csv("features_prediction.csv", index=False)

