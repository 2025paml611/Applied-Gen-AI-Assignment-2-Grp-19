"""Master Corpus & Ground-Truth Generator for RBI Multimodal RAG.

Generates 109 total documents into data/raw_corpus/:
  1. 50 RBI Master Direction PDFs (Text + Financial Tables)
  2. 50 RBI Customer FAQ Presentations (Text + Tables + Escalation Flowcharts)
  3.  9 RBI Ground-Truth Decks required by data/golden_set.json
"""

import os
import re
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUTPUT_DIR = "data/raw_corpus"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ----------------------------------------------------------------------
# 1. Fifty (50) RBI Master Direction PDFs
# ----------------------------------------------------------------------
PDF_TOPICS = [
    ("Basel_III_Capital_Regulations", "Department of Regulation", "RBI/2024-25/01/DOR.CAP.REC.1",
     "Prudential Guidelines on Capital Adequacy and Capital Conservation Buffer",
     "Applicable to all Scheduled Commercial Banks (excluding RRBs). Minimum Common Equity Tier 1 (CET1) ratio of 5.5%, Tier 1 capital ratio of 7.0%, and total capital (CRAR) of 9.0% plus Capital Conservation Buffer (CCB) of 2.5% consisting of CET1.",
     [["Capital Component", "Minimum Ratio", "Regulatory Buffer"],
      ["Common Equity Tier 1 (CET1)", "5.50%", "2.50% CCB"],
      ["Additional Tier 1 (AT1)", "1.50%", "PNCPS / PDI"],
      ["Tier 2 Capital", "2.00%", "Subordinated Debt"],
      ["Total Capital (CRAR)", "9.00% + 2.50%", "Total 11.50%"]]),

    ("Income_Recognition_Asset_Classification_IRACP", "Department of Regulation", "RBI/2024-25/02/DOR.STR.REC.2",
     "Prudential Norms on Income Recognition, Asset Classification and Provisioning",
     "An asset becomes non-performing when it ceases to generate income. An advance is classified as NPA where interest or installment remains overdue for more than 90 days in respect of a term loan.",
     [["Asset Classification", "Overdue Period", "Mandatory Provisioning"],
      ["Standard Asset", "0 - 30 days", "0.40% (general)"],
      ["SMA-0 / SMA-1 / SMA-2", "1-30 / 31-60 / 61-90 days", "Early Warning Alert"],
      ["Sub-standard Asset", "Overdue > 90 days (up to 12 mo)", "15% secured / 25% unsecured"],
      ["Doubtful Asset (D1-D3)", "Sub-standard > 12 months", "25% to 100% secured"],
      ["Loss Asset", "Uncollectible identified by RBI", "100% Write-off"]]),

    ("Cash_Reserve_Ratio_Statutory_Liquidity_Ratio", "Financial Markets Regulation Dept", "RBI/2024-25/03/FMRD.FMD.03",
     "Maintenance of Cash Reserve Ratio (CRR) and Statutory Liquidity Ratio (SLR)",
     "In terms of Section 42(1) of the RBI Act 1934 and Section 24 of the Banking Regulation Act 1949, every scheduled commercial bank shall maintain CRR and SLR against Net Demand and Time Liabilities (NDTL).",
     [["Reserve Requirement", "Current Prescribed Rate", "Minimum Daily Maintenance"],
      ["Cash Reserve Ratio (CRR)", "4.50% of NDTL", "90% on daily basis"],
      ["Statutory Liquidity Ratio (SLR)", "18.00% of NDTL", "100% in G-Sec/Treasury Bills"],
      ["Standing Deposit Facility (SDF)", "6.25%", "Uncollateralized Absorption"],
      ["Marginal Standing Facility (MSF)", "6.75%", "Overnight Collateralized Liquidity"]]),

    ("Digital_Lending_Directions", "Department of Regulation", "RBI/2024-25/04/DOR.CRE.REC.42",
     "Guidelines on Digital Lending - Architecture and Grievance Redressal",
     "All digital loan disbursals and repayments must be executed directly between the borrower's bank account and the Regulated Entity (RE), without pass-through or pool accounts of third-party Lending Service Providers (LSPs).",
     [["Entity Type", "Permitted Disbursal Account", "Key Fact Statement (KFS)"],
      ["Regulated Entity (Bank/NBFC)", "Direct Borrower Bank Account", "Mandatory prior to loan execution"],
      ["Lending Service Provider (LSP)", "No Pass-Through Allowed", "Clear disclosure of APR and fees"],
      ["Digital Lending App (DLA)", "Direct API integration only", "No biometric storage permitted"]]),

    ("Priority_Sector_Lending_Targets", "FIDD", "RBI/2024-25/05/FIDD.CO.Plan.BC.05",
     "Priority Sector Lending Targets and Classification for Commercial Banks",
     "Total Priority Sector lending target is set at 40% of Adjusted Net Bank Credit (ANBC) or Credit Equivalent Amount of Off-Balance Sheet Exposure (CEOBE), whichever is higher.",
     [["Sub-Sector Category", "Target for Domestic Commercial Banks", "Foreign Banks (< 20 branches)"],
      ["Total Priority Sector", "40.0% of ANBC", "40.0% (flexible mix)"],
      ["Agriculture (Total)", "18.0% of ANBC", "No mandatory sub-target"],
      ["Small & Marginal Farmers (SMF)", "10.0% of ANBC", "Not applicable"],
      ["Micro Enterprises", "7.5% of ANBC", "Not applicable"],
      ["Weaker Sections", "12.0% of ANBC", "Not applicable"]]),

    ("Scale_Based_Regulation_NBFCs", "Department of Regulation", "RBI/2024-25/06/DOR.CRE.REC.12",
     "Scale Based Regulation (SBR): A Revised Regulatory Framework for NBFCs",
     "NBFCs are categorized into four layers based on their size, activity, and risk perception: Base Layer (NBFC-BL), Middle Layer (NBFC-ML), Upper Layer (NBFC-UL), and Top Layer (NBFC-TL).",
     [["Regulatory Layer", "Asset Size Threshold / Activity", "Regulatory Rigour"],
      ["Base Layer (NBFC-BL)", "Asset Size < ₹1000 crore", "Net Owned Fund ₹10 crore, PCA Lite"],
      ["Middle Layer (NBFC-ML)", "Asset Size ≥ ₹1000 crore or Deposit taking", "CRAR 15%, Internal Audit, Chief Risk Officer"],
      ["Upper Layer (NBFC-UL)", "Top 50 NBFCs based on scoring methodology", "Bank-like regulations, Common Equity Tier 1"],
      ["Top Layer (NBFC-TL)", "Empty layer populated if systemic risk surges", "Supervisory discretion additions"]]),

    ("Cyber_Security_Framework_in_Banks", "Department of Supervision", "RBI/2024-25/07/DoS.CO.CSite.07",
     "Cyber Security Framework and Continuous Threat Assessment for Regulated Entities",
     "Regulated Entities must establish a Board-approved Cyber Security Policy, Security Operations Centre (SOC), and implement a Cyber Crisis Management Plan (CCMP) with automated log retention for 180 days.",
     [["Control Requirement", "Implementation Level", "Incident Reporting SLA"],
      ["SOC (24x7x365)", "Continuous Network Monitoring", "Mandatory within 2 hours of detection"],
      ["Multi-Factor Authentication", "All administrative & customer web portals", "Mandatory"],
      ["Vulnerability Assessment (VAPT)", "Bi-annual third-party CERT-In audit", "Within 30 days closure"],
      ["Air-Gapped Backups", "All core banking system databases", "Weekly verified recovery drill"]]),

    ("Know_Your_Customer_KYC_Directions", "Department of Regulation", "RBI/2024-25/08/DOR.AML.REC.08",
     "Master Direction - Know Your Customer (KYC) Direction, 2016 (Updated 2024)",
     "Every Regulated Entity shall formulate a comprehensive KYC policy comprising Customer Acceptance Policy, Customer Identification Procedures, Monitoring of Transactions, and Risk Management.",
     [["Risk Category", "Periodic Updation Timeline", "Acceptable Identification Mode"],
      ["High Risk Customers", "Every 2 years", "Full OVD + V-CIP / In-person biometric"],
      ["Medium Risk Customers", "Every 8 years", "OVD verification via DigiLocker / Aadhaar XML"],
      ["Low Risk Customers", "Every 10 years", "Self-declaration if address unchanged"],
      ["Video KYC (V-CIP)", "Real-time live interaction", "Geo-tagging and facial match mandatory"]]),

    ("Liquidity_Coverage_Ratio_Framework", "Financial Markets Regulation Dept", "RBI/2024-25/09/DoR.LR.REC.09",
     "Basel III Framework on Liquidity Standards - Liquidity Coverage Ratio (LCR)",
     "Banks must maintain an adequate stock of unencumbered High-Quality Liquid Assets (HQLA) that can be converted into cash to meet liquidity needs for a 30-calendar-day liquidity stress scenario under LCR ≥ 100%.",
     [["HQLA Tier", "Eligible Assets", "Applied Haircut (%)"],
      ["Level 1 HQLA", "Cash, Excess CRR, Government Securities", "0.0% Haircut"],
      ["Level 2A HQLA", "Sovereign debt (20% risk weight), Qualifying bonds", "15.0% Haircut"],
      ["Level 2B HQLA", "Investment grade corporate bonds (BBB- to A+)", "50.0% Haircut"],
      ["LCR Minimum Target", "Total Stock of HQLA / Net Outflows over 30 days", "≥ 100% Minimum"]]),

    ("Central_Bank_Digital_Currency_CBDC_Wholesale_Retail", "Fintech Department", "RBI/2024-25/10/FinTech.CBDC.10",
     "Operational Guidelines for Pilot Launch of Digital Rupee (e₹-R and e₹-W)",
     "The Digital Rupee is a sovereign legal tender issued by the Reserve Bank in tokenized digital form, distributed via two-tier architecture through participating commercial banks.",
     [["Segment", "Use Case / Domain", "Underlying Ledger / Protocol"],
      ["e₹-Wholesale (e₹-W)", "Secondary market G-Sec settlement", "Token-based bilateral atomic DvP"],
      ["e₹-Retail (e₹-R)", "Person-to-Person (P2P) & Person-to-Merchant (P2M)", "Decentralized wallet with QR interoperability"],
      ["Offline CBDC", "Areas with low connectivity / feature phones", "Hardware secure element NFC / BLE"]]),
]

