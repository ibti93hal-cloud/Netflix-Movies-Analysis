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
app.layout = html.Main([
    html.Header([html.H1("Netflix movie analysis"),
                 html.P("Explore release years, genres and running times in the course dataset.")]),
    html.Section([
        html.Div([html.Label("Genre", htmlFor="genre"), dcc.Dropdown(sorted(movies.genre.unique()),
                    multi=True, id="genre", placeholder="All genres")]),
        html.Div([html.Label("Release year range"), dcc.RangeSlider(first, last, 1, value=[first, last],
                    id="years", marks={v: str(v) for v in [first,1960,1980,2000,last]},
                    tooltip={"always_visible": False}, allowCross=False)])
    ], className="filters"),
    html.P(id="count"), html.Div([dcc.Graph(id=i) for i in ("trend","genres","duration")],className="grid"),
    html.H2("Release year and duration groups"),
    html.P(f"Films from 1990 onward. K-means selected {scores.idxmax()} groups "
           f"(silhouette {scores.max():.3f}). Filters show members of these fixed groups."),
    dcc.Graph(id="clusters"),
    html.P("Source: Investigating Netflix Movies, DataCamp project dataset.")
])


def chart(frame, build):
    if frame.empty:
        fig = go.Figure()
        fig.add_annotation(text="No matching movies", showarrow=False, x=.5, y=.5,
                           xref="paper", yref="paper")
    else:
        fig = build(frame)
    fig.update_layout(template="plotly_white", margin=dict(l=50,r=20,t=55,b=55))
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
            chart(selected, lambda _: px.line(trend,x="release_year",y="films",title="Movies by release year")),
            chart(popular, lambda f: px.bar(f,x="films",y="genre",orientation="h",title="Most frequent genres")),
            chart(length, lambda f: px.bar(f,x="decade",y="minutes",hover_data=["films"],title="Mean duration by decade")))


@app.callback(Output("clusters","figure"), Input("genre","value"), Input("years","value"))
def update_clusters(genres, years):
    visible = select_movies(clustered, genres, years)
    return chart(visible, lambda f: px.scatter(f, x="release_year", y="duration", color="cluster",
                 hover_name="title", opacity=.55, labels={"duration":"Duration (minutes)"},
                 category_orders={"cluster":sorted(summary.index)}))


if __name__ == "__main__":
    app.run(host="0.0.0.0" , port=8052, debug=False)
