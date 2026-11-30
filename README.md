# Fantasy Football Start/Sit Predictor

A command-line tool that helps fantasy football managers make weekly start/sit decisions by comparing players using live NFL weekly stats from `nflverse` and adjusting projections based on opponent defensive matchups.

## Video Walkthrough
- **YouTube Link:** [Watch the 3–4 Minute Walkthrough]((https://youtu.be/7d9nkWniSGM?si=p7fU7WHjo0iImx1p))

## Problem Statement
Setting a weekly fantasy football lineup often means bouncing between multiple stats sites and guessing how much an opponent's defense actually matters. This tool pulls weekly player performance data into one fast terminal interface, calculates each player's baseline scoring average, and applies a position-specific defensive matchup multiplier to give a clear start/sit recommendation.

## Features
- **Live NFL Stats with Offline Fallback:** Fetches current weekly player stats directly from `nflverse` (no API key required) using `requests` and `pandas`, with automatic fallback to a local `data/nfl_stats.csv` dataset if offline.
- **Head-to-Head Player Comparison (MVP):** Compares any two players' projected PPR fantasy points, games played, and season high/low range, then recommends who to start.
- **Opponent Defense Matchup Multiplier (Schedule Feature):** Calculates how many fantasy points an upcoming opponent allows to a specific position relative to the league average, scaling each player's projection up or down accordingly.
- **Interactive CLI & Player Search:** Case-insensitive player lookup, built-in `search <name>` command, and clean input validation.
- **Automated Unit Tests:** Offline `unittest` suite verifying player lookups, projections, defense multipliers, and edge cases.

## Project Structure
```text
cs193-final-project/
├── data/
│   └── nfl_stats.csv       # Local offline fallback dataset
├── src/
│   ├── data_loader.py      # Live nflverse fetcher, schema normalization, CSV fallback
│   ├── predictor.py        # Season averages, defense multiplier, head-to-head logic
│   └── main.py             # Interactive CLI entry point
├── tests/
│   └── test_predictor.py   # Unit tests
├── requirements.txt        # Python dependencies (pandas, requests)
└── README.md

Roadmap (What's Next)
Recency Weighting: Weight a player's last 3–4 games more heavily than early-season games to capture hot/cold streaks.

Injury & Weather Integration: Pull weekly injury designations (Questionable/Doubtful/Out) and stadium weather conditions.

Multi-Player & Full Roster Mode: Recommend an entire optimal starting lineup instead of just 1-on-1 comparisons.

Web Interface: Wrap the prediction engine in a lightweight web UI (e.g., Flask or Streamlit) with player stat charts.
