import hashlib
import pandas as pd
from datetime import datetime
from openpyxl.styles import Font, PatternFill, Alignment

INPUT_CSV = "kobo_raw_export.csv"
OUTPUT_XLSX = "SIMS_Ready_Monthly_Summary.xlsx"
ANON_SALT = "MECHINAGAR_PIU_2026_SALT"

PII_COLUMNS = ["survivor_name", "survivor_phone"]
REQUIRED_FIELDS = ["case_id", "incident_date", "ward_no", "age_group", "incident_type", "survivor_consent"]

# 1. Load KoboToolbox CSV (handle semicolon or comma delimiters automatically)
df = pd.read_csv(INPUT_CSV, sep=None, engine="python", dtype=str).fillna("")
df.columns = [c.strip().lower().split("/")[-1] for c in df.columns]  # Strip Kobo group prefixes

today = pd.Timestamp.today().normalize()
audit_records = []
valid_indices = []
seen_ids = set()

# 2. Data Quality Validation
for idx, row in df.iterrows():
    issues = []
    cid = row.get("case_id", "").strip()

    # Check missing required fields
    missing = [f for f in REQUIRED_FIELDS if not str(row.get(f, "")).strip()]
    if missing:
        issues.append(f"Missing required field(s): {', '.join(missing)}")

    # Check duplicate Case IDs
    if cid:
        if cid in seen_ids:
            issues.append("Duplicate Case ID")
        else:
            seen_ids.add(cid)

    # Check invalid or future incident date
    parsed_date = pd.to_datetime(row.get("incident_date", ""), errors="coerce")
    if pd.isna(parsed_date):
        issues.append("Invalid date format")
    elif parsed_date > today:
        issues.append("Future incident date")

    # Check survivor consent (exclude unconsented records from SIMS sync)
    consent = str(row.get("survivor_consent", "")).strip().lower()
    if consent != "yes":
        issues.append("No survivor consent — excluded from SIMS sync")

    if issues:
        audit_records.append({
            "Row_Number": idx + 2,
            "Raw_Case_ID": cid or "MISSING",
            "Audit_Flags": " | ".join(issues),
            "Action_Taken": "Quarantined / Excluded from SIMS Sync",
        })
    else:
        valid_indices.append(idx)

audit_df = pd.DataFrame(audit_records)
clean_df = df.loc[valid_indices].copy()

# 3. Strip PII & Anonymize Case IDs
def anonymize_id(raw_id: str) -> str:
    digest = hashlib.sha256(f"{ANON_SALT}:{raw_id}".encode("utf-8")).hexdigest()[:8].upper()
    return f"MECH-ANON-{digest}"

clean_df["anon_case_id"] = clean_df["case_id"].apply(anonymize_id)
drop_cols = [c for c in PII_COLUMNS + ["case_id"] if c in clean_df.columns]
anon_df = clean_df.drop(columns=drop_cols)
anon_cols = ["anon_case_id"] + [c for c in anon_df.columns if c != "anon_case_id"]
anon_df = anon_df[anon_cols]

# 4. Build SIMS-Ready Aggregations (Non-Identifiable Counts Only)
ward_summary = (
    anon_df.groupby("ward_no", as_index=False)
    .size()
    .rename(columns={"ward_no": "Ward", "size": "Consented_Cases"})
    .sort_values("Ward")
)

incident_summary = (
    anon_df.groupby("incident_type", as_index=False)
    .size()
    .rename(columns={"incident_type": "GBVIMS_Incident_Type", "size": "Case_Count"})
    .sort_values("Case_Count", ascending=False)
)

referral_summary = (
    anon_df.groupby(["service_provider", "referral_status"], as_index=False)
    .size()
    .rename(columns={"service_provider": "Service_Provider", "referral_status": "Referral_Status", "size": "Referral_Count"})
)

# 5. Operational Tabs (Phase 1, Step 3): GRM Logbook & IT/Training Log
grm_df = pd.DataFrame([
    ["GRM-2026-001", "2026-11-04", "Service", "No", "Resolved", "2026-11-09", "=IF(F2=\"\",\"Open\",F2-B2)"],
    ["GRM-2026-002", "2026-11-12", "SEA-SH", "Yes (Restricted)", "Escalated to PIU", "", "=IF(F3=\"\",\"Open\",F3-B3)"],
    ["GRM-2026-003", "2026-11-19", "E&S", "No", "Resolved", "2026-11-24", "=IF(F4=\"\",\"Open\",F4-B4)"],
    ["GRM-2026-004", "2026-12-02", "Service", "No", "In Progress", "", "=IF(F5=\"\",\"Open\",F5-B5)"],
], columns=[
    "Complaint_ID", "Date_Logged", "Category (E&S / SEA-SH / Service)",
    "Confidentiality_Flag", "Resolution_Status", "Date_Resolved", "Turnaround_Days"
])

it_training_df = pd.DataFrame([
    ["Device Inventory", "PIU-TAB-01", "Ward 6 Focal Point", "Samsung Galaxy Tab A9", "Active / Encrypted", "2026-11-01"],
    ["Device Inventory", "PIU-LAP-02", "Mechinagar PIU Office", "Lenovo ThinkPad E14", "Active / BitLocker On", "2026-11-01"],
    ["Bug Escalation", "TKT-104", "Ward 10 Enumerator", "KoboCollect offline sync timeout", "Resolved (Cleared cache & updated app)", "2026-11-18"],
    ["MIS Training", "TRN-001", "15 Ward Focal Points", "GBVIMS Classification & Data Privacy", "15/15 Attended (100%)", "2026-11-10"],
    ["MIS Training", "TRN-002", "OCMC & Safe House Staff", "SIMS Monthly Sync & Consent Protocol", "8/8 Attended (100%)", "2026-11-22"],
], columns=["Log_Type", "Reference_ID", "Assigned_To / Participants", "Asset_or_Topic", "Status / Outcome", "Date"])

# 6. Export & Style Multi-Tab Workbook
with pd.ExcelWriter(OUTPUT_XLSX, engine="openpyxl") as writer:
    ward_summary.to_excel(writer, sheet_name="SIMS_Ward_Summary", index=False)
    incident_summary.to_excel(writer, sheet_name="SIMS_Incident_Breakdown", index=False)
    referral_summary.to_excel(writer, sheet_name="SIMS_Referral_Pathways", index=False)
    anon_df.to_excel(writer, sheet_name="Anonymized_Clean_Cases", index=False)
    audit_df.to_excel(writer, sheet_name="Data_Quality_Audit_Log", index=False)
    grm_df.to_excel(writer, sheet_name="GRM_Logbook", index=False)
    it_training_df.to_excel(writer, sheet_name="IT_and_Training_Log", index=False)

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    for sheet_name, ws in writer.sheets.items():
        ws.freeze_panes = "A2"
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
        for col in ws.columns:
            max_len = max(len(str(c.value or "")) for c in col) + 4
            ws.column_dimensions[col[0].column_letter].width = min(max_len, 42)

print(f"Done! {len(anon_df)} valid consented cases synced; {len(audit_df)} flagged in Audit Log.")
print(f"Workbook saved to: {OUTPUT_XLSX}")