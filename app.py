import streamlit as st
import pandas as pd
import requests
import io

st.set_page_config(page_title="BLS QCEW Dashboard", layout="wide")
st.title("Labor Market Intelligence")
st.caption("Quarterly Census of Employment & Wages · Private Sector")

AREAS = [
    {"label": "Cook County, IL", "fips": "17031"},
    {"label": "Los Angeles County, CA", "fips": "06037"},
    {"label": "New York County, NY", "fips": "36061"},
    {"label": "Washington, DC", "fips": "11000"},
    {"label": "Maryland", "fips": "24000"},
    {"label": "New York (state)", "fips": "36000"},
    {"label": "California (state)", "fips": "06000"},
    {"label": "Illinois (state)", "fips": "17000"},
    {"label": "Ohio (state)", "fips": "39000"},
    {"label": "Florida (state)", "fips": "12000"},
    {"label": "Colorado (state)", "fips": "08000"},
    {"label": "Massachusetts (state)", "fips": "25000"},
    {"label": "Missouri (state)", "fips": "29000"},
    {"label": "Oklahoma (state)", "fips": "40000"},
    {"label": "Nebraska (state)", "fips": "31000"},
    {"label": "Arizona (state)", "fips": "04000"},
    {"label": "New Jersey (state)", "fips": "34000"},
    {"label": "Bergen County, NJ", "fips": "34003"},
    {"label": "Burlington County, NJ", "fips": "34005"},
    {"label": "Camden County, NJ", "fips": "34007"},
    {"label": "Essex County, NJ", "fips": "34013"},
    {"label": "Hudson County, NJ", "fips": "34017"},
    {"label": "Mercer County, NJ", "fips": "34021"},
    {"label": "Middlesex County, NJ", "fips": "34023"},
    {"label": "Morris County, NJ", "fips": "34027"},
    {"label": "Union County, NJ", "fips": "34039"},
    {"label": "Bronx County, NY", "fips": "36005"},
    {"label": "Kings County, NY", "fips": "36047"},
    {"label": "Queens County, NY", "fips": "36081"},
    {"label": "Richmond County, NY", "fips": "36085"},
    {"label": "Westchester County, NY", "fips": "36119"},
    {"label": "Rockland County, NY", "fips": "36087"},
    {"label": "Orange County, NY", "fips": "36071"},
    {"label": "Philadelphia County, PA", "fips": "42101"},
    {"label": "Bucks County, PA", "fips": "42017"},
    {"label": "Chester County, PA", "fips": "42029"},
    {"label": "Delaware County, PA", "fips": "42045"},
    {"label": "Boulder County, CO", "fips": "08013"},
    {"label": "Denver County, CO", "fips": "08031"},
    {"label": "Coconino County, AZ", "fips": "04005"},
    {"label": "Erie County, PA", "fips": "42049"},
    {"label": "Warren County, PA", "fips": "42123"},
    {"label": "McKean County, PA", "fips": "42083"},
    {"label": "Potter County, PA", "fips": "42105"},
    {"label": "Tioga County, PA", "fips": "42117"},
    {"label": "Bradford County, PA", "fips": "42015"},
    {"label": "Susquehanna County, PA", "fips": "42115"},
    {"label": "Wayne County, PA", "fips": "42127"},
    {"label": "Chautauqua County, NY", "fips": "36013"},
    {"label": "Cattaraugus County, NY", "fips": "36009"},
    {"label": "Allegany County, NY", "fips": "36003"},
    {"label": "Steuben County, NY", "fips": "36101"},
    {"label": "Chemung County, NY", "fips": "36015"},
    {"label": "Tioga County, NY", "fips": "36107"},
    {"label": "Broome County, NY", "fips": "36007"},
    {"label": "Delaware County, NY", "fips": "36025"},
    {"label": "Sullivan County, NY", "fips": "36105"},
    {"label": "US TOTAL", "fips": "US000"},
]

INDUSTRIES = [
    {"label": "Full-Service Restaurants (722511)", "code": "722511"},
    {"label": "Food Services & Drinking Places (722)", "code": "722"},
    {"label": "Limited-Service Eating Places (722513)", "code": "722513"},
    {"label": "Restaurants and Other Eating Places (7225)", "code": "7225"},
    {"label": "Drinking Places (Alcoholic Beverages) (722410)", "code": "722410"},
    {"label": "Accommodation and Food Services (72)", "code": "72"},
    {"label": "Accommodation (721)", "code": "721"},
    {"label": "Traveler Accommodation (7211)", "code": "7211"},
    {"label": "Hotels & Motels (721110)", "code": "721110"},
    {"label": "Total private (10)", "code": "10"},
    {"label": "Agriculture, Forestry, Fishing and Hunting (11)", "code": "11"},
    {"label": "Utilities (22)", "code": "22"},
    {"label": "Construction (23)", "code": "23"},
    {"label": "Manufacturing (31-33)", "code": "31-33"},
    {"label": "Wholesale Trade (42)", "code": "42"},
    {"label": "Retail Trade (44-45)", "code": "44-45"},
    {"label": "Transportation and Warehousing (48-49)", "code": "48-49"},
    {"label": "Information (51)", "code": "51"},
    {"label": "Finance and Insurance (52)", "code": "52"},
    {"label": "Real Estate and Rental and Leasing (53)", "code": "53"},
    {"label": "Professional, Scientific, and Technical Services (54)", "code": "54"},
    {"label": "Health Care and Social Assistance (62)", "code": "62"},
    {"label": "Arts, Entertainment, and Recreation (71)", "code": "71"},
    {"label": "Other Services (81)", "code": "81"},
    {"label": "Public Administration (92)", "code": "92"},
]

