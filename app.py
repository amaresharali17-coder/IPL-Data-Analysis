import os
from flask import Flask, render_template_string
import pandas as pd

app = Flask(__name__)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
MATCHES_CSV = os.path.join(DATA_DIR, "matches.csv")
DELIVERIES_CSV = os.path.join(DATA_DIR, "deliveries.csv")

TEMPLATE = """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>IPL Analysis</title>
    <style>
      body { font-family: Arial, sans-serif; margin: 2rem; background: #f7f7f7; }
      h1, h2 { color: #2a3f54; }
      .section { margin-bottom: 2rem; padding: 1rem; background: #fff; border-radius: 10px; box-shadow: 0 0 12px rgba(0,0,0,0.05); }
      table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
      th, td { padding: 0.6rem 0.8rem; border: 1px solid #ddd; }
      th { background: #2a3f54; color: white; text-align: left; }
      tr:nth-child(even) { background: #fafafa; }
    </style>
  </head>
  <body>
    <h1>IPL Data Analysis</h1>
    <div class="section">
      <h2>Top Batsmen</h2>
      {{ top_batsmen|safe }}
    </div>
    <div class="section">
      <h2>Top Bowlers</h2>
      {{ top_bowlers|safe }}
    </div>
    <div class="section">
      <h2>Team Performance</h2>
      {{ team_performance|safe }}
    </div>
    <div class="section">
      <h2>Toss Patterns</h2>
      {{ toss_pattern|safe }}
    </div>
    <div class="section">
      <h2>Venue Wins</h2>
      {{ venue_wins|safe }}
    </div>
    <div class="section">
      <h2>Result Types</h2>
      {{ result_types|safe }}
    </div>
  </body>
</html>
"""


def load_data():
    matches = pd.read_csv(MATCHES_CSV)
    deliveries = pd.read_csv(DELIVERIES_CSV)
    return matches, deliveries


def top_players(deliveries, top_n=10):
    batsman_runs = deliveries.groupby("batsman")["batsman_runs"].sum().nlargest(top_n).reset_index()
    dismissals = deliveries[deliveries["dismissal_kind"].notna()]
    bowler_wickets = dismissals.groupby("bowler").size().nlargest(top_n).reset_index(name="wickets")
    return batsman_runs, bowler_wickets


def team_performance(matches):
    total_matches = pd.concat([matches["team1"], matches["team2"]]).value_counts().rename_axis("team").reset_index(name="matches")
    total_wins = matches["winner"].value_counts().rename_axis("team").reset_index(name="wins")
    summary = pd.merge(total_matches, total_wins, on="team", how="left").fillna(0)
    summary["win_percentage"] = summary["wins"] / summary["matches"] * 100
    return summary.sort_values("win_percentage", ascending=False).head(15)


def winning_patterns(matches):
    toss_pattern = matches.groupby(["toss_decision", "toss_winner"]).size().rename("count").reset_index()
    venue_wins = matches.groupby(["venue", "winner"]).size().rename("wins").reset_index()
    result_types = matches.assign(result_type=matches.apply(lambda row: "batting first" if row["win_by_runs"] > 0 else "chasing", axis=1))["result_type"].value_counts().reset_index(name="count")
    return toss_pattern, venue_wins, result_types


@app.route('/')
def index():
    matches, deliveries = load_data()
    batsman_runs, bowler_wickets = top_players(deliveries)
    performance = team_performance(matches)
    toss_pattern, venue_wins, result_types = winning_patterns(matches)

    return render_template_string(
        TEMPLATE,
        top_batsmen=batsman_runs.to_html(index=False, classes="table"),
        top_bowlers=bowler_wickets.to_html(index=False, classes="table"),
        team_performance=performance.to_html(index=False, classes="table"),
        toss_pattern=toss_pattern.to_html(index=False, classes="table"),
        venue_wins=venue_wins.to_html(index=False, classes="table"),
        result_types=result_types.to_html(index=False, classes="table"),
    )


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
