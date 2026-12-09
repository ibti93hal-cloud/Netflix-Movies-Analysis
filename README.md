# Netflix Movies Analysis

## Project Overview
This project analyzes Netflix movies to explore release
year trends, popular genres, and movie durations using
Python and an interactive web dashboard.

## Project Objectives
- Clean and preprocess the Netflix dataset.
- Perform exploratory data analysis (EDA).
- Analyze movie release trends and genres.
- Apply clustering to identify groups of movies.
- Build an interactive dashboard using Dash and Plotly.

## Technologies Used
- Python
- Pandas
- NumPy
- Scikit-learn
- Plotly
- Dash
- Jupyter Notebook

## Dashboard Features
- Movie release year trends.
- Top movie genres.
- Average movie duration by decade.
- Movie clustering visualization.
- Interactive genre dropdown.
- Interactive release year range slider.

## Project Files
- app.py: Interactive dashboard.
- analysis.py: Data analysis and clustering functions.
- Netflix_Analysis.ipynb: Analysis notebook.
- data/netflix_data.csv: Original dataset.
- data/processed.csv: Cleaned dataset.
- requirements.txt: Required Python libraries.
## Automation

The project uses Windows Task Scheduler to automatically
run the refresh_data.py script every hour.

The script:
- Reads the original Netflix dataset.
- Cleans and prepares the data.
- Updates processed.csv.
- Records execution timestamps and results in refresh.log.

### Execution Results

- Total records: 4,812
- Total movies: 4,677
- Exit Code: 0
- Task execution: Successful
- Schedule: Every hour

### Manual Execution

```bash
python refresh_data.py
```

The automation runs locally on Windows.
The deployed Render dashboard uses the uploaded dataset.
## How to Run

Install the required libraries:

```bash
pip install -r requirements.txt
```

Run the dashboard:

```bash
python app.py
```

## Course
Advanced Web Analytics

## University
Umm Al-Qura University
