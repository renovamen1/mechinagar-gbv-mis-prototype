import pandas as pd

records = [
    # 1. Nepal Police Annual GBV Fact Sheet (Total: 21,465 cases)
    {"Dataset": "Nepal_Police_2025", "Category": "Incident_Type", "Subgroup": "Domestic Violence", "Value": 16510, "Unit": "Cases", "Source": "Nepal Police Annual GBV Fact Sheet (2025)"},
    {"Dataset": "Nepal_Police_2025", "Category": "Incident_Type", "Subgroup": "Rape / Sexual Assault", "Value": 2610, "Unit": "Cases", "Source": "Nepal Police Annual GBV Fact Sheet (2025)"},
    {"Dataset": "Nepal_Police_2025", "Category": "Incident_Type", "Subgroup": "Attempted Rape & Child Sexual Abuse", "Value": 945, "Unit": "Cases", "Source": "Nepal Police Annual GBV Fact Sheet (2025)"},
    {"Dataset": "Nepal_Police_2025", "Category": "Incident_Type", "Subgroup": "Polygamy / Child Marriage", "Value": 780, "Unit": "Cases", "Source": "Nepal Police Annual GBV Fact Sheet (2025)"},
    {"Dataset": "Nepal_Police_2025", "Category": "Incident_Type", "Subgroup": "Other GBV (Dowry, Witchcraft, Trafficking)", "Value": 620, "Unit": "Cases", "Source": "Nepal Police Annual GBV Fact Sheet (2025)"},

    # 2. NDHS 2022 (Prevalence & Help-Seeking among Women Age 15-49)
    {"Dataset": "NDHS_2022", "Category": "Prevalence", "Subgroup": "Lifetime Physical or Sexual Violence", "Value": 23.8, "Unit": "Percent", "Source": "NDHS 2022 (MoHP / New ERA / ICF)"},
    {"Dataset": "NDHS_2022", "Category": "Prevalence", "Subgroup": "Physical Violence (Since Age 15)", "Value": 22.7, "Unit": "Percent", "Source": "NDHS 2022 (MoHP / New ERA / ICF)"},
    {"Dataset": "NDHS_2022", "Category": "Prevalence", "Subgroup": "Sexual Violence (Lifetime)", "Value": 7.5, "Unit": "Percent", "Source": "NDHS 2022 (MoHP / New ERA / ICF)"},
    {"Dataset": "NDHS_2022", "Category": "Help_Seeking", "Subgroup": "Never Sought Help or Told Anyone", "Value": 61.3, "Unit": "Percent", "Source": "NDHS 2022 (MoHP / New ERA / ICF)"},
    {"Dataset": "NDHS_2022", "Category": "Help_Seeking", "Subgroup": "Sought Help to Stop Violence", "Value": 28.4, "Unit": "Percent", "Source": "NDHS 2022 (MoHP / New ERA / ICF)"},

    # 3. Provincial Hospital OCMC Referral & Service Trends
    {"Dataset": "OCMC_Trends", "Category": "Referral_Source", "Subgroup": "Nepal Police (WCSC)", "Value": 48.0, "Unit": "Percent", "Source": "Provincial Hospital OCMC Studies"},
    {"Dataset": "OCMC_Trends", "Category": "Referral_Source", "Subgroup": "Self / Family Walk-in", "Value": 26.0, "Unit": "Percent", "Source": "Provincial Hospital OCMC Studies"},
    {"Dataset": "OCMC_Trends", "Category": "Referral_Source", "Subgroup": "Safe House / NGO / Local Gov", "Value": 17.0, "Unit": "Percent", "Source": "Provincial Hospital OCMC Studies"},
    {"Dataset": "OCMC_Trends", "Category": "Referral_Source", "Subgroup": "Health Facility / Other", "Value": 9.0, "Unit": "Percent", "Source": "Provincial Hospital OCMC Studies"},
]

df = pd.DataFrame(records)
df.to_csv("nepal_public_gbv_indicators.csv", index=False)
print(f"Saved nepal_public_gbv_indicators.csv ({len(df)} rows)")