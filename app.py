import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="India Crime Rate Analysis", page_icon="📊", layout="wide")

st.title("🇮🇳 India Crime Rate Analysis Dashboard")
st.caption("NCRB dataset | Cognizable IPC crimes | 2020–2022")
st.info(
    "This dashboard describes recorded cognizable IPC crimes. "
    "Recorded crime figures are not a direct measure of all actual criminal activity "
    "and should not be used alone to label a place as safe or unsafe."
)

@st.cache_data
def load_data():
    data = pd.read_csv("crime_clean.csv")
    totals = pd.read_csv("crime_totals.csv")
    return data, totals

df, totals = load_data()

# Sidebar filters
st.sidebar.header("Dashboard filters")
category = st.sidebar.multiselect(
    "Jurisdiction category",
    options=["State", "UT"],
    default=["State", "UT"]
)
available = df[df["category"].isin(category)] if category else df.iloc[0:0]
selected = st.sidebar.multiselect(
    "Select States / UTs for trend chart",
    options=available["State/UT"].tolist(),
    default=available.sort_values("2022", ascending=False)["State/UT"].head(5).tolist()
)

if available.empty:
    st.warning("Select at least one category in the sidebar.")
    st.stop()

# Metrics: aggregate counts and weighted recorded rate
crimes_2022 = available["2022"].sum()
population_lakhs = available["Mid-Year Projected Population (in Lakhs) (2022)"].sum()
weighted_rate = crimes_2022 / population_lakhs if population_lakhs else 0
avg_chargesheet = available["Chargesheeting Rate (2022)"].mean()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Recorded crimes (2022)", f"{crimes_2022:,.0f}")
m2.metric("Population (lakhs)", f"{population_lakhs:,.1f}")
m3.metric("Weighted recorded crime rate", f"{weighted_rate:,.1f}")
m4.metric("Mean chargesheeting rate", f"{avg_chargesheet:,.1f}%")
st.caption("Weighted recorded crime rate = total recorded crimes ÷ total population in lakhs. Mean chargesheeting rate is an unweighted jurisdiction average.")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Overview", "State / UT comparison", "Yearly trends", "Statistical analysis", "Data explorer"
])

with tab1:
    left, right = st.columns(2)
    with left:
        st.subheader("Top 10 by recorded crime rate (2022)")
        top_rate = available.nlargest(10, "Rate of Cognizable Crimes (IPC) (2022)").sort_values("Rate of Cognizable Crimes (IPC) (2022)")
        fig = px.bar(
            top_rate, x="Rate of Cognizable Crimes (IPC) (2022)", y="State/UT",
            orientation="h", color="category", text_auto=".1f",
            labels={"Rate of Cognizable Crimes (IPC) (2022)": "Rate per lakh population", "State/UT": ""}
        )
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Top 10 by recorded crime count (2022)")
        top_count = available.nlargest(10, "2022").sort_values("2022")
        fig = px.bar(top_count, x="2022", y="State/UT", orientation="h",
                     color="category", text_auto=",",
                     labels={"2022": "Recorded crimes", "State/UT": ""})
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("India-wide recorded crime trend")
    india = totals[totals["State/UT"].astype(str).str.strip().eq("Total All India")]
    if not india.empty:
        row = india.iloc[0]
        india_trend = pd.DataFrame({"Year": ["2020", "2021", "2022"], "Recorded crimes": [row["2020"], row["2021"], row["2022"]]})
        fig = px.line(india_trend, x="Year", y="Recorded crimes", markers=True, text="Recorded crimes")
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="top center")
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("States vs Union Territories")
    summary = available.groupby("category", as_index=False).agg(
        jurisdictions=("State/UT", "count"),
        total_crimes_2022=("2022", "sum"),
        population_lakhs=("Mid-Year Projected Population (in Lakhs) (2022)", "sum"),
        mean_chargesheeting_rate=("Chargesheeting Rate (2022)", "mean")
    )
    summary["weighted_recorded_crime_rate"] = summary["total_crimes_2022"] / summary["population_lakhs"]
    st.dataframe(summary, use_container_width=True, hide_index=True)

    st.subheader("State crime-rate bands")
    state_bands = df[df["category"].eq("State")].groupby("Crime Rate Band", as_index=False).agg(
        number_of_states=("State/UT", "count"),
        total_crimes_2022=("2022", "sum"),
        mean_chargesheeting_rate=("Chargesheeting Rate (2022)", "mean")
    )
    state_bands["Crime Rate Band"] = pd.Categorical(state_bands["Crime Rate Band"], ["Low", "Medium", "High"], ordered=True)
    state_bands = state_bands.sort_values("Crime Rate Band")
    fig = px.bar(state_bands, x="Crime Rate Band", y="number_of_states", color="Crime Rate Band",
                 text="number_of_states", labels={"number_of_states": "Number of states"})
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(state_bands, use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Recorded crime trends by selected jurisdictions")
    if selected:
        trend = available[available["State/UT"].isin(selected)].melt(
            id_vars=["State/UT"], value_vars=["2020", "2021", "2022"],
            var_name="Year", value_name="Recorded crimes"
        )
        fig = px.line(trend, x="Year", y="Recorded crimes", color="State/UT", markers=True)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Choose one or more jurisdictions in the sidebar to display their trends.")

    st.subheader("Largest absolute percentage changes (2020–2022)")
    changes = available.replace([float("inf"), float("-inf")], pd.NA).dropna(subset=["Total_Pct_Change"])
    changes = changes.reindex(changes["Total_Pct_Change"].abs().sort_values(ascending=False).index).head(10)
    st.dataframe(changes[["State/UT", "2020", "2022", "Total_Abs_Change", "Total_Pct_Change", "Unusual_Trend"]],
                 use_container_width=True, hide_index=True)

with tab4:
    st.subheader("Crime rate vs chargesheeting rate")
    xcol = "Rate of Cognizable Crimes (IPC) (2022)"
    ycol = "Chargesheeting Rate (2022)"
    fig = px.scatter(available, x=xcol, y=ycol, color="category", hover_name="State/UT",
                     hover_data={"2022": True, "Mid-Year Projected Population (in Lakhs) (2022)": True})
    st.plotly_chart(fig, use_container_width=True)

    corr_data = available[[xcol, ycol]].dropna()
    if len(corr_data) >= 2:
        pearson = corr_data[xcol].corr(corr_data[ycol], method="pearson")
        spearman = corr_data[xcol].corr(corr_data[ycol], method="spearman")
        c1, c2, c3 = st.columns(3)
        c1.metric("Pearson correlation", f"{pearson:.3f}")
        c2.metric("Spearman correlation", f"{spearman:.3f}")
        c3.metric("Observations", str(len(corr_data)))
    st.caption("Correlation describes association, not causation. Small-population jurisdictions may have more volatile rates. Chargesheeting rate is not conviction rate.")

with tab5:
    st.subheader("Explore the filtered dataset")
    search = st.text_input("Search State / UT name")
    table = available.copy()
    if search:
        table = table[table["State/UT"].str.contains(search, case=False, na=False)]
    st.dataframe(table, use_container_width=True, hide_index=True)

    st.download_button(
        "⬇️ Download filtered data as CSV",
        data=table.to_csv(index=False).encode("utf-8"),
        file_name="crime_analysis_filtered.csv",
        mime="text/csv"
    )

st.divider()
st.caption("Source: NCRB dataset supplied for this project. Analysis covers 2020–2022; definitions and reporting practices may affect comparisons.")
