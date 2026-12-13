import pandas as pd

survey_rows = [
    {"type": "text", "name": "case_id", "label": "Case ID (e.g., MECH-2026-001)", "required": "yes", "relevant": "", "constraint": ""},
    {"type": "date", "name": "incident_date", "label": "Date of Incident", "required": "yes", "relevant": "", "constraint": ". <= today()"},
    {"type": "select_one wards", "name": "ward_no", "label": "Mechinagar Ward Number", "required": "yes", "relevant": "", "constraint": ""},
    {"type": "text", "name": "survivor_name", "label": "Survivor Full Name (PII - Confidential)", "required": "no", "relevant": "", "constraint": ""},
    {"type": "text", "name": "survivor_phone", "label": "Contact Phone Number (PII - Confidential)", "required": "no", "relevant": "", "constraint": ""},
    {"type": "select_one age_groups", "name": "age_group", "label": "Survivor Age Group", "required": "yes", "relevant": "", "constraint": ""},
    {"type": "select_one gbv_types", "name": "incident_type", "label": "GBVIMS Core Incident Type", "required": "yes", "relevant": "", "constraint": ""},
    {"type": "select_one yes_no", "name": "survivor_consent", "label": "Informed Consent Given for Data Sharing & Referral?", "required": "yes", "relevant": "", "constraint": ""},
    {"type": "select_one providers", "name": "service_provider", "label": "Primary Referral Service Provider", "required": "yes", "relevant": "${survivor_consent} = 'yes'", "constraint": ""},
    {"type": "select_one ref_status", "name": "referral_status", "label": "Referral Status", "required": "yes", "relevant": "${survivor_consent} = 'yes'", "constraint": ""},
]

choices_rows = (
    [{"list_name": "wards", "name": f"ward_{i}", "label": f"Ward {i}"} for i in range(1, 16)]
    + [
        {"list_name": "age_groups", "name": "under_18", "label": "Under 18"},
        {"list_name": "age_groups", "name": "18_24", "label": "18-24"},
        {"list_name": "age_groups", "name": "25_44", "label": "25-44"},
        {"list_name": "age_groups", "name": "45_plus", "label": "45+"},
        {"list_name": "gbv_types", "name": "rape", "label": "Rape"},
        {"list_name": "gbv_types", "name": "sexual_assault", "label": "Sexual Assault"},
        {"list_name": "gbv_types", "name": "physical_assault", "label": "Physical Assault"},
        {"list_name": "gbv_types", "name": "forced_marriage", "label": "Forced Marriage"},
        {"list_name": "gbv_types", "name": "denial_of_resources", "label": "Denial of Resources, Opportunities or Services"},
        {"list_name": "gbv_types", "name": "psychological_abuse", "label": "Psychological / Emotional Abuse"},
        {"list_name": "yes_no", "name": "yes", "label": "Yes"},
        {"list_name": "yes_no", "name": "no", "label": "No"},
        {"list_name": "providers", "name": "ocmc", "label": "OCMC (Hospital)"},
        {"list_name": "providers", "name": "safe_house", "label": "Safe House"},
        {"list_name": "providers", "name": "police", "label": "Nepal Police (WCSC)"},
        {"list_name": "providers", "name": "legal_aid", "label": "Legal Aid / Judicial Committee"},
        {"list_name": "ref_status", "name": "completed", "label": "Completed"},
        {"list_name": "ref_status", "name": "pending", "label": "Pending"},
        {"list_name": "ref_status", "name": "declined", "label": "Declined by Survivor"},
    ]
)

settings_rows = [{"form_title": "Mechinagar Municipal GBV Service & Referral Intake", "form_id": "mechinagar_gbv_intake_v1"}]

with pd.ExcelWriter("mechinagar_gbv_intake_xlsform.xlsx", engine="openpyxl") as writer:
    pd.DataFrame(survey_rows).to_excel(writer, sheet_name="survey", index=False)
    pd.DataFrame(choices_rows).to_excel(writer, sheet_name="choices", index=False)
    pd.DataFrame(settings_rows).to_excel(writer, sheet_name="settings", index=False)

print("Generated mechinagar_gbv_intake_xlsform.xlsx")