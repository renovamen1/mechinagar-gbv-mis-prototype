# Mechinagar Municipal GBVIMS / SIMS Operational Prototype & Nepal GBV Context Brief

An end-to-end Management Information System (MIS) prototype and public data analysis toolkit designed for municipal-level Gender-Based Violence (GBV) response, referral tracking, and SIMS reporting across **Mechinagar's 15 wards** (Koshi Province, Nepal).

> **Data Privacy Notice:** Raw, individual-level GBVIMS case records are strictly confidential and never public. This repository contains **zero real survivor data**. The operational pipeline uses **100% synthetic test records**, while the national context brief uses **aggregated, publicly published Nepal statistics**.

---

## Project Architecture

### 1. Operational MIS Prototype (Synthetic Data)
Demonstrates daily data-entry governance, privacy-by-design anonymization, and monthly SIMS synchronization:
* **KoboToolbox XLSForm (`01_build_xlsform.py` → `mechinagar_gbv_intake_xlsform.xlsx`):** 10-field municipal intake form aligned with the 6 core GBVIMS incident types (*Rape, Sexual Assault, Physical Assault, Forced Marriage, Denial of Resources, Psychological Abuse*), Mechinagar Wards 1–15, informed consent skip logic, and date constraints.
* **Validation, Anonymization & SIMS Sync (`02_gbv_mis_pipeline.py` → `SIMS_Ready_Monthly_Summary.xlsx`):**
  * **Automated Data Quality Audit (`Data_Quality_Audit_Log`):** Quarantines records with missing required fields, duplicate Case IDs, invalid/future incident dates, or missing survivor consent.
  * **PII Stripping & Hashing (`Anonymized_Clean_Cases`):** Drops all personally identifiable fields (`survivor_name`, `survivor_phone`) and replaces raw Case IDs with salted SHA-256 hashes (`MECH-ANON-XXXXXXXX`).
  * **SIMS-Ready Aggregations:** Outputs non-identifiable summary tables by Ward, GBVIMS Incident Type, and Referral Pathway (`OCMC`, `Safe House`, `Nepal Police WCSC`, `Legal Aid`).
  * **Operational Trackers:** Includes a structured **GRM Logbook** (with automated turnaround-day formulas and SEA-SH confidentiality flags) and an **IT & Training Log** (PIU device inventory, bug escalation, and frontline MIS training attendance).

### 2. Public Nepal GBV Context Analysis (Verified Public Data)
Structures aggregated national and provincial indicators (`03_build_public_nepal_gbv_data.py` → `nepal_public_gbv_indicators.csv`) and generates stakeholder-ready visuals (`04_generate_gbv_factsheet.py`):
* **1-Page Context Fact-Sheet:** [`Nepal_GBV_Context_FactSheet.pdf`](Nepal_GBV_Context_FactSheet.pdf)

![Nepal GBV Context Fact-Sheet](Nepal_GBV_Context_FactSheet.png)

---

## Repository Structure

```text
mechinagar-gbv-mis-prototype/
├── 01_build_xlsform.py                 # Generates KoboToolbox-ready XLSForm
├── 02_gbv_mis_pipeline.py              # QA audit, PII anonymization, SIMS sync & GRM/IT workbook
├── 03_build_public_nepal_gbv_data.py   # Compiles verified public Nepal GBV indicators CSV
├── 04_generate_gbv_factsheet.py        # Generates standalone PNG charts + 1-page PDF/PNG Fact-Sheet
├── mechinagar_gbv_intake_xlsform.xlsx  # Deployable KoboToolbox XLSForm
├── kobo_raw_export.csv                 # Synthetic KoboToolbox export (for pipeline testing)
├── SIMS_Ready_Monthly_Summary.xlsx     # Multi-tab output workbook (SIMS, Audit, GRM, IT/Training)
├── nepal_public_gbv_indicators.csv     # Public Nepal GBV dataset
├── Nepal_GBV_Context_FactSheet.pdf     # 1-page stakeholder brief
├── Nepal_GBV_Context_FactSheet.png     # Fact-sheet preview image
├── chart_1_police_cases.png            # Nepal Police reported GBV breakdown
├── chart_2_ndhs_prevalence.png         # NDHS 2022 prevalence & help-seeking gap
├── chart_3_ocmc_referrals.png          # Provincial OCMC referral pathways
└── README.md