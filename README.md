# Task 4: CSV to Dashboard (Streamlit)

An interactive web dashboard that turns **any CSV file** into explorable charts. The user uploads a dataset, filters it from a sidebar, builds charts by choosing columns, inspects correlations, and downloads the filtered data.

Built for the **Synent Technologies Data Science Internship** (Task 4, Intermediate level).

## Live Demo

**Try the dashboard online: https://sakgozdee-csv-dashboard.streamlit.app**

The app is deployed on Streamlit Community Cloud. It opens with the sample Netflix dataset, and you can upload your own CSV file at any time. (If the app has been idle, it may take a few seconds to wake up.)

## Problem Statement

Data usually arrives as a CSV file, and exploring it normally means writing code each time. The goal of this task is to build a dashboard that lets a non-technical user:

1. Upload a dataset.
2. Visualize it with dynamic charts.
3. Explore it interactively without touching any code.

The app is not tied to one dataset. Filters, chart options and column lists are generated automatically from the columns of whatever file is uploaded.

## Dataset

| Dataset | Rows | Columns | Role |
|---|---|---|---|
| `netflix_clean.csv` | 8,807 | 21 | Built-in sample dataset (shown when nothing is uploaded) |
| Titanic (cleaned in Task 1) | 891 | 12 | Used to test that the app works with a different CSV |

`netflix_clean.csv` is the cleaned and feature-engineered Netflix Movies and TV Shows dataset from **Task 3** (12 original columns plus 9 engineered columns such as the year and month a title was added, years until it reached Netflix, and the number of genres and cast members).

Any other CSV can be uploaded through the app (limit: 200 MB per file).

## Features

| Feature | Description |
|---|---|
| CSV upload | `st.file_uploader`; falls back to the sample Netflix data if no file is uploaded |
| Dataset overview | Live row count, column count and missing-value count, plus a data preview |
| Column details | Data type, missing values and unique values for every column |
| Dynamic sidebar filters | The user picks the columns to filter on. The widget type is chosen automatically: range slider for numeric columns, multiselect for columns with few unique values, search box for text columns |
| Chart builder | Bar, Line, Scatter, Histogram and Box charts. The user picks the axes, an aggregation (count, mean, sum, median) and an optional color column |
| Correlation heatmap | Pearson correlation of numeric columns, with column selection (ID-like columns are excluded by default) |
| Summary statistics | `describe()` table for numeric columns |
| Download | The filtered data can be downloaded as a CSV file |

All charts are interactive (hover for exact values, zoom, pan) thanks to Plotly.

## Approach

1. **Environment**: Python, Streamlit for the web interface, pandas for data handling, Plotly Express for interactive charts.
2. **Loading**: The CSV is read with `pandas` and cached with `st.cache_data`, so it is not re-read on every interaction.
3. **Dynamic filters**: For each selected column the app inspects the data type and number of unique values, then builds the matching widget. Filters are applied one after another to produce `filtered_df`.
4. **One source of truth**: Every metric, chart, table and the download button read from `filtered_df`, so the whole dashboard updates together when a filter changes.
5. **Chart builder**: For Bar and Line charts the data is first aggregated with `groupby`; Bar charts show the top N categories to stay readable. Scatter plots use a random sample of 5,000 points for speed on large files.
6. **Safeguards**: The app shows a warning instead of crashing when filters remove every row or when a chart needs numeric columns that the dataset does not have.

## Results

The dashboard works on both test datasets without any code changes.

**Netflix (sample dataset):** The app opens with 8,807 rows and 21 columns. The bar chart of `type` shows roughly 6,100 movies against 2,700 TV shows.

**Titanic (uploaded):** 891 rows and 12 columns. The correlation heatmap reproduces the well-known relationships: survival is negatively correlated with passenger class (-0.34) and positively with having a cabin (0.32) and with fare (0.26); fare and passenger class are strongly negatively correlated (-0.55).

### Screenshots

**Home page and dataset overview (Netflix sample)**

![Home](images/01_home_netflix.png)

**Sidebar filters** (type = Movie, release year 2015-2021)

![Filters](images/02_filters.png)

**Chart builder: bar chart**

![Bar chart](images/03_bar_chart.png)

**Chart builder: line chart**

![Line chart](images/04_line_chart.png)

**Correlation heatmap**

![Heatmap](images/05_heatmap.png)

**A different dataset uploaded (Titanic)**

![Titanic upload](images/06_titanic_upload.png)

## How to Run Locally

```bash
# 1. Clone the repository
git clone https://github.com/sakgozdee/synent-task4-csvdashboard-gozdedileksak.git
cd synent-task4-csvdashboard-gozdedileksak

# 2. Install the dependencies
pip install -r requirements.txt

# 3. Start the app
python -m streamlit run app.py
```

The app opens at `http://localhost:8501`.

## Repository Structure

```
synent-task4-csvdashboard-gozdedileksak/
├── app.py              # Streamlit dashboard
├── requirements.txt    # Python dependencies
├── netflix_clean.csv   # Sample dataset (from Task 3)
├── images/             # Screenshots used in this README
└── README.md
```

## Tech Stack

Python, Streamlit, Pandas, Plotly Express

## Limitations and Future Work

- Date columns are treated as plain text; adding automatic date parsing would allow time-based filters and resampling.
- Only CSV files are supported; Excel and JSON upload could be added.
- Charts can be exported only through Plotly's built-in image button; a "download chart" feature could be added.

## Author

**Gözde Dilek Sak**
Data Science Intern, Synent Technologies
