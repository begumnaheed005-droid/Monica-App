elif section == "Data Visualization":

    st.header("Data Visualization")

    # -------------------------
    # Top Companies
    # -------------------------
    st.subheader("Top 10 Companies by Layoffs")

    top_companies = (
        filtered_df.groupby("company")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(10,5))
    sns.barplot(x=top_companies.values, y=top_companies.index, ax=ax)
    st.pyplot(fig)

    # -------------------------
    # Top Industries
    # -------------------------
    st.subheader("Top Industries by Layoffs")

    top_industries = (
        filtered_df.groupby("industry")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(10,5))
    sns.barplot(x=top_industries.values, y=top_industries.index, ax=ax)
    st.pyplot(fig)

    # -------------------------
    # Countries
    # -------------------------
    st.subheader("Top Countries by Layoffs")

    top_countries = (
        filtered_df.groupby("country")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(10,5))
    sns.barplot(x=top_countries.values, y=top_countries.index, ax=ax)
    st.pyplot(fig)

    # -------------------------
    # Year Trend
    # -------------------------
    st.subheader("Layoffs Over Time")

    yearly = (
        filtered_df.groupby("year")["total_laid_off"]
        .sum()
    )

    fig, ax = plt.subplots(figsize=(10,5))
    ax.plot(yearly.index, yearly.values, marker="o")
    st.pyplot(fig)

    # -------------------------
    # Stage Analysis
    # -------------------------
    st.subheader("Stage-wise Layoffs")

    stage = (
        filtered_df.groupby("stage")["total_laid_off"]
        .sum()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots(figsize=(10,5))
    sns.barplot(x=stage.values, y=stage.index, ax=ax)
    st.pyplot(fig)

    # -------------------------
    # Histogram
    # -------------------------
    st.subheader("Distribution of Layoffs")

    fig, ax = plt.subplots()
    ax.hist(filtered_df["total_laid_off"], bins=30)
    st.pyplot(fig)

    # -------------------------
    # Scatter Plot
    # -------------------------
    st.subheader("Funds Raised vs Layoffs")

    scatter_df = filtered_df.dropna(subset=["funds_raised"])

    fig, ax = plt.subplots(figsize=(10,5))
    sns.scatterplot(
        data=scatter_df,
        x="funds_raised",
        y="total_laid_off",
        ax=ax
    )

    st.pyplot(fig)
