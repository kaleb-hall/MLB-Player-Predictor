from pybaseball import statcast
import pandas as pd

## Grab current rosters
recent = statcast(start_dt="2026-04-01", end_dt="2026-05-25")
active_batters = recent["batter"].unique().tolist()
pd.DataFrame({"player_id": active_batters}).to_csv("active_2026_batters.csv", index=False)

