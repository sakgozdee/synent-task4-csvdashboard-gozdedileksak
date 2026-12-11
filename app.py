import pandas as pd
import streamlit as st
import plotly.express as px

# Page configuration must be the first Streamlit command
st.set_page_config(page_title="CSV to Dashboard", layout="wide")

st.title("CSV to Dashboard")
st.write("Upload any CSV file to explore it with interactive charts.")

SAMPLE_PATH = "netflix_clean.csv"
MAX_CATEGORIES = 10  # columns with <= 10 unique values get a multiselect filter


@st.cache_data
def load_data(source):
    """Read a CSV file (path or uploaded file) into a DataFrame."""
    return pd.read_csv(source)


# 1) File upload widget
uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])

# 2) Use the uploaded file, otherwise fall back to the sample dataset
if uploaded_file is not None:
    df = load_data(uploaded_file)
    st.success(f"Loaded: {uploaded_file.name}")
else:
    df = load_data(SAMPLE_PATH)
    st.info("No file uploaded. Showing the sample Netflix dataset.")

# 3) Sidebar filters
st.sidebar.header("Filters")
filter_columns = st.sidebar.multiselect(
    "Columns to filter on", options=list(df.columns)
)

filtered_df = df.copy()

for col in filter_columns:
    series = df[col]
    is_continuous = (
        pd.api.types.is_numeric_dtype(series)
        and not pd.api.types.is_bool_dtype(series)
        and series.nunique() > MAX_CATEGORIES
    )

    if is_continuous:
        # Numeric column with many values -> range slider
        min_val, max_val = series.min(), series.max()
        if pd.api.types.is_integer_dtype(series):
            min_val, max_val = int(min_val), int(max_val)
        else:
            min_val, max_val = float(min_val), float(max_val)
        selected = st.sidebar.slider(col, min_val, max_val, (min_val, max_val))
        filtered_df = filtered_df[filtered_df[col].between(selected[0], selected[1])]

    elif series.nunique() <= MAX_CATEGORIES:
        # Few unique values -> multiselect
        options = sorted(series.dropna().astype(str).unique())
        selected = st.sidebar.multiselect(col, options, default=options)
        filtered_df = filtered_df[filtered_df[col].astype(str).isin(selected)]

    else:
        # Text column with many unique values -> search box
        text = st.sidebar.text_input(f"Search in '{col}'")
        if text:
            mask = filtered_df[col].astype(str).str.contains(text, case=False, na=False)
            filtered_df = filtered_df[mask]

# 4) Stop early if the filters remove every row
if filtered_df.empty:
    st.warning("No rows match the selected filters.")
    st.stop()

# 5) Key numbers (calculated on the filtered data)
col1, col2, col3 = st.columns(3)
col1.metric("Rows", f"{len(filtered_df):,}")
col2.metric("Columns", filtered_df.shape[1])
col3.metric("Missing values", f"{int(filtered_df.isnull().sum().sum()):,}")
st.caption(f"Showing {len(filtered_df):,} of {len(df):,} rows")

# 6) Column details
with st.expander("Column details"):
    info = pd.DataFrame(
        {
            "dtype": filtered_df.dtypes.astype(str),
            "missing": filtered_df.isnull().sum(),
            "unique": filtered_df.nunique(),
        }
    )
    st.dataframe(info, width="stretch")

# 6b) Chart builder
st.subheader("Chart builder")

all_cols = filtered_df.columns.tolist()
numeric_cols = filtered_df.select_dtypes(include="number").columns.tolist()
# Only low-cardinality columns are useful for coloring
color_options = ["None"] + [c for c in all_cols if filtered_df[c].nunique() <= 15]

left, right = st.columns([1, 3])

