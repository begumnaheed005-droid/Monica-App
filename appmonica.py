
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re

st.set_page_config(
    page_title="Global Layoff Trends Analysis - Group 6",
    layout="wide"
)

sns.set_style("whitegrid")

@st.cache_data
def load_data():
    df = pd.read_csv("layoff.csv")
    return df

raw_df = load_data()


@st.cache_data
def clean_data(df):
    df = df.copy()

    original_rows = len(df)
    original_duplicates = df.duplicated().sum()

    df.drop_duplicates(inplace=True)

    missing_before = df.isnull().sum()

    # FIXED TEXT CLEANING
    text_cols = ["company", "industry", "country", "stage", "location"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str)
            df[col] = df[col].str.replace(r"\s+", " ", regex=True)
            df[col] = df[col].str.replace(r"[^A-Za-z0-9\s&\-/.,]", "", regex=True)
            df[col] = df[col].str.strip()
            df[col] = df[col].replace("nan", pd.NA)

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    if "total_laid_off" in df.columns:
        df["total_laid_off"] = pd.to_numeric(df["total_laid_off"], errors="coerce").fillna(0)

    if "percentage_laid_off" in df.columns:
        df["percentage_laid_off"] = pd.to_numeric(df["percentage_laid_off"], errors="coerce").fillna(0)

    if "funds_raised" in df.columns:
        df["funds_raised"] = pd.to_numeric(df["funds_raised"], errors="coerce")

    if "company" in df.columns and "date" in df.columns:
        df.dropna(subset=["company", "date"], inplace=True)

    if "date" in df.columns:
        df["year"] = df["date"].dt.year
        df["month"] = df["date"].dt.month
        df["month_name"] = df["date"].dt.month_name()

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

st.title("Global Layoff Trends Analysis - Group 6")

st.write("App successfully deployed!")
