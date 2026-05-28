import pandas as pd
import numpy as np

prediction = pd.read_csv("features_prediction.csv")
validation = pd.read_csv("features_validation.csv")
training = pd.read_csv("features_training.csv")

drop_cols = ["player_id", "season", "OPS_next", 
             "ISO_Prev", "KK/BB_Prev", "BABIP_Prev", "chase_percent_Prev",
             "whiff_percent_Prev", "hard_hit_percent_Prev", 
             "avg_launch_speed_Prev", "avg_hit_speed_Prev", "year", "BA", "OPS", "OBP", "SLG"]

X_train = training.drop(columns=drop_cols)
y_train = training["OPS_next"]

X_val = validation.drop(columns=drop_cols)
y_val = validation["OPS_next"]

X_train = X_train.replace([np.inf, -np.inf], np.nan)
X_val = X_val.replace([np.inf, -np.inf], np.nan)

from xgboost import XGBRegressor


model = XGBRegressor(
    n_estimators = 750,
    learning_rate = 0.005, 
    max_depth = 6, 
    subsample = 0.8, 
    colsample_bytree = 0.4
    )
model.fit(X_train, y_train)
# model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)  
predictions = model.predict(X_val)

from sklearn.metrics import mean_absolute_error
from sklearn.metrics import r2_score

mae = mean_absolute_error(y_val, predictions)
r2 = r2_score(y_val, predictions)




X_pred = prediction.drop(columns=drop_cols, errors="ignore")
X_pred = X_pred.replace([np.inf, -np.inf], np.nan)
predictions_2025 = model.predict(X_pred)

rankings = prediction[["player_id", "season", "OPS"]].copy()
rankings["predicted_OPS"] = predictions_2025
rankings = rankings.sort_values("predicted_OPS", ascending=False)
print(mae)
print(r2)
# print(rankings.head(25))

from pybaseball import playerid_reverse_lookup
names = playerid_reverse_lookup(rankings["player_id"].tolist(), key_type="mlbam")
rankings = rankings.merge(names[["key_mlbam", "name_first", "name_last"]], left_on="player_id", right_on="key_mlbam", how="left")
print(rankings[["name_first", "name_last", "predicted_OPS"]].head(60))


## Export rankings to csv files for visualization/exporting to somewhere else
rankings.to_csv("Predicted_rankings.csv", index = False)
validation_results = validation[["player_id", "season", "OPS"]].copy()
validation_results["predicted_OPS"] = predictions
validation_results.to_csv("validation_results.csv", index=False)