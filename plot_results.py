# Created using the help of ChatGPT.
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# read results
base = Path(__file__).resolve().parent
file = base / "results" / "simulation_results.xlsx"

# variables for the columns in the sheet
gts = pd.read_excel(file, sheet_name="Game Tree Search")
mdp = pd.read_excel(file, sheet_name="MDP")
rates = pd.read_excel(file, sheet_name="MDP Win Rates", usecols="A:D")
rates = rates.dropna(subset=["goal_tile"]).sort_values("goal_tile")
rates["goal_tile"] = rates["goal_tile"].astype(int)

# output directory for plots
output = base / "plots"
output.mkdir(exist_ok=True)


def save_plot(name):
    plt.tight_layout()
    plt.savefig(output / name, dpi=300)


# Plots for Game Tree Search Algorithm

# highest tile Bar Chart
tiles = gts["highest_tile"].value_counts().sort_index()

plt.figure()
bars = plt.bar(tiles.index.astype(str), tiles.values)
plt.bar_label(bars)
plt.ylim(0, tiles.max() * 1.15)
plt.title("Game Tree Search - Highest Tile")
plt.xlabel("Highest tile")
plt.ylabel("Number of games")
save_plot("gts_highest_tile.png")


# final score distribution bar chart
plt.figure()
plt.hist(gts["final_score"], bins=20, edgecolor="white")
plt.axvline(gts["final_score"].mean(), color="black",
            linestyle="--", label="Mean")
plt.title("Game Tree Search - Final Score Distribution")
plt.xlabel("Final score")
plt.ylabel("Number of games")
plt.legend()
save_plot("gts_scores.png")


# final score vs. moves scatter plot
plt.figure()

for result in ["won", "lost"]:
    games = gts[gts["result"] == result]
    plt.scatter(games["moves"], games["final_score"], label=result.title(), alpha=0.7, color="magenta" if result == "won" else "navy")

plt.title("Game Tree Search - Final Score vs. Moves")
plt.xlabel("Moves")
plt.ylabel("Final score")
plt.legend()
save_plot("gts_score_vs_moves.png")


# markov Decision Process Plots

goals = rates["goal_tile"].astype(str)
colors = ["teal", "purple"]


# win rate
plt.figure()
bars = plt.bar(goals, rates["win_rate"] * 100, color=colors)
plt.bar_label(bars, fmt="%.0f%%")
plt.ylim(0, 108)
plt.title("MDP - Win Rate")
plt.xlabel("Goal tile")
plt.ylabel("Win rate (%)")
save_plot("mdp_win_rate.png")


# average moves bar chart
avg_moves = mdp.groupby("goal_tile")["moves"].mean()

plt.figure()
bars = plt.bar(avg_moves.index.astype(str), avg_moves.values, color=colors)
plt.bar_label(bars, fmt="%.2f")
plt.ylim(0, avg_moves.max() * 1.15)
plt.title("MDP - Average Moves")
plt.xlabel("Goal tile")
plt.ylabel("Average moves")
save_plot("mdp_avg_moves.png")


# final score distribution bar chart
bins = np.arange(mdp["final_score"].min() - 2, mdp["final_score"].max() + 3, 4)

fig, axes = plt.subplots(1, 2, figsize=(10, 4),
                         sharex=True, sharey=True)

for ax, goal, color in zip(axes, [16, 32], colors):
    scores = mdp[mdp["goal_tile"] == goal]["final_score"]
    ax.hist(scores, bins=bins, color=color, edgecolor="white")
    ax.axvline(scores.mean(), color="black",
               linestyle="--", label="Mean")
    ax.set_title(f"Goal Tile: {goal}")
    ax.set_xlabel("Final score")
    ax.legend()

axes[0].set_ylabel("Number of games")
fig.suptitle("MDP - Final Score Distribution")
save_plot("mdp_scores.png")

plt.show()