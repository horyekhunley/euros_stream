from analytics import breakdown_by, compute_kpis, filter_shots, leaderboard, load_shots


def test_load_shots_parses_coordinates_and_kpis():
    df = load_shots()
    assert len(df) > 1000
    assert {"x", "y", "distance_to_goal", "is_goal"}.issubset(df.columns)

    kpis = compute_kpis(df)
    assert kpis["shots"] == len(df)
    assert kpis["goals"] > 0
    assert kpis["total_xg"] > 0


def test_filter_and_leaderboards():
    df = load_shots()
    england = filter_shots(df, team="England")
    assert len(england) > 0
    assert set(england["team"].unique()) == {"England"}

    teams = leaderboard(df, "team")
    assert "xg_diff" in teams.columns
    assert len(teams) >= 10

    outcomes = breakdown_by(england, "shot_outcome")
    assert outcomes["shots"].sum() == len(england)


def test_empty_outcomes_and_finishing_order():
    df = load_shots()
    assert filter_shots(df, outcomes=[]).empty
    board = leaderboard(df, "team")
    assert board["xg_diff"].is_monotonic_decreasing
