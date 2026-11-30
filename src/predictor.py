"""Core fantasy football projection and head-to-head comparison logic."""

import pandas as pd
from src.data_loader import get_player_stats


def calculate_player_projection(df: pd.DataFrame, player_name: str) -> dict:
    """Calculate baseline fantasy point projection using a player's season average."""
    player_df = get_player_stats(df, player_name)
    if player_df.empty:
        raise ValueError(f"Player '{player_name}' was not found in the dataset.")

    # Use the most recent week's row for current team/position in case of mid-season trades
    latest_row = player_df.sort_values("week").iloc[-1]
    avg_points = round(float(player_df["fantasy_points"].mean()), 2)

    return {
        "player_name": latest_row["player_name"],
        "position": latest_row["position"],
        "team": latest_row["team"],
        "games_played": int(len(player_df)),
        "projected_points": avg_points,
        "high": round(float(player_df["fantasy_points"].max()), 2),
        "low": round(float(player_df["fantasy_points"].min()), 2),
    }


def compare_players(df: pd.DataFrame, player_one: str, player_two: str) -> dict:
    """Compare two players and recommend starting the one with higher projected points."""
    p1 = calculate_player_projection(df, player_one)
    p2 = calculate_player_projection(df, player_two)

    diff = round(abs(p1["projected_points"] - p2["projected_points"]), 2)

    if p1["projected_points"] > p2["projected_points"]:
        recommended = p1["player_name"]
    elif p2["projected_points"] > p1["projected_points"]:
        recommended = p2["player_name"]
    else:
        recommended = "Tie"

    return {
        "player_one": p1,
        "player_two": p2,
        "recommended": recommended,
        "point_difference": diff,
    }
