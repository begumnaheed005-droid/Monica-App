import streamlit as st
st.__version__

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="Global Layoff Trends Analysis - Group 6",
    layout="wide"
)

sns.set_style("whitegrid")

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("layoff.csv")
    return df

raw_df = load_data()

# --------------------------------------------------
# DATA CLEANING FUNCTION
# --------------------------------------------------
@st.cache_data
def clean_data(df):
    df = df.copy()

    original_rows = len(df)
    original_duplicates = df.duplicated().sum()

    # Remove duplicates
    df.drop_duplicates(inplace=True)

    # Keep missing value counts before cleaning
    missing_before = df.isnull().sum()

    # Regex-based text cleaning
    text_cols = ["company", "industry", "country", "stage", "location"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].apply(lambda x: re.sub(r"\s+", " ", x))  # remove extra spaces
            df[col] = df[col].apply(lambda x: re.sub(r"[^A-Za-z0-9\s&\-/.,]", "", x))  # remove unwanted chars
            df[col] = df[col].replace("nan", pd.NA)

    # Convert date column
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    # Fill numeric missing values
    if "total_laid_off" in df.columns:
        df["total_laid_off"] = pd.to_numeric(df["total_laid_off"], errors="coerce")
        df["total_laid_off"] = df["total_laid_off"].fillna(0)

    if "percentage_laid_off" in df.columns:
        df["percentage_laid_off"] = pd.to_numeric(df["percentage_laid_off"], errors="coerce")
        df["percentage_laid_off"] = df["percentage_laid_off"].fillna(0)

    if "funds_raised" in df.columns:
        df["funds_raised"] = pd.to_numeric(df["funds_raised"], errors="coerce")

    # Drop important nulls
    required_cols = []
    if "company" in df.columns:
        required_cols.append("company")
    if "date" in df.columns:
        required_cols.append("date")

    if required_cols:
        df.dropna(subset=required_cols, inplace=True)

    # Feature engineering
    if "date" in df.columns:
        df["year"] = df["date"].dt.year
        df["month"] = df["date"].dt.month
        df["month_name"] = df["date"].dt.month_name()

    # Regex extraction from source column
    if "source" in df.columns:
        df["source_domain"] = df["source"].astype(str).apply(
            lambda x: re.search(r"https?://(?:www\.)?([^/]+)", x).group(1)
            if re.search(r"https?://(?:www\.)?([^/]+)", x)
            else "Unknown"
        )
    else:
        df["source_domain"] = "Unknown"

    missing_after = df.isnull().sum()

    cleaning_summary = {
        "original_rows": original_rows,
        "duplicates_found": int(original_duplicates),
        "rows_after_cleaning": len(df),
        "rows_removed": original_rows - len(df)
    }

    return df, missing_before, missing_after, cleaning_summary

clean_df, missing_before, missing_after, cleaning_summary = clean_data(raw_df)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------
st.sidebar.title("Navigation")
section = st.sidebar.radio(
    "Go to Section",
    [
        "Project Overview",
        "Part 1 - Data Collection",
        "Part 2 - Data Cleaning",
        "Part 3 - Data Analysis",
        "Part 4 - Data Visualization",
        "Part 5 - Interactive Dashboard"
    ]
)

# Shared filters for dashboard / visualization
st.sidebar.markdown("---")
st.sidebar.subheader("Common Filters")

country_options = sorted(clean_df["country"].dropna().unique()) if "country" in clean_df.columns else []
industry_options = sorted(clean_df["industry"].dropna().unique()) if "industry" in clean_df.columns else []
year_options = sorted(clean_df["year"].dropna().unique()) if "year" in clean_df.columns else []

selected_country = st.sidebar.multiselect(
    "Select Country",
    options=country_options,
    default=country_options
)

selected_industry = st.sidebar.multiselect(
    "Select Industry",
    options=industry_options,
    default=industry_options
)

selected_year = st.sidebar.multiselect(
    "Select Year",
    options=year_options,
    default=year_options
)

# Regex search
st.sidebar.subheader("Regex Search")
regex_pattern = st.sidebar.text_input(
    "Search in company / industry / country",
    value=""
)

filtered_df = clean_df.copy()

if "country" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["country"].isin(selected_country)]

if "industry" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["industry"].isin(selected_industry)]

if "year" in filtered_df.columns:
    filtered_df = filtered_df[filtered_df["year"].isin(selected_year)]

