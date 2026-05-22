from pybaseball import chadwick_register
import pandas as pd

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

print(features.shape)
print(features.head())
