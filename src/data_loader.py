"""Data loading and player lookup utilities for NFL fantasy stats."""

import io
from pathlib import Path
import pandas as pd
import requests

NFLVERSE_URLS = [
    "https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_2026.csv",
    "https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_2025.csv",
    "https://github.com/nflverse/nflverse-data/releases/download/player_stats/stats_player_week_2024.csv",
]

REQUIRED_COLUMNS = {
    "player_name",
    "position",
    "team",
    "week",
    "opponent",
    "passing_yards",
    "rushing_yards",
    "receiving_yards",
    "touchdowns",
    "fantasy_points",
}


def _normalize_nflverse(df: pd.DataFrame) -> pd.DataFrame:
    """Convert nflverse weekly player stats into this project's standard schema."""
    name_col = "player_display_name" if "player_display_name" in df.columns else "player_name"
    team_col = "team" if "team" in df.columns else "recent_team"
    opp_col = "opponent_team" if "opponent_team" in df.columns else "opponent"
    pts_col = "fantasy_points_ppr" if "fantasy_points_ppr" in df.columns else "fantasy_points"

    # Combine passing, rushing, and receiving TDs into a single touchdowns column
    td_cols = [c for c in ("passing_tds", "rushing_tds", "receiving_tds") if c in df.columns]
    total_tds = df[td_cols].fillna(0).sum(axis=1) if td_cols else 0

    normalized = pd.DataFrame(
        {
            "player_name": df[name_col].fillna("").astype(str).str.strip(),
            "position": df["position"].fillna("UNK").astype(str).str.strip(),
            "team": df[team_col].fillna("UNK").astype(str).str.strip(),
            "week": pd.to_numeric(df["week"], errors="coerce").fillna(0).astype(int),
            "opponent": df[opp_col].fillna("UNK").astype(str).str.strip(),
            "passing_yards": pd.to_numeric(df.get("passing_yards", 0), errors="coerce").fillna(0),
            "rushing_yards": pd.to_numeric(df.get("rushing_yards", 0), errors="coerce").fillna(0),
            "receiving_yards": pd.to_numeric(df.get("receiving_yards", 0), errors="coerce").fillna(0),
            "touchdowns": total_tds,
            "fantasy_points": pd.to_numeric(df[pts_col], errors="coerce").fillna(0.0),
        }
    )

    # Filter out rows without a valid player name
    return normalized[normalized["player_name"] != ""].reset_index(drop=True)


def load_stats(filepath: str = "data/nfl_stats.csv", use_online: bool = True) -> pd.DataFrame:
    """Load weekly NFL stats from nflverse online, falling back to local CSV on failure."""
    if use_online:
        for url in NFLVERSE_URLS:
            try:
                # Use requests instead of urllib to avoid macOS SSL certificate errors
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                raw_df = pd.read_csv(io.StringIO(response.text), low_memory=False)
                if not raw_df.empty:
                    return _normalize_nflverse(raw_df)
            except Exception:
                # Try the next season URL before falling back to local data
                continue

    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Stats file not found at: {path}")

    df = pd.read_csv(path)
    if df.empty:
        raise ValueError("Stats dataset is empty.")

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    return df


def get_player_stats(df: pd.DataFrame, player_name: str) -> pd.DataFrame:
    """Return all weekly rows for a player using case-insensitive matching."""
    cleaned = player_name.strip().lower()
    if not cleaned:
        return pd.DataFrame(columns=df.columns)

    # Normalize both sides so minor capitalization or spacing differences still match
    mask = df["player_name"].str.strip().str.lower() == cleaned
    return df[mask].copy()


def list_available_players(df: pd.DataFrame) -> list[str]:
    """Return a sorted list of unique player names in the dataset."""
    return sorted(df["player_name"].unique().tolist())
