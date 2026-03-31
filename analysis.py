import os
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
MATCHES_CSV = os.path.join(DATA_DIR, "matches.csv")
DELIVERIES_CSV = os.path.join(DATA_DIR, "deliveries.csv")

plt.style.use("seaborn-v0_8")


def load_data():
    if not os.path.exists(MATCHES_CSV):
        raise FileNotFoundError(f"Missing file: {MATCHES_CSV}")
    matches = pd.read_csv(MATCHES_CSV)

    deliveries = None
    if os.path.exists(DELIVERIES_CSV):
        deliveries = pd.read_csv(DELIVERIES_CSV)
    return matches, deliveries


def top_batsmen(matches, deliveries, top_n=15):
    if deliveries is None:
        print("deliveries.csv not available, skipping top batsmen by strike details.")
        return deliveries

    runs_by_batsman = deliveries.groupby("batsman")["batsman_runs"].sum().sort_values(ascending=False)
    top_batsmen = runs_by_batsman.head(top_n).reset_index()
    print("\nTop batsmen by total runs:")
    print(top_batsmen)

    dismissals = deliveries[deliveries["dismissal_kind"].notna()]
    wickets_by_bowler = dismissals.groupby("bowler").size().sort_values(ascending=False)
    top_bowlers = wickets_by_bowler.head(top_n).reset_index(name="wickets")
    print("\nTop bowlers by wickets:")
    print(top_bowlers)

    return top_batsmen, top_bowlers


def team_performance(matches):
    team_results = matches.groupby(["season", "winner"]).size().rename("wins").reset_index()
    teams = pd.concat([matches["team1"], matches["team2"]]).unique()

    total_matches = (
        pd.concat([matches["team1"], matches["team2"]])
        .value_counts()
        .rename_axis("team")
        .reset_index(name="matches")
    )
    total_wins = (
        matches["winner"].value_counts()
        .rename_axis("team")
        .reset_index(name="wins")
    )
    summary = pd.merge(total_matches, total_wins, on="team", how="left").fillna(0)
    summary["win_percentage"] = summary["wins"] / summary["matches"] * 100
    print("\nTeam performance overview:")
    print(summary.sort_values("win_percentage", ascending=False).head(20))
    return summary


def winning_patterns(matches):
    patterns = {}
    if "toss_decision" in matches.columns and "toss_winner" in matches.columns:
        toss = matches.groupby(["toss_decision", "toss_winner"]).size().rename("count").reset_index()
        print("\nToss decision counts:")
        print(toss)
        patterns["toss"] = toss

    if "venue" in matches.columns and "winner" in matches.columns:
        venue_wins = matches.groupby(["venue", "winner"]).size().rename("wins").reset_index()
        print("\nWinning counts by venue:")
        print(venue_wins.head(20))
        patterns["venue"] = venue_wins

    if "result" in matches.columns and "win_by_runs" in matches.columns and "win_by_wickets" in matches.columns:
        chase_defend = matches.assign(
            result_type=matches.apply(
                lambda row: "batting first" if row["win_by_runs"] > 0 else "chasing",
                axis=1,
            )
        )
        result_counts = chase_defend["result_type"].value_counts().reset_index(name="count")
        print("\nMatch result type counts:")
        print(result_counts)
        patterns["result_type"] = result_counts

    return patterns


def plot_team_performance(summary):
    fig, ax = plt.subplots(figsize=(12, 6))
    summary_sorted = summary.sort_values("win_percentage", ascending=False).head(20)
    sns.barplot(x="win_percentage", y="team", data=summary_sorted, color="#d65f5f", ax=ax)
    ax.set_title("Top IPL Teams by Win Percentage")
    ax.set_xlabel("Win Percentage")
    ax.set_ylabel("Team")
    fig.tight_layout()
    fig.savefig("team_performance.png")
    print("Saved plot: team_performance.png")


def plot_top_players(top_batsmen, top_bowlers):
    if top_batsmen is not None:
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.barplot(x="batsman_runs", y="batsman", data=top_batsmen, color="#5f9ea0", ax=ax)
        ax.set_title("Top IPL Batsmen by Runs")
        ax.set_xlabel("Runs")
        ax.set_ylabel("Batsman")
        fig.tight_layout()
        fig.savefig("top_batsmen.png")
        print("Saved plot: top_batsmen.png")

    if top_bowlers is not None:
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.barplot(x="wickets", y="bowler", data=top_bowlers, color="#6a5acd", ax=ax)
        ax.set_title("Top IPL Bowlers by Wickets")
        ax.set_xlabel("Wickets")
        ax.set_ylabel("Bowler")
        fig.tight_layout()
        fig.savefig("top_bowlers.png")
        print("Saved plot: top_bowlers.png")


def main():
    print("Starting IPL data analysis...")
    matches, deliveries = load_data()
    top_data = top_batsmen(matches, deliveries)
    summary = team_performance(matches)
    winning_patterns(matches)
    if isinstance(top_data, tuple):
        top_batsmen_df, top_bowlers_df = top_data
    else:
        top_batsmen_df = None
        top_bowlers_df = None
    plot_team_performance(summary)
    plot_top_players(top_batsmen_df, top_bowlers_df)
    print("Analysis complete.")


if __name__ == "__main__":
    main()