with left:
    chart_type = st.selectbox(
        "Chart type", ["Bar", "Line", "Scatter", "Histogram", "Box"]
    )
    color_col = st.selectbox("Color by (optional)", color_options)
    color_col = None if color_col == "None" else color_col

    if chart_type in ("Bar", "Line"):
        x_col = st.selectbox("X axis", all_cols)
        agg = st.selectbox("Aggregation", ["Count", "Mean", "Sum", "Median"])
        y_col = None
        if agg != "Count":
            if numeric_cols:
                y_col = st.selectbox("Y axis (numeric)", numeric_cols)
            else:
                st.warning("This dataset has no numeric columns.")
                st.stop()
        if chart_type == "Bar":
            top_n = st.slider("Top N categories", 5, 50, 15)

    elif chart_type == "Scatter":
        if len(numeric_cols) < 2:
            st.warning("Scatter plot needs at least two numeric columns.")
            st.stop()
        x_col = st.selectbox("X axis (numeric)", numeric_cols)
        y_col = st.selectbox(
            "Y axis (numeric)", numeric_cols, index=min(1, len(numeric_cols) - 1)
        )

    elif chart_type == "Histogram":
        if not numeric_cols:
            st.warning("Histogram needs a numeric column.")
            st.stop()
        x_col = st.selectbox("Column (numeric)", numeric_cols)
        bins = st.slider("Number of bins", 5, 100, 30)

    else:  # Box
        if not numeric_cols:
            st.warning("Box plot needs a numeric column.")
            st.stop()
        y_col = st.selectbox("Value (numeric)", numeric_cols)
        box_x = st.selectbox("Group by (optional)", color_options)
        box_x = None if box_x == "None" else box_x

with right:
    # A column cannot be used for both axis and color in grouped charts
    if chart_type in ("Bar", "Line") and color_col == x_col:
        color_col = None

    if chart_type in ("Bar", "Line"):
        group_cols = [x_col] if color_col is None else [x_col, color_col]
        if agg == "Count":
            data = filtered_df.groupby(group_cols).size().reset_index(name="value")
            y_label = "count"
        else:
            data = (
                filtered_df.groupby(group_cols)[y_col]
                .agg(agg.lower())
                .reset_index(name="value")
            )
            y_label = f"{agg.lower()} of {y_col}"

        if chart_type == "Bar":
            top_x = data.groupby(x_col)["value"].sum().nlargest(top_n).index
            data = data[data[x_col].isin(top_x)]
            fig = px.bar(
                data, x=x_col, y="value", color=color_col,
                barmode="group", labels={"value": y_label},
            )
            fig.update_xaxes(type="category", categoryorder="total descending")
        else:
            fig = px.line(
                data.sort_values(x_col), x=x_col, y="value", color=color_col,
                markers=True, labels={"value": y_label},
            )

    elif chart_type == "Scatter":
        plot_df = filtered_df
        if len(plot_df) > 5000:
            plot_df = plot_df.sample(5000, random_state=42)
            st.caption("Showing a random sample of 5,000 points for speed.")
        fig = px.scatter(plot_df, x=x_col, y=y_col, color=color_col, opacity=0.7)

    elif chart_type == "Histogram":
        fig = px.histogram(filtered_df, x=x_col, nbins=bins, color=color_col)

    else:  # Box
        fig = px.box(filtered_df, x=box_x, y=y_col, color=color_col)

    st.plotly_chart(fig, width="stretch")

# 6c) Correlation heatmap
st.subheader("Correlation heatmap")

# ID-like columns carry no statistical meaning, so they are excluded by default
default_corr_cols = [
    c for c in numeric_cols
    if c.lower() != "id" and not c.lower().endswith("_id")
]
corr_cols = st.multiselect(
    "Columns to include", numeric_cols, default=default_corr_cols
)

if len(corr_cols) >= 2:
    corr = filtered_df[corr_cols].corr()
    fig_corr = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto",
    )
    st.plotly_chart(fig_corr, width="stretch")
else:
    st.info("Select at least two numeric columns for the correlation heatmap.")

# 6d) Summary statistics
with st.expander("Summary statistics (numeric columns)"):
    if numeric_cols:
        st.dataframe(filtered_df[numeric_cols].describe().T, width="stretch")
    else:
        st.write("No numeric columns found.")

# 7) Data preview
st.subheader("Data preview")
st.dataframe(filtered_df.head(20), width="stretch")

# 8) Download the filtered data
st.download_button(
    label="Download filtered data as CSV",
    data=filtered_df.to_csv(index=False).encode("utf-8"),
    file_name="filtered_data.csv",
    mime="text/csv",
)