if regex_pattern:
    try:
        filtered_df = filtered_df[
            filtered_df["company"].str.contains(regex_pattern, case=False, na=False, regex=True) |
            filtered_df["industry"].str.contains(regex_pattern, case=False, na=False, regex=True) |
            filtered_df["country"].str.contains(regex_pattern, case=False, na=False, regex=True)
        ]
        st.sidebar.success("Valid regex pattern applied")
    except re.error:
        st.sidebar.error("Invalid regex pattern")

# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.title("Global Layoff Trends Analysis - Group 6")

# --------------------------------------------------
# PROJECT OVERVIEW
# --------------------------------------------------
if section == "Project Overview":
    st.header("Project Summary")
    st.write("""
    This project analyzes global layoff trends using a layoffs dataset. The project covers the complete
    workflow required in the assignment: data collection, data cleaning, data analysis, data visualization,
    and development of an interactive web application. The goal is to identify layoff patterns across
    companies, industries, countries, company stages, and time.
    """)

    st.header("Group Members")
    st.write("""
    - Monica Priya Padmanabhan
    - Muhammad Ahmed
    - Kanisvanth Paramesh
    """)

    st.header("Dataset Description")
    st.write("""
    The dataset contains information related to company layoffs, including company name, location, industry,
    total number of employees laid off, percentage laid off, funding raised, country, stage, and date.
    This dataset is used to identify overall trends, major affected sectors, and time-based patterns.
    """)

    st.header("How Regex Is Used")
    st.write("""
    Regex is used in this project for:
    1. Cleaning text columns by removing extra spaces and unwanted special characters
    2. Searching records dynamically using pattern-based filtering
    3. Extracting source domains from URLs where applicable
    """)

# --------------------------------------------------
# PART 1 - DATA COLLECTION
# --------------------------------------------------
elif section == "Part 1 - Data Collection":
    st.header("Part 1 - Data Collection")

    st.subheader("1. Load the Dataset")
    st.code('df = pd.read_csv("layoffs (1).csv")', language="python")

    st.subheader("2. Dataset Shape")
    rows, cols = raw_df.shape
    st.write(f"Number of rows: **{rows}**")
    st.write(f"Number of columns: **{cols}**")

    st.subheader("3. Column Names")
    st.write(list(raw_df.columns))

    st.subheader("4. Data Types")
    dtype_df = pd.DataFrame(raw_df.dtypes, columns=["Data Type"]).reset_index()
    dtype_df.columns = ["Column Name", "Data Type"]
    st.dataframe(dtype_df, use_container_width=True)

    st.subheader("5. Sample Rows")
    st.dataframe(raw_df.head(10), use_container_width=True)

    st.subheader("6. Basic Dataset Information")
    info_data = pd.DataFrame({
        "Column": raw_df.columns,
        "Non-Null Count": raw_df.notnull().sum().values,
        "Missing Values": raw_df.isnull().sum().values
    })
    st.dataframe(info_data, use_container_width=True)

# --------------------------------------------------
# PART 2 - DATA CLEANING
# --------------------------------------------------
elif section == "Part 2 - Data Cleaning":
    st.header("Part 2 - Data Cleaning")

    st.subheader("Cleaning Steps Performed")
    st.write("""
    - Removed duplicate rows
    - Cleaned text columns using regex
    - Removed extra spaces
    - Removed unwanted special characters
    - Converted the date column into datetime format
    - Filled missing values in numeric columns
    - Dropped rows missing critical fields such as company and date
    - Created new columns for year, month, and month name
    """)

    st.subheader("Regex Used in Cleaning")
    st.code(r'''
re.sub(r"\s+", " ", x)
re.sub(r"[^A-Za-z0-9\s&\-/.,]", "", x)
''', language="python")

    st.subheader("Cleaning Summary")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Original Rows", cleaning_summary["original_rows"])
    c2.metric("Duplicates Found", cleaning_summary["duplicates_found"])
    c3.metric("Rows After Cleaning", cleaning_summary["rows_after_cleaning"])
    c4.metric("Rows Removed", cleaning_summary["rows_removed"])

    st.subheader("Missing Values Before Cleaning")
    missing_before_df = pd.DataFrame({
        "Column": missing_before.index,
        "Missing Values Before": missing_before.values
    })
    st.dataframe(missing_before_df, use_container_width=True)

    st.subheader("Missing Values After Cleaning")
    missing_after_df = pd.DataFrame({
        "Column": missing_after.index,
        "Missing Values After": missing_after.values
    })
    st.dataframe(missing_after_df, use_container_width=True)

    st.subheader("Cleaned Dataset Preview")
    st.dataframe(clean_df.head(10), use_container_width=True)

