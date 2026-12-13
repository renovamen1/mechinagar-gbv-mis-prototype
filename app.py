import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. PAGE CONFIG & COLUMN MAPPING
# ==========================================
st.set_page_config(
    page_title="Mechinagar PIU — GBV MIS Prototype",
    page_icon="📊",
    layout="wide",
)

# Adjust these if your CSV headers use slightly different names
CASE_COLS = {
    "case_id": "anon_case_id",
    "date": "incident_date",
    "ward": "ward_no",
    "provider": "service_provider",
    "incident": "incident_type",
    "consent": "survivor_consent",
    "referral": "referral_status",
    "quality_flag": "quality_status",  # Optional: falls back to missing-value check if absent
}

GRM_COLS = {
    "ticket_id": "complaint_id",
    "date": "date_logged",
    "category": "category (e&s / sea-sh / service)",
    "status": "resolution_status",
    "days": "turnaround_days",
}

# ==========================================
# 2. DATA LOADING
# ==========================================
@st.cache_data
def load_data():
    cases = pd.read_csv("data/anonymized_cases.csv")
    grm = pd.read_csv("data/grm_logbook.csv")

    # Normalize column names to lowercase/stripped for safety
    cases.columns = [c.strip().lower() for c in cases.columns]
    grm.columns = [c.strip().lower() for c in grm.columns]

    # Parse dates & create Month column if date exists
    if CASE_COLS["date"] in cases.columns:
        cases[CASE_COLS["date"]] = pd.to_datetime(cases[CASE_COLS["date"]], errors="coerce")
        cases["month"] = cases[CASE_COLS["date"]].dt.strftime("%B %Y").fillna("Unknown")
    else:
        cases["month"] = "All Periods"

    return cases, grm


try:
    cases_df, grm_df = load_data()
except FileNotFoundError as e:
    st.error(f"Missing data file: {e}. Make sure `data/anonymized_cases.csv` and `data/grm_logbook.csv` exist.")
    st.stop()

# ==========================================
# 3. SIDEBAR FILTERS & PRIVACY BADGE
# ==========================================
st.sidebar.title("Mechinagar PIU Filters")

ward_col = CASE_COLS["ward"]
prov_col = CASE_COLS["provider"]

wards = sorted(cases_df[ward_col].dropna().unique().tolist()) if ward_col in cases_df.columns else []
providers = sorted(cases_df[prov_col].dropna().unique().tolist()) if prov_col in cases_df.columns else []
months = sorted(cases_df["month"].dropna().unique().tolist())

selected_wards = st.sidebar.multiselect("Ward Filter", options=wards, default=wards)
selected_providers = st.sidebar.multiselect("Service Provider", options=providers, default=providers)
selected_months = st.sidebar.multiselect("Reporting Period", options=months, default=months)

st.sidebar.markdown("---")
st.sidebar.success("🔒 PII Stripped • Aggregated View Only")
st.sidebar.caption("IGBVRN Project | Mechinagar Municipality, Koshi Province")

# Apply filters
filtered_cases = cases_df.copy()
if ward_col in filtered_cases.columns and selected_wards:
    filtered_cases = filtered_cases[filtered_cases[ward_col].isin(selected_wards)]
if prov_col in filtered_cases.columns and selected_providers:
    filtered_cases = filtered_cases[filtered_cases[prov_col].isin(selected_providers)]
if selected_months:
    filtered_cases = filtered_cases[filtered_cases["month"].isin(selected_months)]

# ==========================================
# 4. MAIN HEADER & TABS
# ==========================================
st.title("Mechinagar PIU — GBV MIS & Reporting Prototype (IGBVRN)")

tab1, tab2 = st.tabs([
    "Mechinagar PIU MIS & GRM (Prototype)",
    "Nepal & Koshi GBV Context",
])

