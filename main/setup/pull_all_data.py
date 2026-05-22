"""
MLB Prospect Breakout Prediction - Data Pull Script
====================================================
Pulls data from multiple sources for building an ML model to predict
which minor league / young MLB players are due for a breakout.

Data Sources:
  1. Lahman Database    - Historical MLB stats, player bios, awards (GitHub)
  2. FanGraphs          - Advanced MLB batting/pitching stats via pybaseball
  3. Baseball Savant    - Statcast pitch-level data via pybaseball
  4. Baseball Reference - MLB stats via pybaseball
  5. Amateur Draft      - Draft picks, rounds, signing bonuses via pybaseball

Requirements:
  pip install pybaseball pandas requests

Usage:
  python pull_all_data.py

  Or run individual steps:
    python pull_all_data.py lahman
    python pull_all_data.py statcast
    python pull_all_data.py fangraphs bref
"""

import os
import sys
import time
import warnings
from io import BytesIO
from zipfile import ZipFile

import pandas as pd
import requests

warnings.filterwarnings("ignore")


# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LAHMAN_DIR = os.path.join(BASE_DIR, "lahman")
FG_DIR = os.path.join(BASE_DIR, "fangraphs")
STATCAST_DIR = os.path.join(BASE_DIR, "statcast")
BREF_DIR = os.path.join(BASE_DIR, "baseball_ref")
DRAFT_DIR = os.path.join(BASE_DIR, "draft")

START_YEAR = 2015
END_YEAR = 2025

STATCAST_SEASONS = [
    ("2021-03-01", "2021-11-15"),
    ("2022-03-01", "2022-11-15"),
    ("2023-03-01", "2023-11-15"),
    ("2024-03-01", "2024-11-15"),
    ("2025-03-01", "2025-11-15"),
]

for d in [LAHMAN_DIR, FG_DIR, STATCAST_DIR, BREF_DIR, DRAFT_DIR]:
    os.makedirs(d, exist_ok=True)


def section(title):
    print("")
    print("=" * 60)
    print("  " + title)
    print("=" * 60)
    print("")


# --- Step 1: Lahman Database -------------------------------------------------

def pull_lahman():
    section("1/5  Lahman Database (GitHub)")
    url = "https://github.com/seanlahman/baseballdatabank/archive/master.zip"
    print("Downloading from " + url + " ...")
    r = requests.get(url, timeout=120)
    if r.status_code != 200:
        url = "https://github.com/chadwickbureau/baseballdatabank/archive/master.zip"
        print("Primary failed, trying fallback: " + url)
        r = requests.get(url, timeout=120)
    r.raise_for_status()
    z = ZipFile(BytesIO(r.content))
    csv_files = [f for f in z.namelist() if f.endswith(".csv")]
    print("Extracting " + str(len(csv_files)) + " CSV files...")
    print("")
    for fpath in sorted(csv_files):
        fname = os.path.basename(fpath)
        if not fname:
            continue
        with z.open(fpath) as zf:
            data = zf.read()
            outpath = os.path.join(LAHMAN_DIR, fname)
            with open(outpath, "wb") as out:
                out.write(data)
            rows = data.decode("utf-8", errors="replace").count("\n")
            print("  > " + fname.ljust(30) + " (" + str(rows) + " rows)")
    print("")
    print("Lahman complete!")


# --- Step 2: FanGraphs MLB Stats ---------------------------------------------

def pull_fangraphs_mlb():
    section("2/5  FanGraphs MLB Stats (pybaseball)")
    from pybaseball import batting_stats, pitching_stats

    print("[1/2] Batting stats " + str(START_YEAR) + "-" + str(END_YEAR) + " (qual=0 for all players)...")
    try:
        bat = batting_stats(START_YEAR, END_YEAR, qual=0)
        outpath = os.path.join(FG_DIR, "fg_batting_" + str(START_YEAR) + "_" + str(END_YEAR) + ".csv")
        bat.to_csv(outpath, index=False)
        print("  -> " + str(len(bat)) + " player-seasons, " + str(len(bat.columns)) + " columns")
    except Exception as e:
        print("  -> Error: " + str(e))

    time.sleep(3)

    print("[2/2] Pitching stats " + str(START_YEAR) + "-" + str(END_YEAR) + " (qual=0 for all players)...")
    try:
        pit = pitching_stats(START_YEAR, END_YEAR, qual=0)
        outpath = os.path.join(FG_DIR, "fg_pitching_" + str(START_YEAR) + "_" + str(END_YEAR) + ".csv")
        pit.to_csv(outpath, index=False)
        print("  -> " + str(len(pit)) + " player-seasons, " + str(len(pit.columns)) + " columns")
    except Exception as e:
        print("  -> Error: " + str(e))

    print("")
    print("FanGraphs MLB stats complete!")


# --- Step 3: Statcast Pitch-Level Data ----------------------------------------

