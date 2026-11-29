import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ------------------------------------------------------------
# India Employer Intelligence Dashboard
# Streamlit + Pandas + Plotly
# ------------------------------------------------------------

st.set_page_config(
    page_title="India Employer Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#142B45"
BLUE = "#2878B5"
GREEN = "#21A179"
CORAL = "#E76F51"
BG = "#F4F6F9"

st.markdown(
    f"""
    <style>
      .stApp {{ background: {BG}; }}
      [data-testid="stSidebar"] {{ background: #ffffff; }}
      .block-container {{ padding-top: 1.5rem; padding-bottom: 2rem; }}
      h1, h2, h3 {{ color: {NAVY}; }}
      div[data-testid="stMetric"] {{
        background: white; border: 1px solid #e6eaf0;
        padding: 14px 16px; border-radius: 12px;
      }}
      .small-note {{ color: #667085; font-size: 0.86rem; }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("India Employer Intelligence")
st.caption("Interactive analysis of company ratings, workplace feedback, industry patterns and data quality")

# Expected field names from the prepared company reviews dataset.
CATEGORY_PAIRS = {
    "Company Culture": ("High_Company_Culture", "Critical_Company_Culture"),
    "Job Security": ("High_Job_Security", "Critical_Job_Security"),
    "Promotions & Appraisal": ("High_Promotions_Appraisal", "Critical_Promotions_Appraisal"),
    "Salary & Benefits": ("High_Salary_Benefits", "Critical_Salary_Benefits"),
    "Skill Development & Learning": ("High_Skill_Development_Learning", "Critical_Skill_Development_Learning"),
    "Work-Life Balance": ("High_Work_Life_Balance", "Critical_Work_Life_Balance"),
    "Work Satisfaction": ("High_Work_Satisfaction", "Critical_Work_Satisfaction"),
}

def load_data(uploaded_file):
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        # Try common encodings and delimiters.
        raw = uploaded_file.getvalue()
        for enc in ("utf-8", "utf-8-sig", "cp1252", "latin1"):
            try:
                return pd.read_csv(io.BytesIO(raw), encoding=enc)
            except UnicodeDecodeError:
                continue
        return pd.read_csv(io.BytesIO(raw), encoding="latin1")
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded_file)
    raise ValueError("Please upload a CSV or Excel file.")

def first_existing(df, candidates):
    return next((c for c in candidates if c in df.columns), None)

def numeric_series(df, col):
    if col and col in df.columns:
        return pd.to_numeric(df[col], errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")

def safe_mean(series):
    s = pd.to_numeric(series, errors="coerce").dropna()
    return float(s.mean()) if not s.empty else np.nan

def fmt_num(value, decimals=0):
    if pd.isna(value):
        return "—"
    return f"{value:,.{decimals}f}"

def add_filters(df):
    st.sidebar.header("Dashboard filters")

    industry_col = first_existing(df, ["Industry_Clean", "Industry"])
    location_col = first_existing(df, ["Primary_Location", "Location"])
    rating_band_col = first_existing(df, ["Rating_Band"])
    review_band_col = first_existing(df, ["Review_Volume_Band"])
    location_scale_col = first_existing(df, ["Location_Scale"])
    quality_col = first_existing(df, ["Data Quality Segment", "Data_Quality_Segment"])

    filtered = df.copy()

    def apply_multiselect(col, label):
        nonlocal filtered
        if col:
            vals = sorted(filtered[col].dropna().astype(str).unique().tolist())
            chosen = st.sidebar.multiselect(label, vals, default=[])
            if chosen:
                filtered = filtered[filtered[col].astype(str).isin(chosen)]

    apply_multiselect(industry_col, "Industry")
    apply_multiselect(location_col, "Primary location")
    apply_multiselect(rating_band_col, "Rating band")
    apply_multiselect(review_band_col, "Review volume band")
    apply_multiselect(location_scale_col, "Location scale")
    apply_multiselect(quality_col, "Data quality segment")

    st.sidebar.caption(f"{len(filtered):,} of {len(df):,} records selected")
    return filtered

def make_bar(data, x, y, title, color=None, horizontal=False, labels=None):
    if data.empty:
        st.info("No data available for the selected filters.")
        return
    if horizontal:
        fig = px.bar(
            data, x=x, y=y, title=title, color=color, orientation="h",
            labels=labels, color_discrete_sequence=[BLUE]
        )
    else:
        fig = px.bar(
            data, x=x, y=y, title=title, color=color,
            labels=labels, color_discrete_sequence=[BLUE]
        )
    fig.update_layout(
        template="plotly_white", height=390,
        margin=dict(l=15, r=15, t=60, b=25),
        title_font_color=NAVY, legend_title_text=""
    )
    st.plotly_chart(fig, use_container_width=True)

# Data upload
with st.sidebar:
    st.header("Data")
    uploaded = st.file_uploader("Upload cleaned company dataset", type=["csv", "xlsx", "xls"])
    st.caption("Your file is processed in this Streamlit session.")

if uploaded is None:
    st.info("Upload your cleaned company reviews CSV or Excel file in the left sidebar to start.")
    st.markdown(
        """
        **Expected dataset:** approximately 9,565 company records and 60 analytical attributes.

        Recommended fields include `Company Name`, `Ratings`, `Reviews`, `Industry_Clean`,
        `Primary_Location`, `Rating_Band`, `Review_Volume_Band`, and the high/critical
        workplace category fields.
        """
    )
    st.stop()

try:
    df = load_data(uploaded)
except Exception as exc:
    st.error(f"Could not read the uploaded file: {exc}")
    st.stop()

if df.empty:
    st.error("The uploaded dataset contains no rows.")
    st.stop()

# Normalize key numeric fields without changing source columns.
for col in [
    "Ratings", "Reviews", "Salaries", "Interviews", "Jobs", "Benefits", "Photos",
    "Data_Completeness_Percent", "Analytical_Field_Completeness_Percent",
    "High_Category_Count", "Critical_Category_Count",
]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

company_col = first_existing(df, ["Company Name", "Company_Name"])
rating_col = first_existing(df, ["Ratings", "Rating"])
industry_col = first_existing(df, ["Industry_Clean", "Industry"])
location_col = first_existing(df, ["Primary_Location", "Location"])
reviews_col = first_existing(df, ["Reviews"])
salaries_col = first_existing(df, ["Salaries"])
rating_band_col = first_existing(df, ["Rating_Band"])
review_band_col = first_existing(df, ["Review_Volume_Band"])
completeness_col = first_existing(df, ["Data_Completeness_Percent", "Analytical_Field_Completeness_Percent"])

filtered = add_filters(df)

# Navigation
page = st.sidebar.radio(
    "Explore dashboard",
    [
        "Executive Overview",
        "Workplace Intelligence",
        "Industry & Location",
        "Company Intelligence",
    ],
)

st.caption(f"Showing {len(filtered):,} records after filters")

# ----------------------------- PAGE 1 -----------------------------
if page == "Executive Overview":
    st.header("Executive Overview")

    total_companies = (
        filtered[company_col].nunique(dropna=True)
        if company_col else len(filtered)
    )
    avg_rating = safe_mean(filtered[rating_col]) if rating_col else np.nan
    avg_reviews = safe_mean(filtered[reviews_col]) if reviews_col else np.nan
    avg_salary_records = safe_mean(filtered[salaries_col]) if salaries_col else np.nan
    avg_completeness = safe_mean(filtered[completeness_col]) if completeness_col else np.nan

    if rating_col:
        rated_4plus = (
            filtered.loc[numeric_series(filtered, rating_col) >= 4, company_col].nunique()
            if company_col else int((numeric_series(filtered, rating_col) >= 4).sum())
        )
    elif rating_band_col:
        rated_4plus = (
            filtered.loc[filtered[rating_band_col].astype(str).str.contains(r"4\+", regex=True, na=False), company_col].nunique()
            if company_col else int(filtered[rating_band_col].astype(str).str.contains(r"4\+", regex=True, na=False).sum())
        )
    else:
        rated_4plus = np.nan

    c1, c2, c3 = st.columns(3)
    c1.metric("Total companies", fmt_num(total_companies))
    c2.metric("Average company rating", fmt_num(avg_rating, 2))
    c3.metric("Average reviews per company", fmt_num(avg_reviews, 0))

    c4, c5, c6 = st.columns(3)
    c4.metric("Average salary records", fmt_num(avg_salary_records, 0))
    c5.metric("Companies rated 4+", fmt_num(rated_4plus, 0))
    c6.metric("Average data completeness", f"{avg_completeness:.1f}%" if pd.notna(avg_completeness) else "—")

    st.markdown("---")
    left, right = st.columns(2)

    with left:
        if rating_band_col and company_col:
            counts = (
                filtered.dropna(subset=[rating_band_col])
                .groupby(rating_band_col)[company_col].nunique()
                .reset_index(name="Companies")
                .sort_values("Companies", ascending=False)
            )
            make_bar(counts, rating_band_col, "Companies", "Company distribution by rating band")
        elif rating_col:
            tmp = filtered[[rating_col]].dropna().copy()
            tmp["Rating"] = tmp[rating_col].round(1)
            counts = tmp.groupby("Rating").size().reset_index(name="Companies")
            make_bar(counts, "Rating", "Companies", "Company rating distribution")

    with right:
        if industry_col and rating_col:
            ind = (
                filtered.dropna(subset=[industry_col, rating_col])
                .groupby(industry_col)
                .agg(Avg_Rating=(rating_col, "mean"), Company_Count=(company_col, "nunique") if company_col else (rating_col, "size"))
                .reset_index()
                .query("Company_Count >= 5")
                .sort_values("Avg_Rating", ascending=False)
                .head(12)
            )
            make_bar(ind, "Avg_Rating", industry_col, "Top industries by average rating", horizontal=True)
            st.caption("Industries with fewer than five companies are omitted from this chart to reduce small-sample noise.")
        elif rating_col:
            st.info("Industry and rating fields are needed for industry benchmarking.")

    if company_col and rating_col:
        st.subheader("Highest-rated companies")
        top = filtered.dropna(subset=[company_col, rating_col]).copy()
        top[rating_col] = pd.to_numeric(top[rating_col], errors="coerce")
        agg = top.groupby(company_col).agg(
            Average_Rating=(rating_col, "mean"),
            Reviews=(reviews_col, "sum") if reviews_col else (rating_col, "size"),
        ).reset_index()
        agg = agg[agg["Reviews"] > 0].sort_values(["Average_Rating", "Reviews"], ascending=False).head(10)
        st.dataframe(agg, use_container_width=True, hide_index=True)

# ----------------------------- PAGE 2 -----------------------------
elif page == "Workplace Intelligence":
    st.header("Workplace Intelligence")
    st.caption(
        "Explores the dataset's recorded high and critical workplace-category values. "
        "These values should not be interpreted as employee percentages unless the source defines them that way."
    )

    available_pairs = {
        label: pair for label, pair in CATEGORY_PAIRS.items()
        if pair[0] in filtered.columns or pair[1] in filtered.columns
    }

    if available_pairs:
        rows = []
        for label, (high_col, critical_col) in available_pairs.items():
            high_total = numeric_series(filtered, high_col).sum(min_count=1) if high_col in filtered.columns else np.nan
            critical_total = numeric_series(filtered, critical_col).sum(min_count=1) if critical_col in filtered.columns else np.nan
            rows.append({
                "Workplace category": label,
                "Recorded high values": high_total,
                "Recorded critical values": critical_total,
            })
        cat_df = pd.DataFrame(rows)
        st.subheader("High vs. critical workplace feedback")
        long_df = cat_df.melt(
            id_vars="Workplace category",
            value_vars=["Recorded high values", "Recorded critical values"],
            var_name="Feedback type", value_name="Recorded value"
        )
        fig = px.bar(
            long_df, x="Workplace category", y="Recorded value", color="Feedback type",
            barmode="group", color_discrete_map={
                "Recorded high values": GREEN, "Recorded critical values": CORAL
            }
        )
        fig.update_layout(template="plotly_white", height=470, xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Category detail")
        st.dataframe(cat_df, use_container_width=True, hide_index=True)

        if "High_Category_Count" in filtered.columns and "Critical_Category_Count" in filtered.columns:
            c1, c2 = st.columns(2)
            c1.metric("Average high-category count", fmt_num(safe_mean(filtered["High_Category_Count"]), 2))
            c2.metric("Average critical-category count", fmt_num(safe_mean(filtered["Critical_Category_Count"]), 2))
    else:
        st.warning("No recognized High_/Critical_ workplace category columns were found.")

# ----------------------------- PAGE 3 -----------------------------
elif page == "Industry & Location":
    st.header("Industry & Location Benchmarking")

    left, right = st.columns(2)
    with left:
        if industry_col and rating_col:
            ind = (
                filtered.dropna(subset=[industry_col, rating_col])
                .groupby(industry_col)
                .agg(
                    Average_Rating=(rating_col, "mean"),
                    Companies=(company_col, "nunique") if company_col else (rating_col, "size"),
                )
                .reset_index()
                .query("Companies >= 5")
                .sort_values("Average_Rating", ascending=False)
                .head(15)
            )
            make_bar(ind, "Average_Rating", industry_col, "Average rating by industry (top 15)", horizontal=True)
        else:
            st.info("Industry and rating columns are required for this view.")

    with right:
        if location_col and company_col:
            loc = (
                filtered.dropna(subset=[location_col])
                .groupby(location_col)[company_col].nunique()
                .reset_index(name="Companies")
                .sort_values("Companies", ascending=False)
                .head(15)
            )
            make_bar(loc, "Companies", location_col, "Top primary locations by company count", horizontal=True)
        else:
            st.info("Company and location columns are required for this view.")

    st.subheader("Industry profile")
    if industry_col:
        group_fields = [industry_col]
        agg_dict = {}
        if company_col:
            agg_dict["Companies"] = (company_col, "nunique")
        if rating_col:
            agg_dict["Average rating"] = (rating_col, "mean")
        if reviews_col:
            agg_dict["Total reviews"] = (reviews_col, "sum")
        if agg_dict:
            summary = filtered.dropna(subset=[industry_col]).groupby(industry_col).agg(**agg_dict).reset_index()
            st.dataframe(summary.sort_values("Companies", ascending=False) if "Companies" in summary else summary,
                         use_container_width=True, hide_index=True)

    if "Location_Scale" in filtered.columns and rating_col:
        scale = filtered.dropna(subset=["Location_Scale", rating_col]).groupby("Location_Scale").agg(
            Average_Rating=(rating_col, "mean"),
            Companies=(company_col, "nunique") if company_col else (rating_col, "size"),
        ).reset_index()
        make_bar(scale, "Location_Scale", "Average_Rating", "Average rating by location scale")

# ----------------------------- PAGE 4 -----------------------------
elif page == "Company Intelligence":
    st.header("Company Intelligence & Data Quality")

    if company_col:
        names = sorted(filtered[company_col].dropna().astype(str).unique().tolist())
        selected_company = st.selectbox("Select a company", [""] + names)
        if selected_company:
            company_rows = filtered[filtered[company_col].astype(str) == selected_company]
            st.subheader(selected_company)
            metrics = []
            for label, col in [
                ("Rating", rating_col), ("Reviews", reviews_col), ("Salary records", salaries_col),
                ("Interviews", "Interviews"), ("Jobs", "Jobs"), ("Benefits", "Benefits"),
                ("Photos", "Photos"), ("Data completeness", completeness_col),
            ]:
                if col and col in company_rows.columns:
                    val = safe_mean(company_rows[col])
                    metrics.append((label, val))
            cols = st.columns(min(4, max(1, len(metrics))))
            for i, (label, value) in enumerate(metrics):
                display = f"{value:.1f}%" if label == "Data completeness" and pd.notna(value) else fmt_num(value, 2 if label == "Rating" else 0)
                cols[i % len(cols)].metric(label, display)
            st.dataframe(company_rows, use_container_width=True, hide_index=True)

        st.subheader("Company comparison")
        compare = st.multiselect("Choose companies to compare", names, max_selections=8)
        if compare:
            subset = filtered[filtered[company_col].astype(str).isin(compare)]
            agg_dict = {}
            if rating_col:
                agg_dict["Average rating"] = (rating_col, "mean")
            if reviews_col:
                agg_dict["Reviews"] = (reviews_col, "sum")
            if completeness_col:
                agg_dict["Data completeness"] = (completeness_col, "mean")
            if agg_dict:
                comparison = subset.groupby(company_col).agg(**agg_dict).reset_index()
                st.dataframe(comparison, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Data quality overview")

    if completeness_col:
        comp = numeric_series(filtered, completeness_col).dropna()
        if not comp.empty:
            fig = px.histogram(comp, nbins=20, title="Distribution of data completeness")
            fig.update_layout(template="plotly_white", height=350, xaxis_title="Data completeness", yaxis_title="Company records")
            st.plotly_chart(fig, use_container_width=True)
            st.metric("Average data completeness", f"{comp.mean():.1f}%")
    else:
        st.info("No data completeness percentage field was found.")

    if "Missing_Field_Count" in filtered.columns:
        miss = numeric_series(filtered, "Missing_Field_Count").dropna()
        if not miss.empty:
            fig = px.histogram(miss, nbins=15, title="Distribution of missing field counts")
            fig.update_layout(template="plotly_white", height=330, xaxis_title="Missing fields per record", yaxis_title="Company records")
            st.plotly_chart(fig, use_container_width=True)

# Footer / data caveat
st.markdown("---")
st.markdown(
    '<p class="small-note">Analytical note: company ratings and review volumes describe the supplied dataset. '
    'They do not establish causation or represent a verified employee-wide survey. '
    'Check the original source, collection date and field definitions before drawing conclusions.</p>',
    unsafe_allow_html=True,
)

# Download filtered data
csv = filtered.to_csv(index=False).encode("utf-8-sig")
st.sidebar.download_button(
    "Download filtered data",
    data=csv,
    file_name="employer_intelligence_filtered.csv",
    mime="text/csv",
)
