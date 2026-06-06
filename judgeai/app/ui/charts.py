from __future__ import annotations

import plotly.graph_objects as go

from app.models.evaluation import CriterionScore


def build_radar_chart(scores: list[CriterionScore]) -> go.Figure:
    labels = [score.criterion_name for score in scores]
    values_a = [score.score_a for score in scores]
    values_b = [score.score_b for score in scores]

    if labels:
        labels = [*labels, labels[0]]
        values_a = [*values_a, values_a[0]]
        values_b = [*values_b, values_b[0]]

    figure = go.Figure()
    figure.add_trace(
        go.Scatterpolar(
            r=values_a,
            theta=labels,
            fill="toself",
            name="Response A",
            line_color="#2563eb",
        )
    )
    figure.add_trace(
        go.Scatterpolar(
            r=values_b,
            theta=labels,
            fill="toself",
            name="Response B",
            line_color="#dc2626",
        )
    )
    figure.update_layout(
        polar={"radialaxis": {"visible": True, "range": [0, 5]}},
        margin={"l": 32, "r": 32, "t": 32, "b": 32},
        showlegend=True,
    )
    return figure
