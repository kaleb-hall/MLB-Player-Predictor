"""
Pull Baseball Savant Leaderboards + Amateur Draft Data
=======================================================
Standalone script for pulling advanced Statcast metrics and
MLB amateur draft results.

Outputs to savant_leaderboards/ and draft/ in the same directory.

Requirements:
  pip install pybaseball pandas

Usage:
  python pull_savant_and_draft.py
"""

import os
import time
import warnings

import pandas as pd

warnings.filterwarnings("ignore")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVANT_DIR = os.path.join(BASE_DIR, "savant_leaderboards")
DRAFT_DIR = os.path.join(BASE_DIR, "draft")
os.makedirs(SAVANT_DIR, exist_ok=True)
os.makedirs(DRAFT_DIR, exist_ok=True)

START_YEAR = 2015
END_YEAR = 2025


def pull_savant_leaderboards():
    from pybaseball import (
        statcast_batter_exitvelo_barrels,
        statcast_batter_expected_stats,
        statcast_batter_percentile_ranks,
        statcast_pitcher_exitvelo_barrels,
        statcast_pitcher_expected_stats,
        statcast_pitcher_percentile_ranks,
        statcast_sprint_speed,
    )

    print("")
    print("=" * 60)
    print("  Baseball Savant Leaderboards")
    print("  " + str(START_YEAR) + "-" + str(END_YEAR))
    print("=" * 60)
    print("")

    leaderboards = [
        ("batter_exitvelo_barrels", statcast_batter_exitvelo_barrels,
         "Exit velo, barrel rate, hard hit % (batters)"),
        ("batter_expected_stats", statcast_batter_expected_stats,
         "xBA, xSLG, xwOBA, xISO (batters)"),
        ("batter_percentile_ranks", statcast_batter_percentile_ranks,
         "Percentile rankings across all metrics (batters)"),
        ("pitcher_exitvelo_barrels", statcast_pitcher_exitvelo_barrels,
         "Exit velo, barrel rate against (pitchers)"),
        ("pitcher_expected_stats", statcast_pitcher_expected_stats,
         "xBA, xSLG, xwOBA against (pitchers)"),
        ("pitcher_percentile_ranks", statcast_pitcher_percentile_ranks,
         "Percentile rankings across all metrics (pitchers)"),
        ("sprint_speed", statcast_sprint_speed,
         "Sprint speed for all runners"),
    ]

    for name, func, description in leaderboards:
        print("[" + name + "] " + description)
        all_years = []
        for year in range(START_YEAR, END_YEAR + 1):
            try:
                if "percentile" in name:
                    df = func(year)
                elif "sprint" in name:
                    df = func(year, min_opp=1)
                else:
                    df = func(year, minBBE=1)
                df["season"] = year
                all_years.append(df)
                print("  " + str(year) + ": " + str(len(df)) + " players")
            except Exception as e:
                print("  " + str(year) + ": Error - " + str(e))
            time.sleep(2)

        if all_years:
            combined = pd.concat(all_years, ignore_index=True)
            outpath = os.path.join(SAVANT_DIR, name + "_" + str(START_YEAR) + "_" + str(END_YEAR) + ".csv")
            combined.to_csv(outpath, index=False)
            print("  -> Saved: " + str(len(combined)) + " total rows")
        print("")

    print("Savant leaderboards complete!")


def pull_draft():
    from pybaseball import amateur_draft

    print("")
    print("=" * 60)
    print("  Amateur Draft Data")
    print("  " + str(START_YEAR) + "-" + str(END_YEAR))
    print("=" * 60)
    print("")

    all_drafts = []
    for year in range(START_YEAR, END_YEAR + 1):
        max_rounds = 20 if year >= 2021 else 40
        year_picks = []
        print("[" + str(year) + "] Pulling rounds 1-" + str(max_rounds) + "...")
        for rd in range(1, max_rounds + 1):
            try:
                draft = amateur_draft(year, rd)
                if draft is not None and len(draft) > 0:
                    draft["Year"] = year
                    draft["Round"] = rd
                    year_picks.append(draft)
            except Exception:
                break
            time.sleep(1)
        if year_picks:
            combined = pd.concat(year_picks, ignore_index=True)
            all_drafts.append(combined)
            print("  -> " + str(len(combined)) + " picks across " + str(len(year_picks)) + " rounds")
        else:
            print("  -> No data")
        time.sleep(2)

    if all_drafts:
        df = pd.concat(all_drafts, ignore_index=True)
        outpath = os.path.join(DRAFT_DIR, "amateur_draft_" + str(START_YEAR) + "_" + str(END_YEAR) + ".csv")
        df.to_csv(outpath, index=False)
        print("")
        print("Saved " + str(len(df)) + " total picks to " + outpath)

    print("")
    print("Draft data complete!")


def main():
    pull_savant_leaderboards()
    pull_draft()

    print("")
    print("=" * 60)
    print("  SUMMARY")
    print("=" * 60)
    for dirpath, label in [(SAVANT_DIR, "Savant Leaders"), (DRAFT_DIR, "Draft")]:
        if os.path.exists(dirpath):
            csvs = [f for f in os.listdir(dirpath) if f.endswith(".csv")]
        else:
            csvs = []
        total_mb = sum(os.path.getsize(os.path.join(dirpath, f)) for f in csvs) / (1024 * 1024)
        print("  " + label.ljust(15) + str(len(csvs)).rjust(3) + " files  " + str(round(total_mb, 1)).rjust(8) + " MB")
    print("")


if __name__ == "__main__":
    main()