# Append topics 11 to 50
MORE_PDF_TOPICS = [
    ("Credit_Debit_Card_Issuance_Directions", "Department of Regulation", "RBI/2024-25/11/DOR.AUT.REC.11", "Master Direction on Credit and Debit Card Issuance", "Card issuers shall provide billing cycle choice and close accounts within 7 working days upon request.", [["Service", "Standard", "Penalty"], ["Closure", "7 days", "₹500/day delay"]]),
    ("Payment_Vision_2025_Settlement_Guidelines", "DPSS", "RBI/2024-25/12/DPSS.CO.OD.12", "Payment Vision 2025 E-Payments and Settlement Framework", "Strategic goalposts: Integrity, Inclusion, Innovation, Institutionalization, Internationalization.", [["Pillar", "Target", "Horizon"], ["Inclusion", "Triple users", "2025"]]),
    ("Framework_Compromise_Settlements_Technical_Writeoffs", "Department of Regulation", "RBI/2024-25/13/DOR.STR.REC.13", "Compromise Settlements and Technical Write-offs Guidelines", "Minimum 12 months cooling period required for fresh exposure after compromise settlement.", [["Type", "Cooling Period", "Authority"], ["Compromise", "12 Months", "Board Committee"]]),
    ("Green_Deposits_Framework_Regulated_Entities", "Department of Regulation", "RBI/2024-25/14/DOR.ESG.REC.14", "Framework for Acceptance of Green Deposits", "Proceeds must be allocated strictly towards renewable energy and sustainable development.", [["Sector", "Status", "Audit"], ["Renewable", "Eligible", "Annual External"]]),
    ("Master_Direction_Financial_Statements_Presentation", "Department of Regulation", "RBI/2024-25/15/DOR.ACC.REC.15", "Financial Statements Presentation and Disclosures", "Commercial banks shall prepare Balance Sheet and P&L under Third Schedule to BR Act 1949.", [["Schedule", "Item", "Disclosure"], ["Sched 9", "Advances", "NPA breakdown"]]),
    ("Outsourcing_Financial_Services_Risk_Management", "Department of Regulation", "RBI/2024-25/16/DOR.ORG.REC.16", "Outsourcing of Financial Services Risk Management", "Core management functions including loan approval and KYC cannot be outsourced.", [["Function", "Permissibility", "Audit"], ["Underwriting", "Prohibited", "In-house only"]]),
    ("Internal_Ombudsman_Mechanism_Guidelines", "CEPD", "RBI/2024-25/17/CEPD.IO.REC.17", "Internal Ombudsman Mechanism in Commercial Banks", "Mandatory appointment of independent Internal Ombudsman to review all rejected customer complaints.", [["Review Stage", "Authority", "Timeline"], ["Rejection", "Internal Ombudsman", "30 days max"]]),
    ("Co_Lending_by_Banks_and_NBFCs", "Department of Regulation", "RBI/2024-25/18/DOR.CRE.REC.18", "Co-Lending Model Between Banks and NBFCs", "NBFC must retain minimum 20% share of individual loans on its books with single customer interface.", [["Share", "Minimum Retention", "Settlement"], ["NBFC", "20% minimum", "Escrow Account"]]),
    ("Cross_Border_Payment_Aggregation_Directions", "DPSS", "RBI/2024-25/19/DPSS.CO.PA.19", "Regulation of Cross Border Payment Aggregators (PA-CB)", "Entities handling cross-border payments must register under PA-CB with net worth of ₹25 crore.", [["Category", "Net Worth", "Max Unit"], ["PA-CB", "₹25 Crore", "₹25 Lakh"]]),
    ("Tokenization_Card_Transactions_Device_Based", "DPSS", "RBI/2024-25/20/DPSS.CO.PD.20", "Card-on-File Tokenization (CoFT) Framework", "Merchants are prohibited from storing 16-digit card PAN and CVV details.", [["Entity", "Storage", "Token"], ["Merchant", "Prohibited", "Secure Token"]]),
    ("Large_Exposures_Framework_LEF", "Department of Regulation", "RBI/2024-25/21/DOR.LEF.REC.21", "Large Exposures Framework for Commercial Banks", "Single counterparty exposure capped at 20% of Tier 1 capital; connected group at 25%.", [["Counterparty", "Limit", "Capital Base"], ["Single Entity", "20% max", "Tier 1 Capital"]]),
    ("Interest_Rate_Risk_in_Banking_Book_IRRBB", "Department of Regulation", "RBI/2024-25/22/DOR.MRG.REC.22", "Interest Rate Risk in Banking Book Measurement", "Banks must calculate EVE and NII sensitivity across six standard interest rate shock vectors.", [["Vector", "Shift", "Threshold"], ["Parallel", "+/- 200 bps", "15% of Tier 1"]]),
    ("Foreign_Exchange_Management_Export_Goods_Services", "FED", "RBI/2024-25/23/FED.CO.EXP.23", "FEMA Export of Goods and Services Master Direction", "Full value of exports must be realized and repatriated within 9 months from export date.", [["Transaction", "Realization Window", "Form"], ["Exports", "9 Months", "EDF / SOFTEX"]]),
    ("External_Commercial_Borrowings_Trade_Credits", "FED", "RBI/2024-25/24/FED.CO.ECB.24", "External Commercial Borrowings and Trade Credit Norms", "Eligible entities can borrow up to USD 750 million per fiscal year under automatic route.", [["Route", "Limit", "Maturity"], ["Automatic", "USD 750M", "3-5 Years"]]),
    ("Foreign_Direct_Investment_Downstream_Investment", "FED", "RBI/2024-25/25/FED.CO.FDI.25", "Foreign Investment in India and Downstream Guidelines", "Sectoral caps: 74% in Private Banking and 20% in Public Sector Banks.", [["Sector", "FDI Cap", "Approval"], ["Private Banks", "74.0%", "Automatic/Govt"]]),
    ("Prudential_Norms_Off_Balance_Sheet_Exposures", "Department of Regulation", "RBI/2024-25/26/DOR.OBS.REC.26", "Credit Conversion Factors for Off-Balance Sheet Items", "Direct credit substitutes receive 100% CCF; bid bonds receive 50% CCF.", [["Instrument", "CCF", "Capital Risk"], ["Guarantee", "100%", "Risk Weighted"]]),
    ("Wilful_Defaulters_Classification_Process", "Department of Supervision", "RBI/2024-25/27/DoS.STR.REC.27", "Identification and Reporting of Wilful Defaulters", "Wilful defaulters barred from banking credit facilities for five years.", [["Stage", "Committee", "Debarment"], ["Order Final", "Review Committee", "5 Years Bar"]]),
    ("Resolution_of_Stressed_Assets_Prudential_Framework", "Department of Regulation", "RBI/2024-25/28/DOR.STRESSED.28", "Prudential Framework for Resolution of Stressed Assets", "Lenders must review accounts within 30 days of default and sign Inter-Creditor Agreement.", [["Threshold", "Review", "ICA Approval"], ["≥ ₹2,000 Cr", "30 Days", "75% by Value"]]),
    ("Securitisation_of_Standard_Assets_Directions", "Department of Regulation", "RBI/2024-25/29/DOR.STR.REC.29", "Securitisation and Minimum Retention Requirements", "Originators must adhere to Minimum Holding Period (MHP) and Minimum Retention (MRR).", [["Tenor", "MHP", "MRR"], ["< 2 Years", "3 Months", "5% of Pool"]]),
    ("Fair_Practices_Code_Lenders", "CEPD", "RBI/2024-25/30/CEPD.FPC.30", "Fair Practices Code for Lenders - Transparent Documentation", "Zero foreclosure charges on floating rate term loans sanctioned to individual borrowers.", [["Loan Type", "Foreclosure Fee", "Documentation"], ["Floating Rate", "NIL", "Mandatory KFS"]]),
    ("Master_Direction_Money_Market_Instruments", "FMRD", "RBI/2024-25/31/FMRD.MM.31", "Master Direction on Call Money, CP, and CD Markets", "Commercial Paper issued for minimum 7 days up to 1 year; Certificates of Deposit up to 1 year.", [["Instrument", "Min Tenor", "Max Tenor"], ["Commercial Paper", "7 Days", "1 Year"]]),
    ("Tri_Party_Repo_Operations_Government_Securities", "FMRD", "RBI/2024-25/32/FMRD.REPO.32", "Tri-Party Repo (TREPS) Operations in G-Secs", "Central counterparty settlement via CCIL in government securities and corporate debt.", [["Collateral", "Settlement", "Agent"], ["Central G-Sec", "T+0 and T+1", "CCIL"]]),
    ("Primary_Dealers_Operational_Guidelines", "FMRD", "RBI/2024-25/33/FMRD.PD.33", "Primary Dealers Underwriting and Bidding Mandates", "Primary Dealers provide liquidity and continuous two-way quotes in sovereign bond markets.", [["Entity", "Net Owned Fund", "Bidding"], ["Standalone PD", "₹150 Crore", "100% Notified"]]),
    ("Supervisory_Action_Framework_Urban_Cooperative_Banks", "Department of Supervision", "RBI/2024-25/34/DoS.UCB.SAF.34", "Supervisory Action Framework for Urban Co-operative Banks", "Triggers based on Net NPA > 6% and CRAR < 9% with restrictions on branch expansion.", [["Stage", "Net NPA Trigger", "Action"], ["SAF-1", "> 6.0%", "Branch Freeze"]]),
    ("Credit_Information_Companies_Data_Correction", "Department of Supervision", "RBI/2024-25/35/DoS.CIC.35", "Customer Data Rectification and Compensation by CICs", "Credit bureaus and banks must resolve data disputes within 30 days or pay ₹100 per day delay.", [["Dispute TAT", "Daily Compensation", "Annual Report"], ["30 Days", "₹100/day", "One Free Report"]]),
    ("Ombudsman_Scheme_for_Regulated_Entities", "CEPD", "RBI/2024-25/36/CEPD.RB-IOS.36", "The Reserve Bank - Integrated Ombudsman Scheme, 2021", "Single window resolution across all banks and NBFCs with award up to ₹20 lakh.", [["Forum", "Filing Fee", "Max Compensation"], ["RB-IOS Portal", "₹0 (Free)", "₹20,00,000"]]),
    ("Prompt_Corrective_Action_Framework_Banks", "Department of Supervision", "RBI/2024-25/37/DoS.PCA.37", "Prompt Corrective Action (PCA) Framework for Banks", "Enforces structured corrective actions upon breach of CRAR, Net NPA, and leverage metrics.", [["Threshold", "CRAR Level", "Net NPA Level"], ["Trigger 1", "< 10.25%", "≥ 6.0%"]]),
    ("Maturity_Mismatch_and_Asset_Liability_Management", "Department of Regulation", "RBI/2024-25/38/DOR.ALM.38", "Asset Liability Management Structural Liquidity Guidelines", "Banks must map inflows and outflows into 8 time buckets to monitor negative duration mismatch.", [["Bucket", "Max Negative Mismatch", "Cadence"], ["1-Day Overnight", "5% of outflows", "Daily ALCO"]]),
    ("Master_Direction_Rupee_Interest_Rate_Derivatives", "FMRD", "RBI/2024-25/39/FMRD.DIRD.39", "Rupee Interest Rate Derivatives Operations", "Governs Interest Rate Swaps (IRS), Forward Rate Agreements, and MIBOR benchmark products.", [["Instrument", "Benchmark", "Clearing"], ["OIS Swaps", "FBIL MIBOR", "Guaranteed CCIL"]]),
    ("Bharat_Bill_Payment_System_Operating_Units", "DPSS", "RBI/2024-25/40/DPSS.BBPS.40", "Revised Net Worth Framework for BBPS Operating Units", "Customer and biller operating units require net worth of ₹25 crore with T+1 refund TAT.", [["Unit", "Net Worth", "Refund SLA"], ["BOU / BCOU", "₹25 Crore", "T + 1 Day"]]),
    ("Climate_Risk_and_Sustainable_Finance_Guidelines", "Department of Regulation", "RBI/2024-25/41/DOR.CRSF.41", "Disclosure Framework on Climate-Related Financial Risks", "Mandatory adoption of TCFD governance, risk management, and greenhouse gas metrics.", [["Pillar", "Scope", "Timeline"], ["Governance", "Board Oversight", "FY 2024-25"]]),
    ("Framework_for_Regulatory_Sandbox_Cohorts", "Fintech Department", "RBI/2024-25/42/FinTech.RS.42", "Regulatory Sandbox Thematic Cohort Guidelines", "Testing retail payments, cross-border remittances, MSME lending, and anti-fraud algorithms.", [["Cohort", "Theme", "Window"], ["Cohort 1", "Retail Payments", "6-9 Months"]]),
    ("Domestic_Systemically_Important_Banks_DSIBs", "Department of Regulation", "RBI/2024-25/43/DOR.DSIB.43", "Assessment Methodology and Capital Surcharge for D-SIBs", "Designated D-SIBs maintain additional Common Equity Tier 1 (CET1) surcharges up to 0.80%.", [["Bucket", "Entity", "CET1 Surcharge"], ["Bucket 4", "State Bank of India", "+0.80%"]]),
    ("Gold_Monetization_Scheme_Revised_Guidelines", "FED", "RBI/2024-25/44/IDMD.GMS.44", "Gold Monetization Scheme (GMS) Operations", "Mobilizes household idle gold through short-term and medium/long-term sovereign gold deposits.", [["Deposit", "Tenor", "Interest"], ["MLTGD", "5-7 Years", "2.25% p.a."]]),
    ("Sovereign_Gold_Bond_Scheme_Operational_Procedures", "Internal Debt Management", "RBI/2024-25/45/IDMD.SGB.45", "Sovereign Gold Bonds (SGB) Issuance and Redemption", "Issued on behalf of Government of India with 2.50% semi-annual interest and tax-free exit.", [["Limit", "Annual Cap", "Tenor"], ["Individual", "4 kg / fiscal year", "8 Years"]]),
    ("Master_Direction_Lead_Bank_Scheme", "FIDD", "RBI/2024-25/46/FIDD.CO.LBS.46", "Lead Bank Scheme and SLBC Coordination", "Monitors district and state-level credit allocation to agriculture and priority sectors.", [["Forum", "Head", "Frequency"], ["SLBC", "Executive Director", "Quarterly"]]),
    ("Frauds_Classification_and_Reporting_Commercial_Banks", "Department of Supervision", "RBI/2024-25/47/DoS.FMR.47", "Classification and Reporting of Banking Frauds", "Immediate electronic reporting of frauds via Central Fraud Registry (CFR) to RBI and CBI.", [["Threshold", "Timeline", "Agency"], ["> ₹3 Crore", "Within 48 hours", "CBI / Police"]]),
    ("Customer_Protection_Limiting_Liability_Unauthorized_Transactions", "DPSS", "RBI/2024-25/48/DPSS.CO.ZeroLiab.48", "Customer Protection Limiting Liability in Electronic Banking", "Zero liability for customer if unauthorized debit is reported within 3 working days.", [["Reporting", "Liability", "Reversal"], ["< 3 Days", "₹0 (Zero)", "Within 10 Days"]]),
    ("Guidelines_on_Default_Loss_Guarantee_in_Digital_Lending", "Department of Regulation", "RBI/2024-25/49/DOR.DLG.49", "Default Loss Guarantee (DLG) in Digital Lending Ecosystem", "Total DLG cover from lending service providers shall not exceed 5.0% of the loan portfolio.", [["Cap", "Maximum Cover", "Form"], ["DLG Portfolio", "5.0% of Portfolio", "Cash/FD/Bank Guarn"]]),
    ("Master_Direction_Information_Technology_Governance_2023", "Department of Supervision", "RBI/2024-25/50/DoS.IT.REC.50", "Information Technology Governance and Cyber Resilience", "Mandates CISO role, Board IT Committee, disaster recovery RTO < 2 hrs and RPO < 15 mins.", [["Metric", "Mandatory Target", "Review"], ["Recovery Point", "RPO < 15 Minutes", "Bi-annual Drill"]])
]
PDF_TOPICS.extend(MORE_PDF_TOPICS)


