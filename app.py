from __future__ import annotations

import io
import json
import os
import re
import urllib.error
import urllib.request
from datetime import date

import pandas as pd
import streamlit as st


st.set_page_config(page_title="VisionBI · AI Data Analyst", page_icon="◈", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --bg:#0B1220; --panel:#141F38; --panel2:#101A30; --line:#223154; --text:#E7ECF7; --muted:#8B9AC0; --teal:#56E8CC; --amber:#F5B942; --violet:#A78BFA; --rose:#FB7185; }
html,body,[class*="css"] { font-family:'Inter',sans-serif; }
.stApp { background:var(--bg); color:var(--text); }
header[data-testid="stHeader"] { background:var(--bg); }
#MainMenu, footer { visibility:hidden; }
[data-testid="stSidebar"] { background:#101827; border-right:1px solid var(--line); }
[data-testid="stSidebar"] * { color:#dce5eb; }
[data-testid="stSidebar"] [role="radiogroup"] label { border:1px solid transparent; border-radius:8px; padding:7px 9px; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background:#182647; border-color:var(--line); color:var(--teal); }
.brand { display:flex; align-items:center; gap:10px; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:17px; color:var(--text); }
.brand-mark { color:#0B1220; background:linear-gradient(135deg,var(--teal),var(--violet)); width:30px; height:30px; border-radius:8px; display:grid; place-items:center; font-size:16px; }
.subbrand { color:var(--muted); font:10.5px 'JetBrains Mono',monospace; letter-spacing:.04em; margin:5px 0 0 40px; }
.vb-topbar { display:flex; align-items:center; justify-content:space-between; border:1px solid var(--line); background:var(--panel2); border-radius:12px; padding:12px 16px; margin:2px 0 10px; }
.vb-topbar-title { font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:18px; }
.vb-topbar-meta { color:var(--muted); font:11px 'JetBrains Mono',monospace; }
.vb-ticker { display:flex; align-items:center; gap:10px; border:1px solid var(--line); background:var(--panel2); border-radius:10px; padding:8px 12px; margin:0 0 14px; font:12.5px 'JetBrains Mono',monospace; color:var(--teal); }
.vb-ticker-dot { width:7px;height:7px;background:var(--teal);border-radius:50%;box-shadow:0 0 9px var(--teal); }
.vb-ticker-text { color:var(--text); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.hero { padding:25px 0 13px; }
.eyebrow { color:var(--teal); text-transform:uppercase; letter-spacing:2px; font:11px 'JetBrains Mono',monospace; }
.hero h1 { color:var(--text); font-family:'Space Grotesk',sans-serif; font-size:clamp(32px,4vw,46px); letter-spacing:-2px; line-height:1.08; margin:10px 0 8px; }
.hero p { max-width:720px; color:var(--muted); line-height:1.6; font-size:14px; }
.dataset-bar { display:none; }
.section-head { color:var(--text); font-family:'Space Grotesk',sans-serif; font-size:15px; font-weight:600; margin:5px 0 3px; }
.section-caption { color:var(--muted); font-size:11.5px; margin:0 0 14px; }
.stButton button,.stDownloadButton button { border-radius:8px; border:1px solid var(--line); background:var(--panel); color:var(--text); }
.stButton button[kind="primary"], .stButton button[kind="primaryFormSubmit"] { background:linear-gradient(135deg,var(--teal),#33C9AD); color:#06251F; border:none; font-weight:600; }
div[data-testid="stMetric"] { border:1px solid var(--line); background:var(--panel); border-radius:12px; padding:14px 16px; }
div[data-testid="stMetricLabel"], div[data-testid="stMetricLabel"] p { color:var(--muted) !important; font-size:11.5px; }
div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] div { color:var(--text) !important; font:500 22px 'JetBrains Mono',monospace; }
div[data-testid="stMetricDelta"], div[data-testid="stMetricDelta"] div { color:var(--teal) !important; }
.metric-card { border:1px solid var(--line); background:var(--panel); border-radius:12px; padding:14px 16px; min-height:87px; }
.metric-label { color:var(--muted); font-size:11.5px; margin-bottom:8px; }
.metric-value { color:var(--text); font:500 22px 'JetBrains Mono',monospace; line-height:1.2; }
[data-testid="stVerticalBlockBorderWrapper"] { border-color:var(--line) !important; }
.insight { border:1px solid var(--line); background:var(--panel); border-radius:12px; padding:14px 16px; margin:7px 0; color:var(--text); font-size:13px; line-height:1.55; }
.insight b { color:var(--teal); }
.tag { display:inline-block; border:1px solid var(--line); background:var(--panel2); color:var(--muted); font:10px 'JetBrains Mono',monospace; border-radius:5px; padding:3px 7px; margin:2px 4px 2px 0; }
.footer { border-top:1px solid var(--line); margin-top:28px; padding-top:13px; color:#657987; font:10px 'JetBrains Mono',monospace; }
[data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid var(--line); border-radius:10px; overflow:hidden; }
</style>
""", unsafe_allow_html=True)


BUSINESS_RULES = [
    (r"salary|wage|compensation", "Employee salary"),
    (r"revenue|sales", "Sales revenue"),
    (r"profit|margin", "Profitability metric"),
    (r"region|state|country|city|territory", "Geographic dimension"),
    (r"order.?date|transaction.?date|hire.?date|date", "Time dimension"),
    (r"customer|client", "Customer attribute"),
    (r"employee|staff", "Workforce attribute"),
    (r"product|sku|category", "Product dimension"),
    (r"quantity|units|qty", "Volume metric"),
    (r"(^id$|_id$|id$)", "Identifier"),
]
PALETTE = ["#56e8cc", "#f5b942", "#a78bfa", "#fb7185", "#60a5fa", "#34d399"]


def sample_retail() -> pd.DataFrame:
    import random
    rng = random.Random(28)
    regions = ["North", "South", "East", "West"]
    categories = ["Electronics", "Apparel", "Home Goods", "Grocery", "Sports"]
    rows = []
    for month in range(1, 13):
        for _ in range(18):
            category = rng.choice(categories)
            sales = round((200 + rng.random() * 800) * (1 + .2 * (month >= 10)) * (1 + month * .012), 2)
            rows.append({
                "OrderDate": date(2025, month, rng.randint(1, 27)).isoformat(),
                "Region": rng.choice(regions), "Category": category,
                "Product": f"{category[:3].upper()}-{rng.randint(100, 149)}",
                "CustomerID": f"CUST-{rng.randint(1000, 1299)}", "Sales": sales,
                "Profit": round(sales * (.12 + rng.random() * .18), 2),
                "Units": max(1, round(sales / (30 + rng.random() * 40))),
            })
    return pd.DataFrame(rows)


def read_dataset(upload) -> pd.DataFrame:
    suffix = upload.name.lower().rsplit(".", 1)[-1]
    payload = io.BytesIO(upload.getvalue())
    if suffix in {"xlsx", "xls"}:
        frame = pd.read_excel(payload)
    elif suffix == "tsv":
        frame = pd.read_csv(payload, sep="\t")
    else:
        frame = pd.read_csv(payload, sep=None, engine="python")
    return clean_frame(frame)


def clean_frame(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy().dropna(axis=0, how="all").dropna(axis=1, how="all")
    names, seen = [], {}
    for index, original in enumerate(frame.columns):
        name = str(original).strip() or f"Column {index + 1}"
        seen[name] = seen.get(name, 0) + 1
        names.append(name if seen[name] == 1 else f"{name}_{seen[name]}")
    frame.columns = names
    for name in frame.select_dtypes(include="object").columns:
        frame[name] = frame[name].astype("string").str.strip().replace("", pd.NA)
    return frame.reset_index(drop=True)


def profile_frame(frame: pd.DataFrame):
    converted = frame.copy()
    profile = []
    for col in converted.columns:
        series = converted[col]
        nonmissing = series.dropna()
        unique = int(series.nunique(dropna=True))
        lower = col.lower()
        id_like = bool(re.search(r"(^id$|_id$|id$)", lower)) and unique >= max(1, int(len(nonmissing) * .95))
        numeric = pd.to_numeric(series, errors="coerce")
        date_values = pd.to_datetime(series, errors="coerce")
        if id_like:
            dtype = "id"
        elif len(nonmissing) and re.search(r"date|time|month|year", lower) and date_values.notna().mean() >= .5:
            dtype = "date"
            converted[col] = date_values
        elif len(nonmissing) and numeric.notna().sum() / len(nonmissing) >= .85:
            dtype = "numeric"
            converted[col] = numeric
        elif len(nonmissing) and date_values.notna().sum() / len(nonmissing) > .85 and unique > 5:
            dtype = "date"
            converted[col] = date_values
        elif pd.api.types.is_bool_dtype(series):
            dtype = "categorical"
        else:
            dtype = "categorical" if len(nonmissing) else "empty"
        business = next((label for pattern, label in BUSINESS_RULES if re.search(pattern, col, re.I)), None)
        if not business:
            business = {"id": "Identifier", "date": "Time dimension", "numeric": "Numeric measure", "categorical": "Categorical attribute", "empty": "Empty column"}[dtype]
        missing = int(series.isna().sum())
        profile.append({"Column": col, "Type": dtype.title(), "Business meaning": business,
                        "Missing": missing, "Missing %": round(missing / max(1, len(frame)) * 100, 1), "Unique": unique})
    duplicates = int(converted.duplicated().sum())
    cells = max(1, len(converted) * max(1, len(converted.columns)))
    missing_ratio = int(converted.isna().sum().sum()) / cells
    quality = round(max(0, min(100, (1 - missing_ratio) * .7 + (1 - duplicates / max(1, len(converted))) * .3)) * 100)
    return converted, pd.DataFrame(profile), duplicates, quality


def fmt(value, column=""):
    if pd.isna(value):
        return "—"
    value = float(value)
    if re.search(r"revenue|sales|profit|price|cost|amount|salary|income", column, re.I):
        if abs(value) >= 1_000_000: return f"${value / 1_000_000:,.1f}M"
        if abs(value) >= 1_000: return f"${value / 1_000:,.1f}K"
        return f"${value:,.0f}"
    if abs(value) >= 1_000_000: return f"{value / 1_000_000:,.1f}M"
    if abs(value) >= 1_000: return f"{value / 1_000:,.1f}K"
    return f"{value:,.1f}" if value % 1 else f"{value:,.0f}"


def insight_bullets(frame, profile, numeric_cols, categorical_cols, date_cols):
    lines = []
    if len(frame):
        lines.append(f"The dataset contains **{len(frame):,} records** across **{len(frame.columns)} fields**, with a data quality score of **{st.session_state.quality}/100**.")
    if numeric_cols:
        col = numeric_cols[0]
        values = frame[col].dropna()
        if len(values):
            lines.append(f"**{col}** totals **{fmt(values.sum(), col)}**; the average per record is **{fmt(values.mean(), col)}**.")
            lines.append(f"The highest **{col}** value is **{fmt(values.max(), col)}** and the lowest is **{fmt(values.min(), col)}**.")
    if categorical_cols:
        col = categorical_cols[0]
        counts = frame[col].astype("string").fillna("Unknown").value_counts()
        if len(counts): lines.append(f"**{counts.index[0]}** is the most common **{col}** value ({counts.iloc[0]:,} records, {counts.iloc[0] / max(1, len(frame)):.0%}).")
    missing = int(frame.isna().sum().sum())
    if missing: lines.append(f"There are **{missing:,} missing cells**. Review the data quality tab to locate the fields that need attention.")
    else: lines.append("There are **no missing cells** in the loaded dataset.")
    if date_cols and numeric_cols:
        col = date_cols[0]
        trend = frame.assign(_period=frame[col].dt.to_period("M").dt.to_timestamp()).groupby("_period")[numeric_cols[0]].sum().dropna()
        if len(trend) >= 2:
            pct = (trend.iloc[-1] - trend.iloc[0]) / abs(trend.iloc[0]) * 100 if trend.iloc[0] else 0
            lines.append(f"Monthly **{numeric_cols[0]}** changed **{pct:+.1f}%** from the first to the last period.")
    return lines[:5]


def answer_question(question, frame, numeric_cols, categorical_cols):
    q = question.lower()
    requested = next((c for c in frame.columns if c.lower() in q), None)
    if any(word in q for word in ("how many rows", "how many records", "row count", "record count", "number of rows")):
        return f"There are **{len(frame):,} records** and **{len(frame.columns)} columns**."
    col = requested or (numeric_cols[0] if numeric_cols else None)
    if col and col in numeric_cols:
        series = frame[col].dropna()
        if any(word in q for word in ("average", "mean", "avg")):
            return f"Average **{col}**: **{fmt(series.mean(), col)}**."
        if any(word in q for word in ("highest", "maximum", "max", "largest")):
            return f"Highest **{col}**: **{fmt(series.max(), col)}**."
        if any(word in q for word in ("lowest", "minimum", "min", "smallest")):
            return f"Lowest **{col}**: **{fmt(series.min(), col)}**."
        return f"Total **{col}**: **{fmt(series.sum(), col)}** across {len(series):,} non-empty values."
    cat = requested if requested in categorical_cols else (categorical_cols[0] if categorical_cols else None)
    if cat:
        top = frame[cat].astype("string").fillna("Unknown").value_counts().head(5)
        return f"Top values for **{cat}**: " + ", ".join(f"{name} ({count:,})" for name, count in top.items()) + "."
    return "I can summarize row counts, numeric totals/averages/minimums/maximums, and top category values. Try asking about one of those."


def call_claude(prompt: str):
    key = anthropic_key()
    if not key:
        return None, "Add ANTHROPIC_API_KEY to the environment or Streamlit secrets to enable optional Claude-powered insights."
    body = json.dumps({"model": os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-6"), "max_tokens": 700,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    request = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, method="POST",
                                     headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            payload = json.loads(response.read().decode())
        return "\n".join(item.get("text", "") for item in payload.get("content", [])), None
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        return None, f"The AI request did not complete: {exc}"


def has_api_key():
    return bool(anthropic_key())


def anthropic_key():
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if key:
        return key
    try:
        key = st.secrets.get("ANTHROPIC_API_KEY", "")
    except Exception:
        key = ""
    if key:
        return key
    # Reuse the React app's existing Vite key only when AI is explicitly requested.
    try:
        for line in open(".env", encoding="utf-8"):
            if line.strip().startswith("VITE_ANTHROPIC_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return ""


def save_frame(frame, source_name):
    profiled, profile, duplicates, quality = profile_frame(clean_frame(frame))
    st.session_state.data = profiled
    st.session_state.profile = profile
    st.session_state.duplicates = duplicates
    st.session_state.quality = quality
    st.session_state.source_name = source_name
    st.session_state.ai_insight = None
    st.session_state.chat_history = []


if "data" not in st.session_state:
    st.session_state.data = None
    st.session_state.ai_insight = None
    st.session_state.chat_history = []

with st.sidebar:
    st.markdown('<div class="brand"><span class="brand-mark">◈</span> VisionBI</div><div class="subbrand">AI DATA ANALYST</div>', unsafe_allow_html=True)
    st.divider()
    st.markdown("**Load your data**")
    uploaded = st.file_uploader("Upload CSV, TSV, XLSX or XLS", type=["csv", "tsv", "txt", "xlsx", "xls"], label_visibility="collapsed")
    if uploaded is not None and st.session_state.get("last_upload") != (uploaded.name, uploaded.size):
        try:
            save_frame(read_dataset(uploaded), uploaded.name)
            st.session_state.last_upload = (uploaded.name, uploaded.size)
            st.success(f"Loaded {uploaded.name}")
        except Exception as exc:
            st.error(f"Could not read this file: {exc}")
    if st.button("✦  Try sample retail dataset", use_container_width=True):
        save_frame(sample_retail(), "Sample Retail Dataset")
    st.divider()
    if st.session_state.data is not None:
        st.markdown("**Workspace**")
        page = st.radio("Workspace view", ["Overview", "Data explorer", "Data quality", "Ask VisionBI"], label_visibility="collapsed")
        st.caption("Your data stays in this local Streamlit session. AI analysis is optional and sends a small sample to Anthropic only when you request it.")
    else:
        page = "Overview"
        st.caption("Upload a dataset or open the sample to build your dashboard.")

if st.session_state.data is None:
    st.markdown('<div class="hero"><div class="eyebrow">AUTOMATED BUSINESS INTELLIGENCE</div><h1>From raw data to<br>clear decisions.</h1><p>Upload a spreadsheet and VisionBI will profile its structure, calculate useful KPIs, find patterns, and assemble an interactive analytics workspace.</p></div>', unsafe_allow_html=True)
    col1, col2 = st.columns([1.4, 1], gap="large")
    with col1:
        st.markdown('<div class="section-head">Start with any dataset</div><div class="section-caption">CSV · TSV · Excel (.xlsx / .xls) · drag and drop in the sidebar</div>', unsafe_allow_html=True)
        st.markdown('<div class="insight"><b>What VisionBI does</b><br>Detects dates, identifiers, measures, and categories; checks missing and duplicate data; then suggests charts and highlights patterns.</div>', unsafe_allow_html=True)
        if st.button("Load sample retail data", type="primary"):
            save_frame(sample_retail(), "Sample Retail Dataset")
            st.rerun()
    with col2:
        st.markdown('<div class="section-head">Your workflow</div>', unsafe_allow_html=True)
        for n, label, detail in [("01", "Upload", "Choose a spreadsheet or use the sample dataset."), ("02", "Understand", "Review schema, quality, and automatically selected KPIs."), ("03", "Explore", "Filter, chart, ask questions, and export a report.")]:
            st.markdown(f'<div class="insight"><b>{n} · {label}</b><br>{detail}</div>', unsafe_allow_html=True)
    st.markdown('<div class="footer">VISIONBI · DATA ANALYSIS WORKSPACE</div>', unsafe_allow_html=True)
    st.stop()

df = st.session_state.data
profile = st.session_state.profile
numeric_cols = profile.loc[profile["Type"] == "Numeric", "Column"].tolist()
categorical_cols = profile.loc[profile["Type"] == "Categorical", "Column"].tolist()
date_cols = profile.loc[profile["Type"] == "Date", "Column"].tolist()
primary = next((c for term in ["revenue", "sales", "profit", "amount", "total"] for c in numeric_cols if term in c.lower()), numeric_cols[0] if numeric_cols else None)

st.markdown(f'<div class="vb-topbar"><div><div class="vb-topbar-title">VisionBI Dashboard</div><div class="vb-topbar-meta">{st.session_state.source_name}</div></div><div class="vb-topbar-meta">{len(df):,} rows · {len(df.columns)} fields · quality {st.session_state.quality}/100</div></div>', unsafe_allow_html=True)
headline = insight_bullets(df, profile, numeric_cols, categorical_cols, date_cols)[0] if len(df) else "Dataset loaded."
st.markdown(f'<div class="vb-ticker"><span class="vb-ticker-dot"></span><b>LIVE INSIGHT</b><span class="vb-ticker-text">{headline}</span></div>', unsafe_allow_html=True)

if page == "Overview":
    st.markdown('<div class="section-head">Executive overview</div><div class="section-caption">High-level signals detected from the current dataset.</div>', unsafe_allow_html=True)
    kpi_cols = st.columns(4)
    metrics = [("Records analyzed", f"{len(df):,}", None), ("Data quality", f"{st.session_state.quality}/100", "Quality score"),
               (f"Total {primary}" if primary else "Fields", fmt(df[primary].sum(), primary) if primary else str(len(df.columns)), "Auto-selected measure"),
               ("Duplicate rows", f"{st.session_state.duplicates:,}", "Exact matches")]
    for box, (label, value, hint) in zip(kpi_cols, metrics):
        box.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)

    left, right = st.columns([1.45, 1], gap="large")
    with left:
        st.markdown('<div class="section-head">Performance trend</div><div class="section-caption">Monthly aggregation where a date field is available.</div>', unsafe_allow_html=True)
        if date_cols and numeric_cols:
            trend_date = st.selectbox("Date field", date_cols, key="trend-date")
            trend_measure = st.selectbox("Measure", numeric_cols, index=numeric_cols.index(primary) if primary in numeric_cols else 0, key="trend-measure")
            trend = df.assign(Period=df[trend_date].dt.to_period("M").dt.to_timestamp()).groupby("Period", as_index=False)[trend_measure].sum().sort_values("Period")
            trend_chart = trend.rename(columns={trend_measure: "Value"})
            st.line_chart(trend_chart, x="Period", y="Value", color="#56e8cc", use_container_width=True)
        elif numeric_cols:
            st.caption("No date field was detected. Choose a category chart to compare groups.")
            field = st.selectbox("Measure", numeric_cols, key="trend-no-date")
            trend_chart = df[[field]].head(40).rename(columns={field: "Value"}).reset_index(drop=True)
            st.bar_chart(trend_chart, y="Value", color="#56e8cc", use_container_width=True)
        else:
            st.info("No numeric measure was detected for a performance chart.")
    with right:
        st.markdown('<div class="section-head">Top categories</div><div class="section-caption">Highest values in the most informative categorical field.</div>', unsafe_allow_html=True)
        if categorical_cols:
            group = st.selectbox("Group by", categorical_cols, key="top-category")
            if numeric_cols:
                measure = st.selectbox("Summarize", numeric_cols, index=numeric_cols.index(primary) if primary in numeric_cols else 0, key="category-measure")
                summary = df.groupby(group, dropna=False)[measure].sum().nlargest(8).sort_values()
                summary_chart = summary.rename("Value").reset_index().rename(columns={group: "Category"})
                st.bar_chart(summary_chart, x="Category", y="Value", color="#f5b942", use_container_width=True)
            else:
                counts = df[group].astype("string").fillna("Unknown").value_counts().head(8).sort_values()
                counts_chart = counts.rename("Value").rename_axis("Category").reset_index()
                st.bar_chart(counts_chart, x="Category", y="Value", color="#f5b942", use_container_width=True)
        else:
            st.info("No categorical field was detected for group comparisons.")

    a, b = st.columns([1.1, .9], gap="large")
    with a:
        st.markdown('<div class="section-head">Business insights</div><div class="section-caption">Grounded summaries calculated directly from the current data.</div>', unsafe_allow_html=True)
        for line in insight_bullets(df, profile, numeric_cols, categorical_cols, date_cols):
            st.markdown(f'<div class="insight">{line}</div>', unsafe_allow_html=True)
        st.caption("AI-generated commentary is optional. Selecting the button sends the dataset schema and up to 8 sample rows to Anthropic.")
        if st.button("✦ Generate AI insights", disabled=not has_api_key()):
            st.session_state.ai_insight = "loading"
            prompt = ("You are VisionBI, a concise business intelligence analyst. Analyze only the supplied dataset profile, KPIs, and sample rows. Return a headline, 3-5 specific findings, and 2 recommendations. Do not invent facts.\n\n" +
                      f"Profile: {profile.to_dict(orient='records')}\nRows: {len(df)}\nQuality score: {st.session_state.quality}/100\nSample: {df.head(8).to_json(orient='records', date_format='iso')}")
            answer, error = call_claude(prompt)
            st.session_state.ai_insight = answer or error
            st.rerun()
        if st.session_state.ai_insight and st.session_state.ai_insight != "loading":
            st.markdown(st.session_state.ai_insight)
        report = ["# VisionBI Analysis Report", f"\nDataset: {st.session_state.source_name}", f"\nRows: {len(df):,} | Columns: {len(df.columns)} | Quality: {st.session_state.quality}/100", "\n## Insights", *[f"- {x.replace('**','')}" for x in insight_bullets(df, profile, numeric_cols, categorical_cols, date_cols)]]
        st.download_button("Download Markdown report", "\n".join(report), file_name="visionbi-analysis.md", mime="text/markdown")
    with b:
        st.markdown('<div class="section-head">Detected schema</div><div class="section-caption">Business meaning inferred from field names and values.</div>', unsafe_allow_html=True)
        for row in profile.head(8).to_dict(orient="records"):
            st.markdown(f'<div class="insight"><b>{row["Column"]}</b><br><span class="tag">{row["Type"]}</span><span class="tag">{row["Business meaning"]}</span></div>', unsafe_allow_html=True)

elif page == "Data explorer":
    st.markdown('<div class="section-head">Explore your data</div><div class="section-caption">Filter rows, choose fields, and inspect the values behind your metrics.</div>', unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    filtered = df.copy()
    with f1:
        filter_field = st.selectbox("Filter field", ["None", *df.columns])
    with f2:
        if filter_field != "None" and filter_field in categorical_cols:
            values = sorted(df[filter_field].dropna().astype(str).unique().tolist())
            selected = st.multiselect("Keep values", values, default=values)
            filtered = filtered[filtered[filter_field].astype(str).isin(selected)]
        elif filter_field != "None" and filter_field in numeric_cols:
            minimum, maximum = float(df[filter_field].min()), float(df[filter_field].max())
            span = st.slider("Value range", min_value=minimum, max_value=maximum, value=(minimum, maximum)) if minimum < maximum else (minimum, maximum)
            filtered = filtered[filtered[filter_field].between(*span)]
        else:
            st.caption("Choose a categorical or numeric field to filter rows.")
    with f3:
        selected_columns = st.multiselect("Visible columns", list(df.columns), default=list(df.columns[:min(8, len(df.columns))]))
    st.dataframe(filtered[selected_columns] if selected_columns else filtered, use_container_width=True, height=400)
    st.caption(f"Showing {len(filtered):,} of {len(df):,} records")
    st.download_button("Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"), file_name="visionbi-data.csv", mime="text/csv")

elif page == "Data quality":
    st.markdown('<div class="section-head">Data quality & validation</div><div class="section-caption">Find missing fields, duplicate rows, and columns that may need cleanup.</div>', unsafe_allow_html=True)
    qa, qb, qc = st.columns(3)
    qa.markdown(f'<div class="metric-card"><div class="metric-label">Quality score</div><div class="metric-value">{st.session_state.quality}/100</div></div>', unsafe_allow_html=True)
    qb.markdown(f'<div class="metric-card"><div class="metric-label">Missing cells</div><div class="metric-value">{int(df.isna().sum().sum()):,}</div></div>', unsafe_allow_html=True)
    qc.markdown(f'<div class="metric-card"><div class="metric-label">Duplicate rows</div><div class="metric-value">{st.session_state.duplicates:,}</div></div>', unsafe_allow_html=True)
    st.dataframe(profile.sort_values(["Missing %", "Unique"], ascending=[False, False]), use_container_width=True, hide_index=True)
    missing = profile[profile["Missing"] > 0]
    if len(missing):
        st.warning("Some fields contain missing values. The dashboard preserves them as missing rather than silently filling them.")
        st.bar_chart(missing.set_index("Column")["Missing"], color="#fb7185")
    else:
        st.success("No missing values detected.")
    if st.session_state.duplicates:
        if st.button("Remove exact duplicate rows"):
            save_frame(df.drop_duplicates(), st.session_state.source_name + " · deduplicated")
            st.rerun()

else:
    st.markdown('<div class="section-head">Ask VisionBI</div><div class="section-caption">Ask quick questions about totals, averages, ranges, row counts, or most common categories.</div>', unsafe_allow_html=True)
    st.markdown('<div class="insight"><b>Example questions</b><br>What is total Sales? · What is the average Profit? · Which Region has the most records? · How many rows are there?</div>', unsafe_allow_html=True)
    for item in st.session_state.chat_history:
        with st.chat_message(item["role"]): st.markdown(item["content"])
    question = st.chat_input("Ask a question about this dataset…")
    if question:
        st.session_state.chat_history.append({"role": "user", "content": question})
        reply = answer_question(question, df, numeric_cols, categorical_cols)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()

st.markdown('<div class="footer">VISIONBI · AUTOMATED ANALYSIS · YOUR DATA IS PROCESSED IN THIS SESSION</div>', unsafe_allow_html=True)
