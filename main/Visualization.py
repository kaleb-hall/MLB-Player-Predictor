import matplotlib.pyplot as plt
import matplotlib as mpl
import pandas as pd
import numpy as np

predicted_rankings = pd.read_csv("Predicted_rankings.csv")
validation_results = pd.read_csv("validation_results.csv")
validation_results["ops_diff"] = predicted_rankings["predicted_OPS"] - validation_results["OPS"]

predicted_rankings = predicted_rankings[predicted_rankings["player_id"].isin(validation_results["player_id"])]

## Filter Inactive players
active = pd.read_csv("active_2026_batters.csv")
predicted_rankings = predicted_rankings[predicted_rankings["player_id"].isin(active["player_id"])]

## Visualize it
x = predicted_rankings["OPS"]
y = predicted_rankings["predicted_OPS"]
colors = y-x
plt.figure(dpi=300)
# area = [1 for all in validation_results]
plt.scatter(x, y, s = 1, c = colors, cmap = "RdYlGn")
# plt.plot([0.59, 1.05], [0.59, 1.05])
for idx, row in predicted_rankings.iterrows():
    diff = row["predicted_OPS"] - row["OPS"]
    if diff > 0.05 and row["OPS"] > .7 or diff < -0.15:
        plt.annotate(row["name_first"] + " " + row["name_last"], (row["OPS"], 
                        row["predicted_OPS"]), 
                        fontsize=2,
                        rotation=45,
                        va = "center"
                    )

plt.xlabel("2025 OPS")
plt.ylabel("Predicted 2026 OPS")



plt.savefig("images/PredictedOPS.png")

# for player in validation_results:
#     if (predicted_rankings["predicted_OPS"] - validation_results["OPS"]) > 0:
#         colors.append()