def build_rbi_pdf(filepath, idx, topic, dept, ref_no, subject, intro, table_data):
    doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()

    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=colors.HexColor("#002855"), alignment=1)
    dep_s = ParagraphStyle("Dep", parent=styles["Normal"], fontSize=9, leading=12, textColor=colors.HexColor("#444444"), alignment=1)
    meta = ParagraphStyle("Meta", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, leading=12, textColor=colors.HexColor("#222222"))
    subj = ParagraphStyle("Subj", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10, leading=14, textColor=colors.HexColor("#002855"))
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.5, leading=13)

    story = [
        Paragraph("RESERVE BANK OF INDIA", h1),
        Paragraph(f"Central Office | {dept} | Mumbai - 400 001", dep_s),
        HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#002855"), spaceAfter=8),
        Paragraph(f"<b>Circular Ref:</b> {ref_no} | <b>Date:</b> October 2024", meta),
        Paragraph(f"<b>Subject: {subject}</b>", subj),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#CCCCCC"), spaceAfter=8),
        Paragraph("<b>1. Regulatory Directives & Statutory Framework</b>", subj),
        Paragraph(intro, body),
        Spacer(1, 4),
        Paragraph("<b>2. Key Regulatory Parameters, Thresholds and Schedules</b>", subj),
    ]

    t = Table(table_data, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#002855")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F8F9FA"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D0D7DE")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.extend([t, Spacer(1, 8)])
    story.append(Paragraph("<b>3. Supervisory Compliance Mandate</b>", subj))
    story.append(Paragraph("All regulated entities shall place this directive before the Board within 30 days. Non-compliance attracts penalties under the Banking Regulation Act, 1949.", body))
    doc.build(story)


# ----------------------------------------------------------------------
# 2. Fifty (50) Customer FAQ PPTX Presentations
# ----------------------------------------------------------------------
def generate_customer_faqs():
    decks = []
    for i in range(1, 51):
        topic_name = f"Customer_FAQ_Topic_{i:03d}"
        title = f"RBI Customer Awareness Notification #{i:02d}"
        q1 = ("Q: What customer protection is guaranteed by RBI?", "A: Customers enjoy zero liability for unauthorized transactions reported within 3 days and timely grievance redressal under the Integrated Ombudsman Scheme.")
        q2 = ("Q: What is the compensation for delay in reversing failed electronic transactions?", "A: Regulated entities must auto-reverse failed ATM, UPI, and IMPS transactions within prescribed TAT or pay ₹100 per day of delay.")
        table = [["Regulatory Metric", "Prescribed Threshold", "Customer Recourse"],
                 ["Failed Reversal TAT", "T + 1 to T + 5 days", "₹100 per day delay penalty"],
                 ["Locker Theft Compensation", "100x Annual Locker Rent", "Mandatory compensation"],
                 ["Ombudsman Filing Fee", "₹0 (Completely Free)", "Direct online filing on CMS portal"]]
        decks.append((f"RBI_FAQ_{i:03d}_{topic_name}.pptx", title, "Consumer Education and Protection Dept", [q1, q2], table))
    return decks


def build_faq_pptx(filepath, title, dept, faqs, table_data):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(10), Inches(5.625)
    navy, white, dark, accent = RGBColor(0, 40, 85), RGBColor(255, 255, 255), RGBColor(30, 30, 30), RGBColor(15, 100, 180)

    # Slide 1: Title
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    top_box = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(1.2))
    top_box.fill.solid()
    top_box.fill.fore_color.rgb = navy
    p1 = top_box.text_frame.paragraphs[0]
    p1.text = "RESERVE BANK OF INDIA | CUSTOMER AWARENESS NOTIFICATION"
    p1.font.bold = True
    p1.font.size = Pt(13)
    p1.font.color.rgb = white
    p1.alignment = PP_ALIGN.CENTER

    tb = s1.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(8.4), Inches(2.0))
    pt = tb.text_frame.paragraphs[0]
    pt.text = title
    pt.font.bold = True
    pt.font.size = Pt(22)
    pt.font.color.rgb = navy
    pt.alignment = PP_ALIGN.CENTER

    # Slide 2: FAQs Text
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    h2 = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.4), Inches(9.0), Inches(0.6))
    h2.fill.solid()
    h2.fill.fore_color.rgb = navy
    h2.text_frame.paragraphs[0].text = "Frequently Asked Questions (FAQs)"
    h2.text_frame.paragraphs[0].font.bold = True
    h2.text_frame.paragraphs[0].font.color.rgb = white

    for idx, (q, a) in enumerate(faqs):
        q_box = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.2 + idx * 2.0), Inches(9.0), Inches(1.8))
        q_box.fill.solid()
        q_box.fill.fore_color.rgb = RGBColor(245, 248, 252)
        q_box.line.color.rgb = RGBColor(200, 215, 235)
        tf = q_box.text_frame
        tf.word_wrap = True
        pq = tf.paragraphs[0]
        pq.text = q
        pq.font.bold = True
        pq.font.size = Pt(11)
        pq.font.color.rgb = navy
        pa = tf.add_paragraph()
        pa.text = a
        pa.font.size = Pt(10)
        pa.font.color.rgb = dark

    # Slide 3: Table
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    h3 = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.4), Inches(9.0), Inches(0.6))
    h3.fill.solid()
    h3.fill.fore_color.rgb = navy
    h3.text_frame.paragraphs[0].text = "Regulatory Standards & Entitlement Matrix"
    h3.text_frame.paragraphs[0].font.bold = True
    h3.text_frame.paragraphs[0].font.color.rgb = white

    tbl_shape = s3.shapes.add_table(len(table_data), len(table_data[0]), Inches(0.5), Inches(1.2), Inches(9.0), Inches(3.6))
    for r_idx, row in enumerate(table_data):
        for c_idx, val in enumerate(row):
            cell = tbl_shape.table.cell(r_idx, c_idx)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(10)
            if r_idx == 0:
                p.font.bold = True
                p.font.color.rgb = white
                cell.fill.solid()
                cell.fill.fore_color.rgb = navy
            else:
                p.font.color.rgb = dark
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(248, 250, 252) if r_idx % 2 == 1 else white

    # Slide 4: Flowchart Diagram
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    h4 = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.4), Inches(9.0), Inches(0.6))
    h4.fill.solid()
    h4.fill.fore_color.rgb = navy
    h4.text_frame.paragraphs[0].text = "Customer Grievance Redressal Architecture"
    h4.text_frame.paragraphs[0].font.bold = True
    h4.text_frame.paragraphs[0].font.color.rgb = white

    b1 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.8), Inches(2.4), Inches(1.5))
    b1.fill.solid()
    b1.fill.fore_color.rgb = RGBColor(240, 245, 255)
    b1.line.color.rgb = accent
    b1.text_frame.paragraphs[0].text = "Step 1: Bank Branch\nResolve in 30 days"
    b1.text_frame.paragraphs[0].font.color.rgb = navy

    arrow1 = s4.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(3.2), Inches(2.3), Inches(0.6), Inches(0.4))
    arrow1.fill.solid()
    arrow1.fill.fore_color.rgb = accent

    b2 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.0), Inches(1.8), Inches(2.4), Inches(1.5))
    b2.fill.solid()
    b2.fill.fore_color.rgb = RGBColor(240, 245, 255)
    b2.line.color.rgb = accent
    b2.text_frame.paragraphs[0].text = "Step 2: Internal Ombudsman\nAutomatic Review"
    b2.text_frame.paragraphs[0].font.color.rgb = navy

    arrow2 = s4.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.6), Inches(2.3), Inches(0.6), Inches(0.4))
    arrow2.fill.solid()
    arrow2.fill.fore_color.rgb = accent

    b3 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.4), Inches(1.8), Inches(2.2), Inches(1.5))
    b3.fill.solid()
    b3.fill.fore_color.rgb = navy
    b3.text_frame.paragraphs[0].text = "Step 3: RBI Ombudsman\nAward up to ₹20L"
    b3.text_frame.paragraphs[0].font.color.rgb = white

    prs.save(filepath)


