import streamlit as st
import pandas as pd
import altair as alt
import io
import urllib.request
import warnings

warnings.filterwarnings("ignore")

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="GYM Dashboard",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;600&display=swap');

      html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
      }

      /* Dark background */
      .stApp { background-color: #0f0f0f; color: #e8e8e8; }

      /* Sidebar */
      [data-testid="stSidebar"] {
        background-color: #161616;
        border-right: 1px solid #2a2a2a;
      }

      /* Title */
      .gym-title {
        font-family: 'Bebas Neue', sans-serif;
        font-size: 3.2rem;
        letter-spacing: 0.12em;
        color: #f5f5f5;
        line-height: 1;
        margin-bottom: 0;
      }
      .gym-subtitle {
        font-size: 0.85rem;
        color: #666;
        letter-spacing: 0.22em;
        text-transform: uppercase;
        margin-top: 4px;
      }

      /* Metric cards */
      .metric-card {
        background: #1a1a1a;
        border: 1px solid #2a2a2a;
        border-radius: 10px;
        padding: 18px 22px;
        margin-bottom: 8px;
      }
      .metric-label {
        font-size: 0.72rem;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 0.18em;
        margin-bottom: 4px;
      }
      .metric-value {
        font-family: 'Bebas Neue', sans-serif;
        font-size: 2rem;
        color: #e8ff6b;
        letter-spacing: 0.05em;
      }
      .metric-unit {
        font-size: 0.8rem;
        color: #555;
        margin-left: 4px;
      }

      /* Section headers */
      .section-header {
        font-family: 'Bebas Neue', sans-serif;
        font-size: 1.35rem;
        letter-spacing: 0.1em;
        color: #c8c8c8;
        border-bottom: 1px solid #2a2a2a;
        padding-bottom: 6px;
        margin-top: 28px;
        margin-bottom: 14px;
      }

      /* Altair chart background fix */
      .vega-embed { background: transparent !important; }

      /* Multiselect pills */
      [data-baseweb="tag"] { background-color: #2a2a2a !important; color: #e8ff6b !important; }

      /* Dataframe */
      [data-testid="stDataFrame"] { border: 1px solid #2a2a2a; border-radius: 8px; }

      /* Hide Streamlit chrome */
      #MainMenu, footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Constants ─────────────────────────────────────────────────────────────────
EXERCISE_MUSCLE_MAPPING = {
    "Chest Press Machine": ["Chest", "Triceps", "Front Delts"],
    "Chest Fly": ["Chest"],
    "Pull Up": ["Lats", "Upper Back", "Biceps"],
    "Lat Pulldown": ["Lats", "Upper Back", "Biceps"],
    "Row Machine": ["Middle Back", "Lats", "Biceps"],
    "Cable Row": ["Middle Back", "Lats", "Biceps"],
    "Straight Arm Pulldown": ["Lats"],
    "Lateral Raise Machine": ["Side Delts"],
    "Cable Lateral Raise": ["Side Delts"],
    "Reverse Fly Rear Delt": ["Rear Delts", "Upper Back"],
    "Rear Delt Cable": ["Rear Delts"],
    "Overhead Cable Tricep Extension": ["Triceps (Long Head)"],
    "Tricep Pushdown": ["Triceps"],
    "Preacher Curl": ["Biceps"],
    "Bayesian Cable Curl": ["Biceps (Long Head)"],
    "Hammer Cable Curl": ["Brachialis", "Biceps"],
    "Wrist Cable Curl": ["Forearms (Flexors)"],
    "Reverse Wrist Cable Curl": ["Forearms (Extensors)"],
    "Leg Press": ["Quads", "Glutes"],
    "Leg Curl (Hamstring)": ["Hamstrings"],
    "Leg Extension": ["Quads"],
    "Hip Abduction (Outer/Glutes)": ["Glutes (Medius)"],
    "Hip Adduction (Inner)": ["Adductors"],
    "Seated Calf Raise": ["Calves (Soleus)"],
    "Hanging Leg Raise": ["Abs", "Hip Flexors"],
    "Cable Crunch": ["Abs"],
}

CHART_CONFIG = {
    "background": "transparent",
    "view": {"stroke": "transparent"},
    "axis": {
        "gridColor": "#2a2a2a",
        "domainColor": "#3a3a3a",
        "tickColor": "#3a3a3a",
        "labelColor": "#888",
        "titleColor": "#aaa",
        "labelFont": "DM Sans",
        "titleFont": "DM Sans",
    },
    "legend": {
        "labelColor": "#aaa",
        "titleColor": "#888",
        "labelFont": "DM Sans",
        "titleFont": "DM Sans",
    },
    "title": {"color": "#ccc", "font": "DM Sans"},
}

# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_data():
    url = (
        "https://docs.google.com/spreadsheets/d/e/"
        "2PACX-1vQkEhaXHJpiqlW8VvZ6QQuBov_taXgCh3Bs5daNOVthaL90-CykW-N1LsY5jmlFmdETmq5LvrW1dhen"
        "/pub?gid=248463957&single=true&output=csv"
    )
    with urllib.request.urlopen(url) as response:
        csv_text = response.read().decode("utf-8")

    df = pd.read_csv(io.StringIO(csv_text))
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    df["Date"] = pd.to_datetime(df["Date"]).dt.date
    df["Set"] = df["Set"].astype(int)
    df["Reps"] = df["Reps"].astype(int)
    df["Beban (kg)"] = df["Beban"].astype(float)
    df["Datetime"] = pd.to_datetime(df["Date"])
    df["Week"] = df["Datetime"].dt.to_period("W").apply(lambda x: x.start_time)
    df = df.drop(["Email Address", "Beban"], axis=1)

    df["Target Otot"] = df["Exercise"].apply(
        lambda x: EXERCISE_MUSCLE_MAPPING.get(x, ["Unknown"])[0]
    )
    df["Volume"] = df["Set"] * df["Reps"] * df["Beban (kg)"]
    df["Total_Reps"] = df["Set"] * df["Reps"]
    df["Weighted_Load"] = df["Beban (kg)"] * df["Total_Reps"]
    return df


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<div class="gym-title">🏋 GYM DASHBOARD</div>', unsafe_allow_html=True)
st.markdown('<div class="gym-subtitle">Training Progress & Volume Tracker</div>', unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────────────────────
with st.spinner("Loading training data..."):
    try:
        df = load_data()
        data_ok = True
    except Exception as e:
        st.error(f"Gagal load data: {e}")
        data_ok = False

if not data_ok:
    st.stop()

# ── Sidebar filters ───────────────────────────────────────────────────────────
unique_muscles = sorted(
    {m for muscles in EXERCISE_MUSCLE_MAPPING.values() for m in muscles}
)

with st.sidebar:
    st.markdown("### ⚙️ Filter")
    st.markdown("---")

    selected_muscles = st.multiselect(
        "Target Otot",
        options=["All"] + unique_muscles,
        default=["All"],
    )

    all_exercises = sorted(df["Exercise"].unique().tolist())
    selected_exercises = st.multiselect(
        "Exercise (opsional)",
        options=all_exercises,
        default=[],
        placeholder="Semua exercise",
    )

    date_min = df["Date"].min()
    date_max = df["Date"].max()
    date_range = st.date_input(
        "Rentang Tanggal",
        value=(date_min, date_max),
        min_value=date_min,
        max_value=date_max,
    )

    st.markdown("---")
    st.markdown(
        '<div style="font-size:0.72rem;color:#444;text-transform:uppercase;letter-spacing:0.15em;">Data refresh tiap 5 menit</div>',
        unsafe_allow_html=True,
    )

# ── Apply filters ─────────────────────────────────────────────────────────────
filtered_df = df.copy()

# Date filter
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = filtered_df[
        (filtered_df["Date"] >= start_date) & (filtered_df["Date"] <= end_date)
    ]

# Muscle filter
if "All" not in selected_muscles and selected_muscles:
    filtered_df = filtered_df[
        filtered_df["Target Otot"].apply(
            lambda x: any(m in x for m in selected_muscles)
        )
    ]

# Exercise filter
if selected_exercises:
    filtered_df = filtered_df[filtered_df["Exercise"].isin(selected_exercises)]

# ── KPI metrics ───────────────────────────────────────────────────────────────
total_sessions = filtered_df["Date"].nunique()
total_volume = filtered_df["Volume"].sum()
total_sets = filtered_df["Set"].sum()
avg_load = (
    (filtered_df["Weighted_Load"].sum() / filtered_df["Total_Reps"].sum())
    if filtered_df["Total_Reps"].sum() > 0
    else 0
)

col1, col2, col3, col4 = st.columns(4)

def metric_card(label, value, unit=""):
    return f"""
    <div class="metric-card">
      <div class="metric-label">{label}</div>
      <div class="metric-value">{value}<span class="metric-unit">{unit}</span></div>
    </div>
    """

with col1:
    st.markdown(metric_card("Total Sesi", total_sessions, "hari"), unsafe_allow_html=True)
with col2:
    st.markdown(metric_card("Total Volume", f"{total_volume:,.0f}", "kg"), unsafe_allow_html=True)
with col3:
    st.markdown(metric_card("Total Sets", f"{total_sets:,}"), unsafe_allow_html=True)
with col4:
    st.markdown(metric_card("Avg Load", f"{avg_load:.1f}", "kg"), unsafe_allow_html=True)

# ── Computed dataframes ───────────────────────────────────────────────────────
weekly_df = (
    filtered_df.groupby(["Week", "Exercise", "Target Otot"], as_index=False)
    .agg(
        Weighted_Load=("Weighted_Load", "sum"),
        Total_Reps=("Total_Reps", "sum"),
        Set=("Set", "sum"),
        Volume=("Volume", "sum"),
    )
)
weekly_df["Beban_Efektif"] = (
    weekly_df["Weighted_Load"] / weekly_df["Total_Reps"]
).round(2)

muscle_volume = (
    weekly_df.groupby(["Week", "Target Otot"], as_index=False)
    .agg(Volume=("Volume", "sum"), Beban_Efektif=("Beban_Efektif", "mean"))
    .sort_values("Volume", ascending=False)
)

daily_df = filtered_df.groupby(["Date", "Exercise", "Target Otot"], as_index=False).agg(
    Total_Reps=("Total_Reps", "sum"),
    Total_Weighted_Load=("Weighted_Load", "sum"),
)
daily_df["Beban_Efektif"] = (
    daily_df["Total_Weighted_Load"] / daily_df["Total_Reps"]
)

# ── Chart 1: Avg Load per Week ─────────────────────────────────────────────────
st.markdown('<div class="section-header">📈 Progress Beban per Minggu</div>', unsafe_allow_html=True)

week_values = weekly_df["Week"].unique().tolist()
chart1 = (
    alt.Chart(weekly_df)
    .mark_line(point=alt.OverlayMarkDef(filled=True, size=60))
    .encode(
        x=alt.X(
            "Week:T",
            title="Minggu",
            axis=alt.Axis(format="%d %b %Y", values=week_values, labelAngle=-30),
        ),
        y=alt.Y("Beban_Efektif:Q", title="Rata-rata Beban (kg)"),
        color=alt.Color(
            "Exercise:N",
            legend=alt.Legend(title="Exercise", orient="right", columns=1),
        ),
        tooltip=[
            alt.Tooltip("Exercise:N"),
            alt.Tooltip("Target Otot:N"),
            alt.Tooltip("Week:T", format="%d %b %Y"),
            alt.Tooltip("Beban_Efektif:Q", title="Beban Efektif (kg)", format=".2f"),
        ],
    )
    .properties(height=380)
    .configure(background="transparent")
    .configure_axis(**CHART_CONFIG["axis"])
    .configure_legend(**CHART_CONFIG["legend"])
    .configure_view(stroke="transparent")
)
st.altair_chart(chart1, use_container_width=True)

# ── Chart 2 + 3 side by side ───────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.markdown('<div class="section-header">📊 Volume per Muscle Group</div>', unsafe_allow_html=True)
    chart2 = (
        alt.Chart(muscle_volume)
        .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
        .encode(
            y=alt.Y("Target Otot:N", sort="-x", title="Otot"),
            x=alt.X("Volume:Q", title="Total Volume (kg)", stack="zero"),
            color=alt.Color(
                "Week:T",
                scale=alt.Scale(scheme="greens"),
                legend=alt.Legend(title="Minggu"),
            ),
            tooltip=[
                alt.Tooltip("Target Otot:N"),
                alt.Tooltip("Week:T", format="%d %b %Y"),
                alt.Tooltip("Volume:Q", format=",.0f"),
            ],
        )
        .properties(height=380, title="Stacked Volume per Minggu")
        .configure(background="transparent")
        .configure_axis(**CHART_CONFIG["axis"])
        .configure_legend(**CHART_CONFIG["legend"])
        .configure_view(stroke="transparent")
        .configure_title(color="#ccc")
    )
    st.altair_chart(chart2, use_container_width=True)

with col_b:
    st.markdown('<div class="section-header">📉 Volume per Exercise per Minggu</div>', unsafe_allow_html=True)
    chart3 = (
        alt.Chart(weekly_df)
        .mark_line(point=alt.OverlayMarkDef(filled=True, size=50))
        .encode(
            x=alt.X(
                "Week:T",
                title="Minggu",
                axis=alt.Axis(format="%d %b %Y", values=week_values, labelAngle=-30),
            ),
            y=alt.Y("Volume:Q", title="Total Volume"),
            color=alt.Color(
                "Exercise:N",
                legend=alt.Legend(title="Exercise", orient="right", columns=1),
            ),
            tooltip=[
                alt.Tooltip("Exercise:N"),
                alt.Tooltip("Target Otot:N"),
                alt.Tooltip("Week:T", format="%d %b %Y"),
                alt.Tooltip("Volume:Q", format=",.0f"),
            ],
        )
        .properties(height=380)
        .configure(background="transparent")
        .configure_axis(**CHART_CONFIG["axis"])
        .configure_legend(**CHART_CONFIG["legend"])
        .configure_view(stroke="transparent")
    )
    st.altair_chart(chart3, use_container_width=True)

# ── Chart 4: Daily Load ────────────────────────────────────────────────────────
st.markdown('<div class="section-header">📅 Beban Efektif per Hari</div>', unsafe_allow_html=True)

chart4 = (
    alt.Chart(daily_df)
    .mark_line(point=alt.OverlayMarkDef(filled=True, size=55))
    .encode(
        x=alt.X("Date:T", title="Tanggal"),
        y=alt.Y("Beban_Efektif:Q", title="Beban Efektif (kg)"),
        color=alt.Color(
            "Exercise:N",
            legend=alt.Legend(title="Exercise", orient="right", columns=1),
        ),
        tooltip=[
            alt.Tooltip("Exercise:N"),
            alt.Tooltip("Target Otot:N"),
            alt.Tooltip("Date:T", format="%d %b %Y"),
            alt.Tooltip("Beban_Efektif:Q", title="Beban Efektif (kg)", format=".2f"),
        ],
    )
    .properties(height=360)
    .configure(background="transparent")
    .configure_axis(**CHART_CONFIG["axis"])
    .configure_legend(**CHART_CONFIG["legend"])
    .configure_view(stroke="transparent")
)
st.altair_chart(chart4, use_container_width=True)

# ── Raw data tables ────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🗂 Data Tabel</div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📋 Per Hari", "📆 Per Minggu", "🔍 Raw Data"])

with tab1:
    st.dataframe(
        daily_df.sort_values("Date", ascending=False),
        use_container_width=True,
        hide_index=True,
    )

with tab2:
    st.dataframe(
        weekly_df.sort_values("Week", ascending=False),
        use_container_width=True,
        hide_index=True,
    )

with tab3:
    st.dataframe(
        filtered_df.sort_values("Timestamp", ascending=False),
        use_container_width=True,
        hide_index=True,
    )
