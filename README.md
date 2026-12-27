# Euro 2024 Shot Map & Expected Goals (xG) Explorer

An interactive **Streamlit + mplsoccer + Plotly** sports analytics dashboard exploring **StatsBomb Euro 2024** shot data (`euros_2024_shot_map.csv`).

## Key Features

- **Pitch Shot Map (`mplsoccer`):** Half-pitch visualization sizing shots by StatsBomb xG and distinguishing goals from non-goal attempts.
- **Expected Goals (xG) & Finishing Metrics:** Tracks Total Shots, Goals, Total xG, **Goals − xG** (finishing over/underperformance), and Avg xG per Shot.
- **Team & Player Finishing Leaderboards:** Compares expected vs. actual goals across teams and players.
- **Tactical Breakdowns:** Aggregations by shot outcome, body part, and play pattern, with filters for team, player, outcome, and minimum xG.
- **Modular Analytics & Automated Tests:** Clean separation between `analytics.py` and `main.py`, verified with `pytest` and GitHub Actions CI.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run main.py
```

## Run Tests

```bash
pip install pytest
pytest -v
```