# Sidebar controls
st.sidebar.header("Filters")
area_labels = [a["label"] for a in AREAS]
selected_area_label = st.sidebar.selectbox("Geography", area_labels)
selected_area = next(a for a in AREAS if a["label"] == selected_area_label)

industry_labels = [i["label"] for i in INDUSTRIES]
selected_industry_label = st.sidebar.selectbox("Industry (NAICS)", industry_labels)
selected_industry = next(i for i in INDUSTRIES if i["label"] == selected_industry_label)

year_options = ["All"] + list(range(2026, 2009, -1))
selected_year = st.sidebar.selectbox("Year", year_options)

quarter_options = ["All", "Q1", "Q2", "Q3", "Q4"]
selected_quarter = st.sidebar.selectbox("Quarter", quarter_options)

@st.cache_data(show_spinner=False)
def fetch_data(fips, industry_code):
    results = []
    code = industry_code.replace("-", "_")
    for year in range(2010, 2027):
        for quarter in range(1, 5):
            url = f"https://data.bls.gov/cew/data/api/{year}/{quarter}/industry/{code}.csv"
            try:
                r = requests.get(url, timeout=10)
                if r.status_code != 200:
                    continue
                df = pd.read_csv(io.StringIO(r.text))
                df.columns = df.columns.str.strip().str.lower()
                df["area_fips"] = df["area_fips"].astype(str).str.strip()
                df["own_code"] = df["own_code"].astype(str).str.strip()
                match = df[(df["area_fips"] == fips) & (df["own_code"] == "5")]
                for _, row in match.iterrows():
                    results.append({
                        "Year": year, "Quarter": f"Q{quarter}",
                        "Period": f"Q{quarter} {year}",
                        "Establishments": row.get("qtrly_estabs", ""),
                        "Mo 1 Employment": row.get("month1_emplvl", ""),
                        "Mo 2 Employment": row.get("month2_emplvl", ""),
                        "Mo 3 Employment": row.get("month3_emplvl", ""),
                        "Total Quarterly Wages": row.get("total_qtrly_wages", ""),
                        "Avg Weekly Wage": row.get("avg_wkly_wage", ""),
                    })
            except Exception:
                continue
    return pd.DataFrame(results)

with st.spinner("Fetching BLS data..."):
    df = fetch_data(selected_area["fips"], selected_industry["code"])

if df.empty:
    st.error(f"No data found for {selected_industry_label} in {selected_area_label}. BLS may suppress this combination.")
else:
    # Filter
    filtered = df.copy()
    if selected_year != "All":
        filtered = filtered[filtered["Year"] == int(selected_year)]
    if selected_quarter != "All":
        filtered = filtered[filtered["Quarter"] == selected_quarter]

    # KPI cards
    latest = df.iloc[-1]
    #adding avg monthly employment calculation code 
    avg_employment = pd.to_numeric(
    latest[["Mo 1 Employment", "Mo 2 Employment", "Mo 3 Employment"]],
    errors="coerce").mean(skipna=False)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Avg Monthly Employment", f"{avg_employment:,.0f}" if pd.notna(avg_employment) else "—")
    col2.metric("Establishments", f"{int(latest['Establishments']):,}" if latest['Establishments'] != '' else "—")
    col3.metric("Total Quarterly Wages", f"${int(latest['Total Quarterly Wages'])/1e6:.2f}M" if latest['Total Quarterly Wages'] != '' else "—")
    col4.metric("Avg Weekly Wage", f"${int(latest['Avg Weekly Wage']):,}" if latest['Avg Weekly Wage'] != '' else "—")

    st.caption(f"Latest: {latest['Period']} · {selected_area_label} · {selected_industry_label}")

    # Table
    display_cols = ["Period", "Establishments", "Mo 1 Employment", "Mo 2 Employment", "Mo 3 Employment", "Total Quarterly Wages", "Avg Weekly Wage"]
    st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)
    # Downloads
    csv = filtered[display_cols].to_csv(index=False)
    st.download_button("⬇ Download CSV", csv, file_name=f"QCEW_{selected_area_label}_{selected_industry_label}.csv", mime="text/csv")

st.caption("Source: U.S. Bureau of Labor Statistics · QCEW Open Data")
