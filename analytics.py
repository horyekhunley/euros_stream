"""Expected Goals (xG) and shot-quality analytics for Euro 2024 StatsBomb data."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
DEFAULT_CSV = ROOT / "euros_2024_shot_map.csv"


def _parse_location(value: object) -> tuple[float, float]:
    if isinstance(value, (list, tuple)) and len(value) >= 2:
        return float(value[0]), float(value[1])
    coords = json.loads(str(value))
    return float(coords[0]), float(coords[1])


def load_shots(csv_path: Path = DEFAULT_CSV) -> pd.DataFrame:
    """Load Euro 2024 shots with parsed coordinates, distance to goal, and goal flag."""
    df = pd.read_csv(csv_path)
    df = df[df["type"] == "Shot"].copy().reset_index(drop=True)

    coords = df["location"].apply(_parse_location)
    df["x"] = coords.apply(lambda c: c[0])
    df["y"] = coords.apply(lambda c: c[1])
    df["distance_to_goal"] = df.apply(
        lambda row: round(math.hypot(120.0 - row["x"], 40.0 - row["y"]), 2),
        axis=1,
    )
    df["shot_statsbomb_xg"] = pd.to_numeric(df["shot_statsbomb_xg"], errors="coerce").fillna(0.0)
    df["is_goal"] = df["shot_outcome"] == "Goal"
    for col in ("shot_body_part", "shot_technique", "play_pattern", "shot_outcome"):
        df[col] = df[col].fillna("Unknown").astype(str)
    return df


def filter_shots(
    df: pd.DataFrame,
    *,
    team: str | None = None,
    player: str | None = None,
    outcomes: list[str] | None = None,
    min_xg: float = 0.0,
) -> pd.DataFrame:
    """Filter shots by team, player, outcome, and minimum xG."""
    filtered = df
    if team:
        filtered = filtered[filtered["team"] == team]
    if player:
        filtered = filtered[filtered["player"] == player]
    if outcomes is not None:
        filtered = filtered[filtered["shot_outcome"].isin(outcomes)]
    if min_xg > 0.0:
        filtered = filtered[filtered["shot_statsbomb_xg"] >= min_xg]
    return filtered.reset_index(drop=True)


def compute_kpis(df: pd.DataFrame) -> dict[str, float]:
    """Compute shot volume, goals, xG, finishing delta, and conversion rate."""
    shots = int(len(df))
    if shots == 0:
        return {
            "shots": 0,
            "goals": 0,
            "total_xg": 0.0,
            "xg_diff": 0.0,
            "xg_per_shot": 0.0,
            "conversion_rate": 0.0,
        }
    goals = int(df["is_goal"].sum())
    total_xg = float(df["shot_statsbomb_xg"].sum())
    return {
        "shots": shots,
        "goals": goals,
        "total_xg": round(total_xg, 2),
        "xg_diff": round(goals - total_xg, 2),
        "xg_per_shot": round(total_xg / shots, 3),
        "conversion_rate": round(100.0 * goals / shots, 1),
    }


def leaderboard(df: pd.DataFrame, group_col: str, *, min_shots: int = 1) -> pd.DataFrame:
    """Aggregate shots, goals, total xG, and finishing overperformance by team or player."""
    if df.empty:
        return pd.DataFrame(columns=[group_col, "shots", "goals", "total_xg", "xg_diff", "xg_per_shot"])

    agg = (
        df.groupby(group_col, as_index=False)
        .agg(
            shots=("is_goal", "count"),
            goals=("is_goal", "sum"),
            total_xg=("shot_statsbomb_xg", "sum"),
        )
    )
    agg = agg[agg["shots"] >= min_shots].copy()
    agg["xg_diff"] = agg["goals"] - agg["total_xg"]
    agg["xg_per_shot"] = agg["total_xg"] / agg["shots"]
    agg = agg.sort_values(by="xg_diff", ascending=False)
    agg[["total_xg", "xg_diff"]] = agg[["total_xg", "xg_diff"]].round(2)
    agg["xg_per_shot"] = agg["xg_per_shot"].round(3)
    return agg.reset_index(drop=True)


def breakdown_by(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Aggregate shot counts, goals, and xG by a categorical dimension."""
    if df.empty:
        return pd.DataFrame(columns=[column, "shots", "goals", "total_xg"])
    agg = (
        df.groupby(column, as_index=False)
        .agg(
            shots=("is_goal", "count"),
            goals=("is_goal", "sum"),
            total_xg=("shot_statsbomb_xg", "sum"),
        )
    )
    agg["total_xg"] = agg["total_xg"].round(2)
    return agg.sort_values(by="shots", ascending=False).reset_index(drop=True)
