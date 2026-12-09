import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits


def cluster_movies(movies):
    """Compare two to six clusters for films released from 1990."""
    recent = movies.loc[movies.release_year.ge(1990) & movies.duration.gt(0)].copy()
    features = recent[["release_year", "duration"]]
    scaled = StandardScaler().fit_transform(features)
    scores = {}
    assignments = {}
    with threadpool_limits(limits=1):
        for k in range(2, 7):
            labels = KMeans(n_clusters=k, random_state=42, n_init=10).fit_predict(scaled)
            scores[k] = silhouette_score(scaled, labels)
            assignments[k] = labels
    best_k = max(scores, key=scores.get)
    recent["cluster"] = assignments[best_k]
    # Number the groups by average release year for consistent display.
    order = recent.groupby("cluster").release_year.mean().sort_values().index
    recent["cluster"] = recent.cluster.map({label: f"Group {i}" for i, label in enumerate(order, 1)})
    summary = recent.groupby("cluster").agg(
        films=("show_id", "size"), avg_year=("release_year", "mean"),
        avg_minutes=("duration", "mean")
    ).round(1)
    return recent, pd.Series(scores, name="silhouette"), summary


def select_movies(movies, genres, years):
    subset = movies.loc[movies.release_year.between(*years)]
    return subset.loc[subset.genre.isin(genres)] if genres else subset
