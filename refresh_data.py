import pandas as pd
from pathlib import Path
from datetime import datetime

root = Path(__file__).resolve().parent

source = root / "data" / "netflix_data.csv"
target = root / "data" / "processed.csv"

raw = pd.read_csv(source)

clean = raw.drop_duplicates().dropna(how="all").copy()

for column in ["type", "genre", "title", "show_id"]:
    clean[column] = clean[column].astype("string").str.strip().replace("", pd.NA)

clean["duration"] = pd.to_numeric(
    clean["duration"], errors="coerce"
)

clean["release_year"] = pd.to_numeric(
    clean["release_year"], errors="coerce"
)

clean["date_added"] = pd.to_datetime(
    clean["date_added"].str.strip(),
    format="%B %d, %Y",
    errors="coerce"
)

clean = clean.dropna(
    subset=["show_id", "type", "release_year", "genre"]
).copy()

clean["release_year"] = clean["release_year"].astype(int)

clean["decade"] = (clean["release_year"] // 10) * 10

clean.to_csv(target, index=False)

movies = clean[clean["type"] == "Movie"]

message = (
    f"{datetime.now()} | Refresh successful | "
    f"Records: {len(clean)} | Movies: {len(movies)}"
)

print(message)

with open(root / "refresh.log", "a", encoding="utf-8") as log:
    log.write(message + "\n")