from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from analysis import cluster_movies, select_movies

root = Path(__file__).resolve().parent
data = pd.read_csv(root / "data" / "processed.csv")
movies = data.loc[data.type.eq("Movie")].copy()
clustered, scores, summary = cluster_movies(movies)
first, last = int(movies.release_year.min()), int(movies.release_year.max())
app = Dash(__name__)
server = app.server
app.title = "Netflix movie analysis"
# Inline styling (Dash)
RED = "#E50914"
INK = "#221F1F"
card_style = {
    "backgroundColor": "#FFFFFF", "border": "1px solid #E5E7EB",
    "borderRadius": "14px", "padding": "20px", "minWidth": "0",
    "boxShadow": "0 3px 12px rgba(0,0,0,0.06)"
}
label_style = {"display": "block", "fontWeight": "bold", "marginBottom": "12px", "color": INK}
grid_style = {"display": "grid", "gridTemplateColumns": "repeat(auto-fit, minmax(min(100%, 320px), 1fr))", "gap": "20px"}
app.layout = html.Main([
    html.Header([
        html.H1("Netflix Movies Analysis", style={"color": RED, "fontSize": "38px", "margin": "0 0 8px", "fontWeight": "800"}),
        html.P("Explore release years, genres and running times in the course dataset.",
               style={"color": "#555", "margin": "0", "fontSize": "16px"})
    ], style={**card_style, "borderTop": f"5px solid {RED}", "marginBottom": "24px"}),
    html.H2("Explore the data", style={"fontSize": "20px", "marginBottom": "12px"}),
    html.Section([
        html.Div([html.Label("Genre", htmlFor="genre", style=label_style),
                  dcc.Dropdown(sorted(movies.genre.unique()), multi=True, id="genre", placeholder="All genres")], style=card_style),
        html.Div([html.Label("Release year range", style=label_style),
                  dcc.RangeSlider(first, last, 1, value=[first, last], id="years",
                    marks={v: str(v) for v in sorted(set([first, 1960, 1980, 2000, last])) if first <= v <= last},
                    tooltip={"always_visible": False}, allowCross=False)], style=card_style)
    ], style=grid_style),
    html.Div([
        html.P("SELECTED MOVIES", style={"fontSize": "12px", "fontWeight": "bold", "letterSpacing": "1px", "color": "#666", "margin": "0 0 8px"}),
        html.P(id="count", style={"fontWeight": "bold", "fontSize": "26px", "color": RED, "margin": "0"})
    ], style={**card_style, "borderLeft": f"5px solid {RED}", "margin": "20px 0"}),
    html.Div([html.Div(dcc.Graph(id=i, config={"displaylogo": False}), style=card_style) for i in ("trend", "genres", "duration")], style=grid_style),
    html.H2("Release year and duration groups", style={"color": INK, "fontSize": "24px", "marginTop": "32px", "marginBottom": "8px"}),
    html.P(f"Films from 1990 onward. K-means selected {scores.idxmax()} groups "
           f"(silhouette {scores.max():.3f}). Filters show members of these fixed groups.", style={"color": "#555", "lineHeight": "1.6"}),
    html.Div(dcc.Graph(id="clusters", config={"displaylogo": False}), style=card_style),
    html.P("Source: Investigating Netflix Movies, DataCamp project dataset.", style={"color": "#666", "fontSize": "13px", "textAlign": "center", "marginTop": "24px"})
], style={"maxWidth": "1400px", "margin": "auto", "padding": "24px", "fontFamily": "Arial, sans-serif", "color": INK, "backgroundColor": "#F4F5F7", "minHeight": "100vh"})


def chart(frame, build):
    if frame.empty:
        fig = go.Figure()
        fig.add_annotation(text="No matching movies", showarrow=False, x=.5, y=.5,
                           xref="paper", yref="paper")
    else:
        fig = build(frame)
    fig.update_layout(template="plotly_white", margin=dict(l=50,r=20,t=65,b=55),
                      font=dict(family="Arial, sans-serif", color=INK, size=12),
                      title=dict(font=dict(size=16, color=INK), x=0.02),
                      paper_bgcolor="white", plot_bgcolor="white", autosize=True)
    fig.update_xaxes(gridcolor="#EEEEEE", automargin=True)
    fig.update_yaxes(gridcolor="#EEEEEE", automargin=True)
    return fig


@app.callback(Output("count","children"), Output("trend","figure"), Output("genres","figure"),
              Output("duration","figure"), Input("genre","value"), Input("years","value"))
def update_overview(genres, years):
    selected = select_movies(movies, genres, years)
    trend = selected.groupby("release_year").size().reindex(
        range(years[0], years[1]+1), fill_value=0).rename("films").reset_index()
    popular = selected.genre.value_counts().head(10).sort_values().rename("films").reset_index()
    length = selected.groupby("decade", as_index=False).agg(minutes=("duration","mean"), films=("duration","count"))
    return (f"{len(selected):,} movies  ·  {years[0]}–{years[1]}",
            chart(selected, lambda _: px.line(trend,x="release_year",y="films",title="Movies by release year", color_discrete_sequence=[RED])),
            chart(popular, lambda f: px.bar(f,x="films",y="genre",orientation="h",title="Most frequent genres", color_discrete_sequence=[RED])),
            chart(length, lambda f: px.bar(f,x="decade",y="minutes",hover_data=["films"],title="Mean duration by decade", color_discrete_sequence=["#B20710"])))


@app.callback(Output("clusters","figure"), Input("genre","value"), Input("years","value"))
def update_clusters(genres, years):
    visible = select_movies(clustered, genres, years)
    return chart(visible, lambda f: px.scatter(f, x="release_year", y="duration", color="cluster",
                 hover_name="title", opacity=.65, color_discrete_sequence=[RED, "#2563EB", "#0F766E", "#D97706", "#7C3AED", "#475569"], labels={"duration":"Duration (minutes)"},
                 category_orders={"cluster":sorted(summary.index)}))


if __name__ == "__main__":
    app.run(debug=False)
