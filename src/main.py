"""Command-line interface for the Fantasy Football Start/Sit Predictor."""

import sys
from src.data_loader import load_stats, list_available_players
from src.predictor import compare_players


def _format_player_line(player: dict) -> str:
    """Format a single player's projection summary, including defense matchup if provided."""
    matchup_info = ""
    if player["opponent"]:
        matchup_info = f" | vs {player['opponent']} (x{player['defense_multiplier']:.2f})"
    return (
        f"  {player['player_name']:<20} | Proj: {player['projected_points']:>5.2f} pts "
        f"(Base: {player['base_average']:.2f}, GP: {player['games_played']}){matchup_info}"
    )


def _print_comparison(result: dict) -> None:
    """Format and display a side-by-side player comparison."""
    p1 = result["player_one"]
    p2 = result["player_two"]

    print("\n" + "=" * 72)
    print(f"  {p1['player_name']} ({p1['position']}, {p1['team']}) vs. {p2['player_name']} ({p2['position']}, {p2['team']})")
    print("=" * 72)
    print(_format_player_line(p1))
    print(_format_player_line(p2))
    print("-" * 72)

    if result["recommended"] == "Tie":
        print("  Recommendation: Dead heat! Go with your gut.")
    else:
        print(f"  Recommendation: START {result['recommended']} (+{result['point_difference']:.2f} projected pts)")
    print("=" * 72 + "\n")


def _search_players(df, query: str) -> list[str]:
    """Find players whose names contain the search query."""
    cleaned = query.strip().lower()
    if not cleaned:
        return []
    return [name for name in list_available_players(df) if cleaned in name.lower()]


def main() -> None:
    """Run the interactive Start/Sit CLI loop."""
    print("Loading NFL player stats...")
    try:
        df = load_stats()
    except (FileNotFoundError, ValueError) as err:
        print(f"Error loading stats: {err}")
        sys.exit(1)

    print(f"Loaded {len(df):,} weekly stat lines across {df['player_name'].nunique():,} players.")
    print("Commands: enter two player names to compare, 'search <name>' to look up players, or 'quit' to exit.\n")

    while True:
        try:
            first_input = input("Player 1 (or 'search <name>' / 'quit'): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not first_input:
            print("Please enter a player name.\n")
            continue

        lower_input = first_input.lower()
        if lower_input in {"quit", "exit", "q"}:
            print("Goodbye!")
            break

        if lower_input.startswith("search "):
            matches = _search_players(df, first_input[7:])
            if matches:
                print(f"Matches ({len(matches)}): {', '.join(matches[:15])}\n")
            else:
                print("No matching players found.\n")
            continue

        try:
            opp_one = input("Player 1 opponent team abbr (optional, e.g. BAL, or press Enter to skip): ").strip()
            second_input = input("Player 2: ").strip()
            opp_two = input("Player 2 opponent team abbr (optional, e.g. CLE, or press Enter to skip): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not second_input:
            print("Please enter a second player name.\n")
            continue

        if first_input.lower() == second_input.lower():
            print("Please enter two different players to compare.\n")
            continue

        try:
            result = compare_players(df, first_input, second_input, opp_one or None, opp_two or None)
            _print_comparison(result)
        except ValueError as err:
            print(f"\n{err} Tip: use 'search <last name>' to check exact spelling.\n")


if __name__ == "__main__":
    main()