# --------------------------------------------------
# PART 3 - DATA ANALYSIS
# --------------------------------------------------
elif section == "Part 3 - Data Analysis":
    st.header("Part 3 - Data Analysis")

    total_layoffs = int(filtered_df["total_laid_off"].sum()) if "total_laid_off" in filtered_df.columns else 0
    total_companies = filtered_df["company"].nunique() if "company" in filtered_df.columns else 0
    total_countries = filtered_df["country"].nunique() if "country" in filtered_df.columns else 0
    avg_layoffs = round(filtered_df["total_laid_off"].mean(), 2) if "total_laid_off" in filtered_df.columns else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Layoffs", total_layoffs)
    c2.metric("Total Companies", total_companies)
    c3.metric("Total Countries", total_countries)
    c4.metric("Average Layoffs per Record", avg_layoffs)

    st.subheader("Top 10 Companies by Total Layoffs")
    top_companies = (
        filtered_df.groupby("company")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    st.dataframe(top_companies, use_container_width=True)

    st.subheader("Top 10 Industries by Total Layoffs")
    top_industries = (
        filtered_df.groupby("industry")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    st.dataframe(top_industries, use_container_width=True)

    st.subheader("Top 10 Countries by Total Layoffs")
    top_countries = (
        filtered_df.groupby("country")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    st.dataframe(top_countries, use_container_width=True)

    st.subheader("Year-wise Layoffs")
    yearly_layoffs = (
        filtered_df.groupby("year")["total_laid_off"]
        .sum()
        .sort_index()
        .reset_index()
    )
    st.dataframe(yearly_layoffs, use_container_width=True)

    st.subheader("Stage-wise Layoffs")
    stage_layoffs = (
        filtered_df.groupby("stage")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    st.dataframe(stage_layoffs, use_container_width=True)

    if "source_domain" in filtered_df.columns:
        st.subheader("Regex Extracted Source Domains")
        st.dataframe(
            filtered_df[["company", "source", "source_domain"]].head(10),
            use_container_width=True
        )

# --------------------------------------------------
# PART 4 - DATA VISUALIZATION
# --------------------------------------------------
elif section == "Part 4 - Data Visualization":
    st.header("Part 4 - Data Visualization")

    # 1. Top Companies (BAR)
    st.subheader("Top 10 Companies by Total Layoffs")
    top_companies = (
        filtered_df.groupby("company")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(x=top_companies.values, y=top_companies.index, ax=ax)
    st.pyplot(fig)

    # 2. Industry (BOXPLOT)
    st.subheader("Layoff Distribution by Industry")

    fig, ax = plt.subplots(figsize=(12, 5))
    sns.boxplot(data=filtered_df, x="industry", y="total_laid_off", ax=ax)
    plt.xticks(rotation=45)
    st.pyplot(fig)

    # 3. Histogram
    st.subheader("Distribution of Layoffs")

    fig, ax = plt.subplots()
    ax.hist(filtered_df["total_laid_off"], bins=30)
    st.pyplot(fig)

    # 4. Country (BAR)
    st.subheader("Top Countries by Layoffs")

    country_layoffs = (
        filtered_df.groupby("country")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(x=country_layoffs.values, y=country_layoffs.index, ax=ax)
    st.pyplot(fig)
      # -------------------------------
    # PIE CHART (NEW)
    # -------------------------------
    st.subheader("Top 5 Countries Share (Pie Chart)")

    top5_countries = (
       filtered_df.groupby("country")["total_laid_off"]
       .sum()
       .sort_values(ascending=False)
       .head(5)
   )

    fig, ax = plt.subplots()
    ax.pie(top5_countries, labels=top5_countries.index, autopct='%1.1f%%')
    st.pyplot(fig) 

    # 5. Year Trend (LINE)
    st.subheader("Year-wise Layoffs")

    yearly_layoffs = (
        filtered_df.groupby("year")["total_laid_off"]
        .sum()
        .sort_index()
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(yearly_layoffs.index, yearly_layoffs.values, marker="o")
    st.pyplot(fig)

    # 6. Stage-wise (ADDED)
    st.subheader("Stage-wise Layoffs")

    stage_layoffs = (
        filtered_df.groupby("stage")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(x=stage_layoffs.values, y=stage_layoffs.index, ax=ax)
    st.pyplot(fig)

    # 7. Scatter
    st.subheader("Funds Raised vs Layoffs")

    scatter_df = filtered_df[
        filtered_df["funds_raised"].notna() &
        filtered_df["total_laid_off"].notna()
    ]

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.scatterplot(data=scatter_df, x="funds_raised", y="total_laid_off", ax=ax)
    st.pyplot(fig)

    # 8. Time Series
    st.subheader("Layoffs Over Time")

    layoff_time = (
        filtered_df.groupby("date")["total_laid_off"]
        .sum()
        .sort_index()
    )

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(layoff_time.index, layoff_time.values)
    plt.xticks(rotation=45)
    st.pyplot(fig)

# --------------------------------------------------
# PART 5 - INTERACTIVE DASHBOARD
# --------------------------------------------------
elif section == "Part 5 - Interactive Dashboard":
    st.header("Part 5 - Interactive Web Application Dashboard")

    st.write("""
    This section allows the user to interact with the dataset dynamically using filters.
    The values, charts, and tables update based on selected country, industry, year, and regex pattern.
    """)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Layoffs", int(filtered_df["total_laid_off"].sum()))
    c2.metric("Total Companies", filtered_df["company"].nunique())
    c3.metric("Total Countries", filtered_df["country"].nunique())

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Top 10 Companies")
        top_companies = (
            filtered_df.groupby("company")["total_laid_off"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )
        fig, ax = plt.subplots(figsize=(16, 14))
        sns.barplot(x=top_companies.values, y=top_companies.index, ax=ax)
        st.pyplot(fig)

    with col2:
        st.subheader("Industry Share")
        industry_layoffs = (
            filtered_df.groupby("industry")["total_laid_off"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
        )
        fig, ax = plt.subplots()
        ax.pie(industry_layoffs, labels=industry_layoffs.index, autopct='%1.1f%%')
        st.pyplot(fig)
        st.write("Insight: A few industries dominate layoffs globally.")

    col3, col4 = st.columns(2)

    with col3:
        st.subheader("Layoffs by Country")
        country_layoffs = (
            filtered_df.groupby("country")["total_laid_off"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )
        fig, ax = plt.subplots(figsize=(8, 4))
        sns.barplot(x=country_layoffs.values, y=country_layoffs.index, ax=ax)
        st.pyplot(fig)

    with col4:
        st.subheader("Year-wise Layoffs")
        yearly_layoffs = (
            filtered_df.groupby("year")["total_laid_off"]
            .sum()
            .sort_index()
        )
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(yearly_layoffs.index, yearly_layoffs.values, marker="o")
        st.pyplot(fig)

    col5, col6 = st.columns(2)

    with col5:
        st.subheader("Monthly Trend")
        month_order = (
             filtered_df.groupby("month_name")["total_laid_off"]
             .sum()
        )
        
        fig, ax = plt.subplots()
        ax.plot(month_order.values, marker="o")
        ax.set_xticks(range(len(month_order.index)))
        ax.set_xticklabels(month_order.index, rotation=45)
        st.pyplot(fig)

    with col6:
        st.subheader("Stage-wise Layoffs")
        stage_layoffs = (
            filtered_df.groupby("stage")["total_laid_off"]
            .sum()
            .sort_values(ascending=False)
        )
        fig, ax = plt.subplots(figsize=(8, 4))
        sns.barplot(x=stage_layoffs.index, y=stage_layoffs.values, ax=ax)
        plt.xticks(rotation=45)
        st.pyplot(fig)

    st.subheader("Funds Raised vs Total Laid Off")
    scatter_df = filtered_df[
        filtered_df["funds_raised"].notna() &
        filtered_df["total_laid_off"].notna()
    ]
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.scatterplot(data=scatter_df, x="funds_raised", y="total_laid_off", ax=ax)
    st.pyplot(fig)

    st.subheader("Layoff Over Time")
    layoff_time = (
        filtered_df.groupby("date")["total_laid_off"]
        .sum()
        .sort_index()
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(layoff_time.index, layoff_time.values, marker="o")
    plt.xticks(rotation=45)
    st.pyplot(fig)

    st.subheader("Filtered Dataset Preview")
    st.dataframe(filtered_df, use_container_width=True)

    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv,
        file_name="filtered_layoffs_data.csv",
        mime="text/csv"
    )