def pull_statcast():
    section("3/5  Statcast Data (Baseball Savant via pybaseball)")
    from pybaseball import statcast

    for start_dt, end_dt in STATCAST_SEASONS:
        year = start_dt[:4]
        outpath = os.path.join(STATCAST_DIR, "statcast_" + year + ".csv")
        if os.path.exists(outpath):
            print("[" + year + "] Already exists, skipping. Delete file to re-pull.")
            continue
        print("[" + year + "] Pulling " + start_dt + " to " + end_dt + "...")
        try:
            df = statcast(start_dt=start_dt, end_dt=end_dt, verbose=False)
            df.to_csv(outpath, index=False)
            print("  -> " + str(len(df)) + " pitches saved")
        except Exception as e:
            print("  -> Error for " + year + ": " + str(e))
        time.sleep(5)

    print("")
    print("Statcast complete!")


# --- Step 4: Baseball Reference Stats -----------------------------------------

def pull_bref_stats():
    section("4/5  Baseball Reference Stats (pybaseball)")
    from pybaseball import batting_stats_bref, pitching_stats_bref

    all_batting = []
    all_pitching = []

    for year in range(START_YEAR, END_YEAR + 1):
        print("[" + str(year) + "] Pulling BR batting/pitching...")
        try:
            bat = batting_stats_bref(year)
            bat["Season"] = year
            all_batting.append(bat)
            print("  -> Batting: " + str(len(bat)) + " players")
        except Exception as e:
            print("  -> Batting error: " + str(e))
        time.sleep(2)
        try:
            pit = pitching_stats_bref(year)
            pit["Season"] = year
            all_pitching.append(pit)
            print("  -> Pitching: " + str(len(pit)) + " players")
        except Exception as e:
            print("  -> Pitching error: " + str(e))
        time.sleep(2)

    if all_batting:
        df = pd.concat(all_batting, ignore_index=True)
        outpath = os.path.join(BREF_DIR, "br_batting_" + str(START_YEAR) + "_" + str(END_YEAR) + ".csv")
        df.to_csv(outpath, index=False)
        print("  -> Total batting rows: " + str(len(df)))

    if all_pitching:
        df = pd.concat(all_pitching, ignore_index=True)
        outpath = os.path.join(BREF_DIR, "br_pitching_" + str(START_YEAR) + "_" + str(END_YEAR) + ".csv")
        df.to_csv(outpath, index=False)
        print("  -> Total pitching rows: " + str(len(df)))

    print("")
    print("Baseball Reference stats complete!")


# --- Step 5: Amateur Draft Data (Free) ----------------------------------------

def pull_draft_data():
    section("5/5  Amateur Draft Data (free via pybaseball)")
    from pybaseball import amateur_draft

    all_drafts = []
    for year in range(START_YEAR, END_YEAR + 1):
        print("[" + str(year) + "] Pulling amateur draft data...")
        try:
            draft = amateur_draft(year)
            draft["Year"] = year
            all_drafts.append(draft)
            print("  -> " + str(len(draft)) + " picks")
        except Exception as e:
            print("  -> Error: " + str(e))
        time.sleep(2)

    if all_drafts:
        df = pd.concat(all_drafts, ignore_index=True)
        outpath = os.path.join(DRAFT_DIR, "amateur_draft_" + str(START_YEAR) + "_" + str(END_YEAR) + ".csv")
        df.to_csv(outpath, index=False)
        print("  -> Total draft picks: " + str(len(df)))

    print("")
    print("Draft data complete!")


# --- Main ---------------------------------------------------------------------

def main():
    print("=" * 60)
    print("  MLB Prospect Breakout - Full Data Pull")
    print("  Sources: Lahman, FanGraphs, Statcast, BR, Draft")
    print("=" * 60)

    steps = [
        ("lahman", pull_lahman),
        ("fangraphs", pull_fangraphs_mlb),
        ("statcast", pull_statcast),
        ("bref", pull_bref_stats),
        ("draft", pull_draft_data),
    ]

    if len(sys.argv) > 1:
        requested = sys.argv[1:]
        steps = [(name, fn) for name, fn in steps if name in requested]
        if not steps:
            valid = "lahman, fangraphs, statcast, bref, draft"
            print("Unknown step(s): " + str(sys.argv[1:]) + ". Options: " + valid)
            sys.exit(1)

    for name, fn in steps:
        try:
            fn()
        except Exception as e:
            print("")
            print("Error in " + name + ": " + str(e))
            print("  Continuing to next step...")
            print("")

    section("DATA PULL SUMMARY")
    for dirpath, label in [
        (LAHMAN_DIR, "Lahman"),
        (FG_DIR, "FanGraphs"),
        (STATCAST_DIR, "Statcast"),
        (BREF_DIR, "Baseball Ref"),
        (DRAFT_DIR, "Draft"),
    ]:
        if os.path.exists(dirpath):
            csvs = [f for f in os.listdir(dirpath) if f.endswith(".csv")]
        else:
            csvs = []
        total_mb = sum(os.path.getsize(os.path.join(dirpath, f)) for f in csvs) / (1024 * 1024)
        print("  " + label.ljust(15) + str(len(csvs)).rjust(3) + " files  " + str(round(total_mb, 1)).rjust(8) + " MB")

    print("")
    print("All data saved to: " + BASE_DIR)
    print("Run: python pull_all_data.py <step> to re-pull individual sources.")
    print("Next: run your feature engineering pipeline!")
    print("")


if __name__ == "__main__":
    main()