# ----------------------------------------------------------------------
# 3. Nine (9) Exact Golden-Set Presentation Decks
# ----------------------------------------------------------------------
GOLDEN_DECKS = [
    ("RBI_Presentation_Monetary_Policy_Framework_2024.pptx", "Monetary Policy Framework 2024", "Financial Markets Regulation Dept",
     "The Monetary Policy Committee (MPC) sets the policy repo rate to contain inflation within the 4.0% (+/- 2%) target band while supporting growth. The liquidity management framework operates via the Standing Deposit Facility (SDF) at 6.25% and Marginal Standing Facility (MSF) at 6.75%, forming a 50 bps asymmetric corridor.",
     [["Policy Instrument", "Current Rate (%)", "Operational Purpose"],
      ["Policy Repo Rate", "6.50%", "Key Policy Rate / Liquidity Injection"],
      ["Standing Deposit Facility (SDF)", "6.25%", "Floor Rate / Uncollateralized Absorption"],
      ["Marginal Standing Facility (MSF)", "6.75%", "Ceiling Rate / Overnight Collateralized Borrowing"],
      ["Bank Rate", "6.75%", "Penal Rate aligned with MSF"],
      ["Cash Reserve Ratio (CRR)", "4.50%", "Maintenance of cash balances against NDTL"]],
     "Monetary Policy Transmission and LAF Corridor Architecture Flowchart"),

    ("RBI_Presentation_Scale_Based_Regulation_NBFCs.pptx", "Scale Based Regulation (SBR) for NBFCs", "Department of Regulation",
     "Scale Based Regulation categorizes Non-Banking Financial Companies into four tiers based on size, activity, and systemic risk perception: Base Layer (NBFC-BL), Middle Layer (NBFC-ML), Upper Layer (NBFC-UL), and Top Layer (NBFC-TL). Upper Layer NBFCs face bank-like prudential norms and capital requirements.",
     [["Regulatory Layer", "Asset Size / Activity Threshold", "Capital Adequacy & Governance"],
      ["Base Layer (NBFC-BL)", "Asset Size < ₹1000 crore", "Net Owned Fund ₹10 cr, standard NPA recognition"],
      ["Middle Layer (NBFC-ML)", "Asset Size ≥ ₹1000 crore or Deposit taking", "CRAR 15%, Chief Risk Officer, Internal Audit"],
      ["Upper Layer (NBFC-UL)", "Top 50 NBFCs based on scoring matrix", "Common Equity Tier 1 (9%), Bank-like Large Exposure Limits"],
      ["Top Layer (NBFC-TL)", "Empty layer for extreme systemic risk", "Higher capital buffers and discretionary supervision"]],
     "Four-Tier Regulatory Architecture for NBFCs Flowchart"),

    ("RBI_Presentation_Basel_III_Capital_Regulations.pptx", "Basel III Capital Regulations for Commercial Banks", "Department of Regulation",
     "Scheduled Commercial Banks must maintain minimum Common Equity Tier 1 (CET1) of 5.50%, Tier 1 capital of 7.00%, and Total Capital (CRAR) of 9.00% of risk-weighted assets, augmented by a Capital Conservation Buffer (CCB) of 2.50% consisting exclusively of CET1.",
     [["Capital Tier", "Minimum Regulatory Ratio", "Capital Conservation Buffer"],
      ["Common Equity Tier 1 (CET1)", "5.50%", "2.50% CCB (Consisting of CET1)"],
      ["Additional Tier 1 (AT1)", "1.50%", "PNCPS and Perpetual Debt Instruments"],
      ["Tier 2 Capital", "2.00%", "Subordinated Debt and General Provisions"],
      ["Total Capital (CRAR)", "9.00%", "Total 11.50% with CCB included"]],
     "Basel III Capital Tiering and Risk-Weighting Structure Diagram"),

    ("RBI_Presentation_Digital_Lending_Guidelines.pptx", "Guidelines on Digital Lending Architecture", "Department of Regulation",
     "All loan disbursals and repayments must execute directly between the borrower bank account and the Regulated Entity (RE), with complete prohibition on pass-through or pooled accounts by third-party Lending Service Providers (LSPs). Key Fact Statements (KFS) and cooling-off periods are mandatory.",
     [["Digital Lending Participant", "Permitted Account Flow", "Compliance Mandate"],
      ["Regulated Entity (Bank/NBFC)", "Direct Borrower Bank Account", "Full credit underwriting and bureau reporting"],
      ["Lending Service Provider (LSP)", "No Pass-Through Account Allowed", "Disclose APR, all fees, and grievance contact"],
      ["Digital Lending App (DLA)", "API Integration Only", "No access to contacts, mobile gallery, or media"]],
     "Compliant Direct Disbursal and Data Privacy Flowchart"),

    ("RBI_Presentation_Central_Bank_Digital_Currency.pptx", "Central Bank Digital Currency (CBDC) - Digital Rupee", "Fintech Department",
     "The Digital Rupee (e₹) is a sovereign digital legal tender issued by the Reserve Bank of India, operating on a two-tier distribution model through commercial banks. It is available in Wholesale (e₹-W) for interbank settlement and Retail (e₹-R) for P2P and P2M transactions.",
     [["CBDC Segment", "Target Architecture / Protocol", "Primary Use Case"],
      ["e₹-Wholesale (e₹-W)", "Token-based Bilateral Settlement", "Secondary G-Sec trading and interbank DvP"],
      ["e₹-Retail (e₹-R)", "Decentralized Wallet with QR Code", "Person-to-Person and Person-to-Merchant payments"],
      ["Offline CBDC", "Secure Hardware Element (NFC/BLE)", "Transactions in areas with limited connectivity"]],
     "Two-Tier CBDC Token Distribution Architecture Flowchart"),

    ("RBI_Presentation_Green_Deposits_Climate_Risk.pptx", "Framework for Green Deposits and Climate-Related Risks", "Department of Regulation",
     "Regulated entities offering Green Deposits must allocate proceeds strictly towards green activities, renewable energy, and climate adaptation projects. Adoption of the Task Force on Climate-related Financial Disclosures (TCFD) pillars is mandatory.",
     [["Green Activity Category", "Permitted Allocation Scope", "External Verification"],
      ["Renewable Energy", "Solar, wind, biomass, and small hydro", "Independent third-party allocation audit"],
      ["Energy Efficiency", "Green buildings, smart grid transmission", "Mandatory annual impact report"],
      ["Clean Transportation", "Electric vehicles and charging network", "Annual external assurance review"],
      ["Prohibited Sectors", "Fossil fuels, nuclear, tobacco, defense", "Strict zero allocation"]],
     "Green Deposit Allocation and Impact Monitoring Flowchart"),

    ("RBI_Presentation_Cyber_Security_Framework_Banks.pptx", "Cyber Security Framework and Cyber Resilience in Banks", "Department of Supervision",
     "Commercial banks must establish an operational 24x7x365 Security Operations Centre (SOC), maintain multi-factor authentication, perform continuous threat surface monitoring, and report cyber incidents to RBI within 2 hours of detection.",
     [["Security Domain", "Mandatory Technical Control", "Audit & Response Timeline"],
      ["Security Operations Centre (SOC)", "Continuous 24x7 Network Monitoring", "Mandatory incident reporting within 2 hours"],
      ["Vulnerability Assessment (VAPT)", "Bi-annual CERT-In empanelled audit", "Closure of critical patches within 30 days"],
      ["Core Banking Backups", "Air-gapped and encrypted immutable backups", "Weekly verified disaster recovery drill"]],
     "Cyber Threat Incident Detection, Escalation and Reporting Flowchart"),

    ("RBI_Presentation_Priority_Sector_Lending_Targets.pptx", "Priority Sector Lending (PSL) Targets and Classification", "Financial Inclusion & Development Dept",
     "Total Priority Sector lending target is mandated at 40.0% of Adjusted Net Bank Credit (ANBC) or Credit Equivalent of Off-Balance Sheet Exposure (CEOBE) for domestic scheduled commercial banks, with specific sub-targets for agriculture, micro-enterprises, and weaker sections.",
     [["Priority Sector Category", "Target for Domestic Commercial Banks", "Foreign Banks (< 20 branches)"],
      ["Total Priority Sector", "40.0% of ANBC", "40.0% (flexible allocation across sectors)"],
      ["Agriculture (Total)", "18.0% of ANBC", "No mandatory sub-target"],
      ["Small & Marginal Farmers (SMF)", "10.0% of ANBC", "Not applicable"],
      ["Micro Enterprises", "7.5% of ANBC", "Not applicable"],
      ["Weaker Sections", "12.0% of ANBC", "Not applicable"]],
     "Priority Sector Credit Delivery and Sub-Target Monitoring Flowchart"),

    ("RBI_Presentation_Payment_Vision_2025_Settlement.pptx", "Payment Vision 2025 - Settlement Architecture & Goals", "DPSS",
     "Payment Vision 2025 outlines five core goalposts: Integrity, Inclusion, Innovation, Institutionalization, and Internationalization. Targets include tripling digital payment users, expanding UPI international linkages, and enhancing domestic RTGS/NEFT settlement resilience.",
     [["Goalpost Pillar", "Strategic Target Metric", "Target Milestone"],
      ["Integrity", "Decline in payment fraud volume by 50%", "December 2025"],
      ["Inclusion", "Triple digital payment users in rural areas", "December 2025"],
      ["Innovation", "UPI integration with international switches", "Ongoing bilateral rollouts"],
      ["Institutionalization", "Domestic card storage & tokenization", "Fully operational mandate"]],
     "End-to-End RTGS, NEFT and UPI Interoperability Settlement Architecture"),
]