# ==========================================
# TAB 1: MECHINAGAR PIU MIS & GRM
# ==========================================
with tab1:
    st.info(
        "Prototype built with synthetic data to demonstrate Mechinagar PIU data validation, "
        "PII anonymization, and SIMS-sync workflows."
    )

    if filtered_cases.empty:
        st.warning("No records match the current sidebar filter selection.")
    else:
        # --- KPI Calculations ---
        total_cases = len(filtered_cases)

        q_col = CASE_COLS["quality_flag"]
        if q_col in filtered_cases.columns:
            valid_count = (filtered_cases[q_col].astype(str).str.lower() == "valid").sum()
            flagged_count = total_cases - valid_count
            dq_rate = (valid_count / total_cases) * 100
        else:
            flagged_count = filtered_cases.isna().any(axis=1).sum()
            dq_rate = ((total_cases - flagged_count) / total_cases) * 100

        c_col = CASE_COLS["consent"]
        if c_col in filtered_cases.columns:
            consented = (filtered_cases[c_col].astype(str).str.lower() == "yes").sum()
            sims_ready = (consented / total_cases) * 100
        else:
            sims_ready = 100.0

        grm_total = len(grm_df)
        g_status = GRM_COLS["status"]
        if grm_total > 0 and g_status in grm_df.columns:
            grm_resolved = (grm_df[g_status].astype(str).str.lower() == "resolved").sum()
            grm_rate = (grm_resolved / grm_total) * 100
        else:
            grm_resolved, grm_rate = 0, 0.0

        # --- Row 1: KPI Cards ---
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Verified Cases", f"{total_cases}")
        k2.metric("Data Quality Pass Rate", f"{dq_rate:.1f}%", f"{flagged_count} flagged errors", delta_color="inverse")
        k3.metric("SIMS Sync Readiness", f"{sims_ready:.1f}%", "PII-Free & Consented")
        k4.metric("GRM Resolution Rate", f"{grm_rate:.0f}%", f"{grm_resolved} of {grm_total} closed")

        st.markdown("---")

        # --- Row 2: Two Side-by-Side Plotly Charts ---
        col_left, col_right = st.columns(2)

        with col_left:
            st.subheader("Cases by GBVIMS Incident Type")
            inc_col = CASE_COLS["incident"]
            if inc_col in filtered_cases.columns:
                inc_counts = (
                    filtered_cases[inc_col]
                    .value_counts()
                    .reset_index()
                )
                inc_counts.columns = ["Incident Type", "Cases"]
                fig_inc = px.bar(
                    inc_counts,
                    x="Cases",
                    y="Incident Type",
                    orientation="h",
                    color_discrete_sequence=["#2E6DA4"],
                )
                fig_inc.update_layout(
                    yaxis={"categoryorder": "total ascending"},
                    margin=dict(l=10, r=10, t=10, b=10),
                    height=340,
                )
                st.plotly_chart(fig_inc, use_container_width=True)
            else:
                st.caption(f"Column `{inc_col}` not found in anonymized_cases.csv.")

        with col_right:
            st.subheader("Referral Completion by Service Provider")
            ref_col = CASE_COLS["referral"]
            if prov_col in filtered_cases.columns and ref_col in filtered_cases.columns:
                ref_df = (
                    filtered_cases.groupby([prov_col, ref_col])
                    .size()
                    .reset_index(name="Count")
                )
                fig_ref = px.bar(
                    ref_df,
                    x=prov_col,
                    y="Count",
                    color=ref_col,
                    barmode="group",
                    color_discrete_sequence=["#2E6DA4", "#7FAED6", "#CBDCEB"],
                )
                fig_ref.update_layout(
                    xaxis_title="Service Provider",
                    yaxis_title="Cases",
                    legend_title="Status",
                    margin=dict(l=10, r=10, t=10, b=10),
                    height=340,
                )
                st.plotly_chart(fig_ref, use_container_width=True)
            else:
                st.caption(f"Columns `{prov_col}` or `{ref_col}` not found in anonymized_cases.csv.")

        # --- Row 3: Collapsible Operational Tables ---
        with st.expander("Data Quality Audit Log"):
            if q_col in filtered_cases.columns:
                flagged_df = filtered_cases[filtered_cases[q_col].astype(str).str.lower() != "valid"]
            else:
                flagged_df = filtered_cases[filtered_cases.isna().any(axis=1)]

            if flagged_df.empty:
                st.success("Zero data quality anomalies detected in the current filtered view.")
            else:
                st.dataframe(flagged_df, use_container_width=True, hide_index=True)

        with st.expander("GRM Logbook Summary (E&S and SEA/SH Feedback)"):
            st.dataframe(grm_df, use_container_width=True, hide_index=True)

# ==========================================
# TAB 2: NEPAL & KOSHI GBV CONTEXT
# ==========================================
with tab2:
    st.caption("Verified national benchmark indicators for stakeholder context and institutional reporting.")

    # --- Row 1: National Benchmark Cards ---
    b1, b2, b3 = st.columns(3)
    b1.metric("Registered GBV Cases (Nepal)", "21,465", "Nepal Police, 2025")
    b2.metric("Domestic Violence Share", "81.6%", "17,509 registered cases")
    b3.metric("Lifetime Physical Violence (15–49)", "23.2%", "NDHS 2022")

    st.markdown("---")

    # --- Row 2: Two Benchmark Charts ---
    c_left, c_right = st.columns(2)

    with c_left:
        st.subheader("Reported GBV Cases in Nepal by Category (2025)")
        police_df = pd.DataFrame({
            "Category": ["Domestic Violence", "Sexual Violence", "Other GBV Offenses"],
            "Share (%)": [81.56, 10.53, 7.91],
        })
        fig_police = px.pie(
            police_df,
            names="Category",
            values="Share (%)",
            hole=0.45,
            color_discrete_sequence=["#2E6DA4", "#5B9BD5", "#A5C8E4"],
        )
        fig_police.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=340)
        st.plotly_chart(fig_police, use_container_width=True)
        st.caption("Source: Nepal Police Headquarters Annual GBV Fact Sheet (2025).")

    with c_right:
        st.subheader("Lifetime Intimate Partner Violence (NDHS 2022)")
        ndhs_df = pd.DataFrame({
            "Violence Type": ["Any IPV", "Physical", "Emotional", "Sexual"],
            "Prevalence (%)": [27.2, 23.2, 12.8, 7.1],
        })
        fig_ndhs = px.bar(
            ndhs_df,
            x="Violence Type",
            y="Prevalence (%)",
            text="Prevalence (%)",
            color_discrete_sequence=["#2E6DA4"],
        )
        fig_ndhs.update_traces(texttemplate="%{text}%", textposition="outside")
        fig_ndhs.update_layout(
            yaxis_range=[0, 35],
            margin=dict(l=10, r=10, t=10, b=10),
            height=340,
        )
        st.plotly_chart(fig_ndhs, use_container_width=True)
        st.caption("Source: Nepal Demographic and Health Survey (NDHS 2022), women aged 15–49.")

    st.markdown("---")
    st.markdown(
        "**Methodology & Data Governance Note:** Tab 1 uses synthetic data solely to demonstrate "
        "municipal MIS validation, PII de-identification, and GRM tracking. Tab 2 cites verified "
        "public statistics from Nepal Police (2025) and NDHS (2022) to maintain institutional accuracy."
    )