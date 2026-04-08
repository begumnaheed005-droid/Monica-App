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

    # Missing before
    missing_before = df.isnull().sum()

    # ------------------------------
    # TEXT CLEANING (SAFE VERSION)
    # ------------------------------
    text_cols = ["company", "industry", "country", "stage", "location"]

    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str)
            df[col] = df[col].str.replace(r"\s+", " ", regex=True)
            df[col] = df[col].str.replace(
                r"[^A-Za-z0-9\s&\-/.,]",
                "",
                regex=True
            )
            df[col] = df[col].str.strip()
            df[col] = df[col].replace("nan", pd.NA)

    # ------------------------------
    # DATE CLEANING
    # ------------------------------
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    # ------------------------------
    # NUMERIC CLEANING
    # ------------------------------
    if "total_laid_off" in df.columns:
        df["total_laid_off"] = pd.to_numeric(
            df["total_laid_off"], errors="coerce"
        ).fillna(0)

    if "percentage_laid_off" in df.columns:
        df["percentage_laid_off"] = pd.to_numeric(
            df["percentage_laid_off"], errors="coerce"
        ).fillna(0)

    if "funds_raised" in df.columns:
        df["funds_raised"] = pd.to_numeric(
            df["funds_raised"], errors="coerce"
        )

    # ------------------------------
    # DROP IMPORTANT NULLS
    # ------------------------------
    required_cols = []

    if "company" in df.columns:
        required_cols.append("company")

    if "date" in df.columns:
        required_cols.append("date")

    if required_cols:
        df.dropna(subset=required_cols, inplace=True)

    # ------------------------------
    # FEATURE ENGINEERING
    # ------------------------------
    if "date" in df.columns:
        df["year"] = df["date"].dt.year
        df["month"] = df["date"].dt.month
        df["month_name"] = df["date"].dt.month_name()

    # ------------------------------
    # SAFE SOURCE DOMAIN EXTRACTION
    # ------------------------------
    if "source" in df.columns:

        def extract_domain(x):
            try:
                x = str(x)
                match = re.search(
                    r"https?://(?:www\.)?([^/]+)",
                    x
                )
                return match.group(1) if match else "Unknown"
            except:
                return "Unknown"

        df["source_domain"] = df["source"].apply(extract_domain)

    else:
        df["source_domain"] = "Unknown"

    # Missing after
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
        "Data Analysis",
        "Data Visualization",
        "Interactive Dashboard"
    ]
)

# --------------------------------------------------
# FILTERS
# --------------------------------------------------
st.sidebar.subheader("Filters")

country_options = sorted(
    clean_df["country"].dropna().unique()
)

selected_country = st.sidebar.multiselect(
    "Select Country",
    country_options,
    default=country_options
)

filtered_df = clean_df[
    clean_df["country"].isin(selected_country)
]

# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.title("Global Layoff Trends Analysis")

# --------------------------------------------------
# PROJECT OVERVIEW
# --------------------------------------------------
if section == "Project Overview":

    st.header("Project Summary")

    st.write(
        "This project analyzes global layoff trends using "
        "data analytics and visualization."
    )

# --------------------------------------------------
# DATA ANALYSIS
# --------------------------------------------------
elif section == "Data Analysis":

    st.header("Key Metrics")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Layoffs",
        int(filtered_df["total_laid_off"].sum())
    )

    col2.metric(
        "Companies",
        filtered_df["company"].nunique()
    )

    col3.metric(
        "Countries",
        filtered_df["country"].nunique()
    )

# --------------------------------------------------
# VISUALIZATION
# --------------------------------------------------
elif section == "Data Visualization":

    st.header("Top Companies")

    top_companies = (
        filtered_df.groupby("company")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots()

    sns.barplot(
        x=top_companies.values,
        y=top_companies.index,
        ax=ax
    )

    st.pyplot(fig)

# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------
elif section == "Interactive Dashboard":

    st.header("Interactive Dashboard")

    yearly = (
        filtered_df.groupby("year")["total_laid_off"]
        .sum()
    )

    fig, ax = plt.subplots()

    ax.plot(
        yearly.index,
        yearly.values,
        marker="o"
    )

    st.pyplot(fig)

    st.dataframe(filtered_df)