def build_golden_deck(filepath, title, dept, text_content, table_data, diagram_title):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(10), Inches(5.625)
    navy, white, dark, accent = RGBColor(0, 40, 85), RGBColor(255, 255, 255), RGBColor(30, 30, 30), RGBColor(15, 100, 180)

    # Slide 1: Title
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    b1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(1.2))
    b1.fill.solid()
    b1.fill.fore_color.rgb = navy
    p1 = b1.text_frame.paragraphs[0]
    p1.text = "RESERVE BANK OF INDIA"
    p1.font.bold, p1.font.size, p1.font.color.rgb = True, Pt(14), white
    p1.alignment = PP_ALIGN.CENTER

    tb = s1.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(8.0), Inches(2.0))
    pt = tb.text_frame.paragraphs[0]
    pt.text, pt.font.bold, pt.font.size, pt.font.color.rgb = title, True, Pt(24), navy
    pt.alignment = PP_ALIGN.CENTER

    # Slide 2: Text & Diagram (Matches Golden Text and Image queries)
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    h2 = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.3), Inches(9.0), Inches(0.5))
    h2.fill.solid()
    h2.fill.fore_color.rgb = navy
    h2.text_frame.paragraphs[0].text = f"{title} - Policy Framework & Architecture"
    h2.text_frame.paragraphs[0].font.bold, h2.text_frame.paragraphs[0].font.color.rgb = True, white

    tx_box = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.0), Inches(9.0), Inches(1.8))
    tx_box.fill.solid()
    tx_box.fill.fore_color.rgb = RGBColor(245, 248, 252)
    tx_box.line.color.rgb = accent
    tx_box.text_frame.word_wrap = True
    p_body = tx_box.text_frame.paragraphs[0]
    p_body.text, p_body.font.size, p_body.font.color.rgb = text_content, Pt(10.5), dark

    diag_box = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(3.0), Inches(4.0), Inches(1.8))
    diag_box.fill.solid()
    diag_box.fill.fore_color.rgb = RGBColor(235, 242, 252)
    diag_box.line.color.rgb = navy
    diag_box.text_frame.word_wrap = True
    pd1 = diag_box.text_frame.paragraphs[0]
    pd1.text, pd1.font.bold, pd1.font.size, pd1.font.color.rgb = f"Architecture / Flowchart:\n{diagram_title}", True, Pt(10.5), navy

    arrow = s2.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(4.7), Inches(3.7), Inches(0.6), Inches(0.4))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = accent

    diag_box2 = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.5), Inches(3.0), Inches(4.0), Inches(1.8))
    diag_box2.fill.solid()
    diag_box2.fill.fore_color.rgb = navy
    diag_box2.text_frame.word_wrap = True
    pd2 = diag_box2.text_frame.paragraphs[0]
    pd2.text, pd2.font.bold, pd2.font.size, pd2.font.color.rgb = "Supervisory Oversight & Operational Rail:\nReserve Bank of India", True, Pt(10.5), white

    # Slide 3: Table (Matches Golden Table queries)
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    h3 = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.3), Inches(9.0), Inches(0.5))
    h3.fill.solid()
    h3.fill.fore_color.rgb = navy
    h3.text_frame.paragraphs[0].text = f"{title} - Regulatory Schedules & Targets"
    h3.text_frame.paragraphs[0].font.bold, h3.text_frame.paragraphs[0].font.color.rgb = True, white

    tbl_shape = s3.shapes.add_table(len(table_data), len(table_data[0]), Inches(0.5), Inches(1.1), Inches(9.0), Inches(3.8))
    for r_idx, row in enumerate(table_data):
        for c_idx, val in enumerate(row):
            cell = tbl_shape.table.cell(r_idx, c_idx)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(10)
            if r_idx == 0:
                p.font.bold, p.font.color.rgb = True, white
                cell.fill.solid()
                cell.fill.fore_color.rgb = navy
            else:
                p.font.color.rgb = dark
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(248, 250, 252) if r_idx % 2 == 1 else white

    prs.save(filepath)


