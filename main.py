"""Euro 2024 Shot Map & Expected Goals (xG) Explorer."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st
from mplsoccer import VerticalPitch

from analytics import breakdown_by, compute_kpis, filter_shots, leaderboard, load_shots


st.set_page_config(page_title="Euro 2024 xG & Shot Explorer", page_icon="⚽", layout="wide")


@st.cache_data(show_spinner="Loading Euro 2024 shot data…")
def get_shots() -> pd.DataFrame:
    return load_shots()


def plot_shots(df: pd.DataFrame):
    pitch = VerticalPitch(pitch_type="statsbomb", half=True, pitch_color="#f8fafc", line_color="#475569")
    fig, ax = pitch.draw(figsize=(8, 7))
    if not df.empty:
        non_goals = df[~df["is_goal"]]
        goals = df[df["is_goal"]]
        if not non_goals.empty:
            pitch.scatter(
                x=non_goals["x"],
                y=non_goals["y"],
                ax=ax,
                color="#ef4444",
                s=900 * non_goals["shot_statsbomb_xg"] + 25,
                edgecolors="#1e293b",
                alpha=0.45,
                zorder=1,
                label="Non-goal shot",
            )
        if not goals.empty:
            pitch.scatter(
                x=goals["x"],
                y=goals["y"],
                ax=ax,
                color="#16a34a",
                s=900 * goals["shot_statsbomb_xg"] + 40,
                edgecolors="#052e16",
                alpha=0.95,
                zorder=2,
                label="Goal",
            )
        ax.legend(loc="lower left", frameon=True)
    return fig


st.title("Euro 2024 Shot Map & Expected Goals (xG) Explorer")
st.caption("Explore StatsBomb Euro 2024 shots, finishing overperformance (Goals − xG), and shot quality.")

df = get_shots()

with st.sidebar:
    st.header("Filters")
    teams = sorted(df["team"].unique().tolist())
    team = st.selectbox("Team", teams, index=None, placeholder="All teams")

    player_pool = df[df["team"] == team] if team else df
    players = sorted(player_pool["player"].dropna().unique().tolist())
    player = st.selectbox("Player", players, index=None, placeholder="All players")

    all_outcomes = sorted(df["shot_outcome"].unique().tolist())
    outcomes = st.multiselect("Shot outcome", all_outcomes, default=all_outcomes)
    min_xg = st.slider("Minimum xG", min_value=0.0, max_value=0.8, value=0.0, step=0.05)

filtered_df = filter_shots(df, team=team, player=player, outcomes=outcomes, min_xg=min_xg)
if filtered_df.empty:
    st.info("No shots match the selected filters. Select an outcome or widen the filters.")
    st.stop()
kpis = compute_kpis(filtered_df)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Shots", f"{kpis['shots']:,}")
c2.metric("Goals", f"{kpis['goals']:,}")
c3.metric("Total xG", f"{kpis['total_xg']:.2f}")
c4.metric("Goals − xG", f"{kpis['xg_diff']:+.2f}")
c5.metric("Avg xG / Shot", f"{kpis['xg_per_shot']:.3f}")

left, right = st.columns([1.15, 1])
with left:
    st.subheader("Shot Map (sized by xG)")
    st.pyplot(plot_shots(filtered_df), width="stretch")

with right:
    st.subheader("Finishing Leaderboard (xG vs Goals)")
    if team:
        board = leaderboard(filtered_df, "player", min_shots=1).head(12)
        st.dataframe(board, width="stretch", hide_index=True)
    else:
        board = leaderboard(filtered_df, "team", min_shots=1).head(12)
        fig_lb = px.scatter(
            board,
            x="total_xg",
            y="goals",
            size="shots",
            text="team",
            hover_data=["xg_diff", "xg_per_shot"],
            height=420,
        )
        max_val = max(board["total_xg"].max(), board["goals"].max(), 1) if not board.empty else 1
        fig_lb.add_shape(type="line", x0=0, y0=0, x1=max_val, y1=max_val, line={"dash": "dash", "color": "#64748b"})
        fig_lb.update_traces(textposition="top center")
        fig_lb.update_layout(xaxis_title="Total Expected Goals (xG)", yaxis_title="Actual Goals", margin={"t": 10, "b": 0})
        st.plotly_chart(fig_lb, width="stretch")

st.divider()
st.subheader("Shot Breakdown")
b1, b2, b3 = st.columns(3)
for col, dim, title in (
    (b1, "shot_outcome", "By Outcome"),
    (b2, "shot_body_part", "By Body Part"),
    (b3, "play_pattern", "By Play Pattern"),
):
    with col:
        st.markdown(f"**{title}**")
        dim_df = breakdown_by(filtered_df, dim)
        fig_dim = px.bar(dim_df, y=dim, x="shots", orientation="h", hover_data=["goals", "total_xg"], height=260)
        fig_dim.update_layout(yaxis={"categoryorder": "total ascending", "title": None}, margin={"t": 10, "b": 0})
        st.plotly_chart(fig_dim, width="stretch")
