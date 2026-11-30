"""Core fantasy football projection and head-to-head comparison logic."""

import pandas as pd
from src.data_loader import get_player_stats


def get_defense_multiplier(df: pd.DataFrame, position: str, opponent: str | None) -> float:
    """Calculate how tough or soft an opponent's defense is against a given position."""
    if not opponent or not opponent.strip():
        return 1.0

    opp_clean = opponent.strip().upper()
    pos_df = df[df["position"].str.upper() == position.upper()]
    if pos_df.empty:
        return 1.0

    league_avg = float(pos_df["fantasy_points"].mean())
    opp_df = pos_df[pos_df["opponent"].str.upper() == opp_clean]

    # Fall back to neutral (1.0) if the team isn't found or league average is 0 to avoid division errors
    if opp_df.empty or league_avg <= 0:
        return 1.0

    opp_avg = float(opp_df["fantasy_points"].mean())
    return round(opp_avg / league_avg, 3)


def calculate_player_projection(
    df: pd.DataFrame,
    player_name: str,
    opponent: str | None = None,
) -> dict:
    """Calculate fantasy point projection, optionally adjusted for opponent defense."""
    player_df = get_player_stats(df, player_name)
    if player_df.empty:
        raise ValueError(f"Player '{player_name}' was not found in the dataset.")

    # Use the most recent week's row for current team/position in case of mid-season trades
    latest_row = player_df.sort_values("week").iloc[-1]
    base_avg = round(float(player_df["fantasy_points"].mean()), 2)
    multiplier = get_defense_multiplier(df, latest_row["position"], opponent)
    adjusted_points = round(base_avg * multiplier, 2)

    return {
        "player_name": latest_row["player_name"],
        "position": latest_row["position"],
        "team": latest_row["team"],
        "games_played": int(len(player_df)),
        "base_average": base_avg,
        "opponent": opponent.strip().upper() if opponent and opponent.strip() else None,
        "defense_multiplier": multiplier,
        "projected_points": adjusted_points,
        "high": round(float(player_df["fantasy_points"].max()), 2),
        "low": round(float(player_df["fantasy_points"].min()), 2),
    }


def compare_players(
    df: pd.DataFrame,
    player_one: str,
    player_two: str,
    opponent_one: str | None = None,
    opponent_two: str | None = None,
) -> dict:
    """Compare two players and recommend starting the one with higher projected points."""
    p1 = calculate_player_projection(df, player_one, opponent_one)
    p2 = calculate_player_projection(df, player_two, opponent_two)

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