def main():
    print("=" * 60)
    print("AUTOMATED CORPUS GENERATION (109 Documents Total)")
    print("=" * 60)

    # 1. 50 PDFs
    print("\n[1/3] Generating 50 RBI Master Direction PDFs...")
    for idx, (tname, dept, ref, subj, intro, tbl) in enumerate(PDF_TOPICS, start=1):
        clean_name = re.sub(r"[^\w\s-]", "", tname)[:45].strip().replace(" ", "_")
        fpath = os.path.join(OUTPUT_DIR, f"RBI_{idx:03d}_{clean_name}.pdf")
        build_rbi_pdf(fpath, idx, tname, dept, ref, subj, intro, tbl)
    print("  -> 50 PDFs generated.")

    # 2. 50 Customer FAQs
    print("\n[2/3] Generating 50 Customer FAQ Presentation Decks...")
    for fname, title, dept, faqs, tbl in generate_customer_faqs():
        fpath = os.path.join(OUTPUT_DIR, fname)
        build_faq_pptx(fpath, title, dept, faqs, tbl)
    print("  -> 50 Customer FAQ PPTX decks generated.")

    # 3. 9 Golden Ground-Truth Decks
    print("\n[3/3] Generating 9 Exact Golden-Set Presentation Decks...")
    for fname, title, dept, text_c, tbl, diag_t in GOLDEN_DECKS:
        fpath = os.path.join(OUTPUT_DIR, fname)
        build_golden_deck(fpath, title, dept, text_c, tbl, diag_t)
    print("  -> 9 Ground-truth PPTX decks generated.")

    total_files = len(os.listdir(OUTPUT_DIR))
    print("\n" + "=" * 60)
    print(f"SUCCESS: {total_files} total documents verified in '{OUTPUT_DIR}'.")
    print("=" * 60)


if __name__ == "__main__":
    main()