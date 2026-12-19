
import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Air Quality Intelligence",
    page_icon="🌍",
    layout="wide"
)

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    df = pd.read_csv(
        "data/processed/india_air_quality_cleaned.csv",
        parse_dates=["date"]
    )

    df["Index Value"] = pd.to_numeric(
        df["Index Value"], errors="coerce"
    )

    return df


df = load_data()

# --------------------------------------------------
# 3. SIDEBAR FILTERS AND NAVIGATION
# --------------------------------------------------

st.sidebar.title("🌍 Air Quality Intelligence")
st.sidebar.caption("Indian Cities | 2015–2023")

page = st.sidebar.radio(
    "Navigate",
    [
        "Overview",
        "City Explorer",
        "Pollution Trends",
        "Seasonal Analysis",
        "Pollutant Analysis",
        "Dataset"
    ]
)

st.sidebar.divider()
st.sidebar.subheader("Global Filters")

min_date = df["date"].min().date()
max_date = df["date"].max().date()

date_range = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

categories = sorted(df["Air Quality"].dropna().unique())

selected_categories = st.sidebar.multiselect(
    "AQI Categories",
    categories,
    default=categories
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered_df = df[
    (df["date"].dt.date >= start_date)
    & (df["date"].dt.date <= end_date)
    & (df["Air Quality"].isin(selected_categories))
].copy()

# --------------------------------------------------
# 4. COMMON HEADER
# --------------------------------------------------

st.title("🌍 Air Quality Intelligence")
st.write(
    "Explore historical air quality patterns, "
    "pollution trends and seasonal variations "
    "across Indian cities."
)

st.caption(
    f"Showing data from {start_date} to {end_date}"
)

if filtered_df.empty:
    st.warning("No records found for the selected filters.")
    st.stop()

# --------------------------------------------------
# 5. OVERVIEW
# --------------------------------------------------

if page == "Overview":

    st.header("Air Quality Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Records",
        f"{len(filtered_df):,}"
    )

    col2.metric(
        "Cities",
        filtered_df["City"].nunique()
    )

    col3.metric(
        "Average AQI",
        f"{filtered_df['Index Value'].mean():.2f}"
    )

    col4.metric(
        "Maximum AQI",
        f"{filtered_df['Index Value'].max():.0f}"
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("AQI Category Distribution")

        category_counts = (
            filtered_df["Air Quality"]
            .value_counts()
            .rename_axis("Category")
            .reset_index(name="Records")
        )

        fig = px.pie(
            category_counts,
            names="Category",
            values="Records",
            hole=0.45,
            title="Distribution of AQI Categories"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Top 10 Cities by Average AQI")

        city_aqi = (
            filtered_df.groupby("City")["Index Value"]
            .mean()
            .reset_index()
            .sort_values("Index Value", ascending=False)
            .head(10)
        )

        fig = px.bar(
            city_aqi.sort_values("Index Value"),
            x="Index Value",
            y="City",
            orientation="h",
            title="Cities with Highest Average AQI",
            labels={
                "Index Value": "Average AQI",
                "City": "City"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Dataset Summary")

    st.write(
        f"""
        - Number of records: {len(filtered_df):,}
        - Number of cities: {filtered_df['City'].nunique()}
        - Date range: {start_date} to {end_date}
        - Number of AQI categories: {filtered_df['Air Quality'].nunique()}
        """
    )

# --------------------------------------------------
# 6. CITY EXPLORER
# --------------------------------------------------

elif page == "City Explorer":

    st.header("Explore Individual Cities")

    cities = sorted(filtered_df["City"].dropna().unique())

    selected_city = st.selectbox(
        "Choose a city",
        cities
    )

    city_df = filtered_df[
        filtered_df["City"] == selected_city
    ].sort_values("date")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average AQI",
        f"{city_df['Index Value'].mean():.2f}"
    )

    col2.metric(
        "Maximum AQI",
        f"{city_df['Index Value'].max():.0f}"
    )

    col3.metric(
        "Records",
        f"{len(city_df):,}"
    )

    st.subheader(f"AQI History – {selected_city}")

    fig = px.line(
        city_df,
        x="date",
        y="Index Value",
        title=f"Historical AQI – {selected_city}",
        labels={
            "date": "Date",
            "Index Value": "AQI"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("AQI Category Distribution")

    city_categories = (
        city_df["Air Quality"]
        .value_counts()
        .rename_axis("Category")
        .reset_index(name="Records")
    )

    fig = px.bar(
        city_categories,
        x="Category",
        y="Records",
        title="AQI Categories Recorded"
    )

    st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# 7. POLLUTION TRENDS
# --------------------------------------------------

elif page == "Pollution Trends":

    st.header("Pollution Trends Over Time")

    yearly = (
        filtered_df.groupby("Year")["Index Value"]
        .mean()
        .reset_index()
    )

    fig = px.line(
        yearly,
        x="Year",
        y="Index Value",
        markers=True,
        title="Yearly Average AQI"
    )

    st.plotly_chart(fig, use_container_width=True)

    monthly = filtered_df.copy()

    monthly["Month_Date"] = (
        monthly["date"].dt.to_period("M").dt.to_timestamp()
    )

    monthly_trend = (
        monthly.groupby("Month_Date")["Index Value"]
        .mean()
        .reset_index()
    )

    fig = px.line(
        monthly_trend,
        x="Month_Date",
        y="Index Value",
        markers=True,
        title="Monthly Average AQI"
    )

    st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# 8. SEASONAL ANALYSIS
# --------------------------------------------------

elif page == "Seasonal Analysis":

    st.header("Seasonal Pollution Analysis")

    season_order = [
        "Winter",
        "Summer",
        "Monsoon",
        "Post-Monsoon"
    ]

    seasonal = (
        filtered_df.groupby("Season")["Index Value"]
        .mean()
        .reindex(season_order)
        .dropna()
        .reset_index()
    )

    fig = px.bar(
        seasonal,
        x="Season",
        y="Index Value",
        title="Average AQI Across Seasons",
        labels={"Index Value": "Average AQI"}
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Seasonal AQI by Year")

    seasonal_yearly = (
        filtered_df.groupby(["Year", "Season"])["Index Value"]
        .mean()
        .reset_index()
    )

    fig = px.line(
        seasonal_yearly,
        x="Year",
        y="Index Value",
        color="Season",
        markers=True,
        title="Yearly Seasonal AQI Comparison"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Seasonal Summary")

    st.dataframe(
        seasonal.sort_values("Index Value", ascending=False),
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# 9. POLLUTANT ANALYSIS
# --------------------------------------------------

elif page == "Pollutant Analysis":

    st.header("Prominent Pollutant Analysis")

    pollutant_df = (
        filtered_df["Prominent Pollutant"]
        .fillna("Unknown")
        .value_counts()
        .reset_index()
    )

    pollutant_df.columns = ["Pollutant", "Records"]

    fig = px.bar(
        pollutant_df,
        x="Pollutant",
        y="Records",
        title="Frequency of Prominent Pollutants",
        text="Records"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Pollutant Frequency")

    st.dataframe(
        pollutant_df,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "This dataset records the prominent pollutant category "
        "for each observation. It does not provide individual "
        "pollutant concentration measurements."
    )

# --------------------------------------------------
# 10. DATASET
# --------------------------------------------------

elif page == "Dataset":

    st.header("Explore the Dataset")

    st.write(
        "Inspect records after applying the sidebar filters."
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        height=500
    )

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Filtered Dataset",
        data=csv,
        file_name="filtered_air_quality_data.csv",
        mime="text/csv"
    )

# --------------------------------------------------
# 11. FOOTER
# --------------------------------------------------

st.sidebar.divider()
st.sidebar.caption(
    "Air Quality Intelligence | Data Science Project"
)
