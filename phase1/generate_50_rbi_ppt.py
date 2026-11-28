import os
import re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

OUTPUT_DIR = "../data/raw_corpus"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 50 Distinct RBI Customer FAQ & Notification Topics
FAQ_TOPICS = [
    # 1-10: Digital Payments, Cards & Net Banking
    ("Unauthorized_Electronic_Transactions", "DPSS", "RBI/DPSS/FAQ-Zero-Liab/2024",
     "Customer Protection – Limiting Liability in Unauthorized Electronic Transactions",
     [("Q1: What is my liability if money is stolen due to a bank breach?",
       "A: Zero liability. If unauthorized transaction occurs due to bank negligence or system breach, customer has zero liability irrespective of when reported."),
      ("Q2: What if it is a third-party breach and not my fault?",
       "A: Zero liability if reported within 3 working days. If reported within 4-7 days, liability is capped between ₹5,000 to ₹25,000 depending on account type.")],
     [["Reporting Timeline", "Customer Liability Ceiling", "Bank Shadow Reversal"],
      ["Within 3 working days", "Zero Liability (₹0)", "Within 10 working days"],
      ["4 to 7 working days", "Max ₹10,000 (Savings) / ₹25,000 (Credit)", "Within 10 working days"],
      ["Beyond 7 working days", "As per Board-approved Bank Policy", "Adjudicated by Ombudsman"]]),

    ("ATM_Failed_Transactions_Compensation", "DPSS", "RBI/DPSS/ATM-TAT/2024",
     "Failed ATM Cash Withdrawals - Turnaround Time and Auto-Reversal",
     [("Q1: How soon must a bank reverse money debited in a failed ATM transaction?",
       "A: Under RBI's Harmonization of TAT, the card-issuing bank must auto-reverse the failed debit within T + 5 calendar days."),
      ("Q2: What is the compensation if the bank delays beyond T+5 days?",
       "A: The bank must pay ₹100 per day of delay directly into customer's account without requiring a separate claim.")],
     [["Transaction Category", "Prescribed TAT for Reversal", "Delay Compensation"],
      ["ATM Cash Withdrawal Failed", "T + 5 calendar days", "₹100 per calendar day"],
      ["Point of Sale (PoS) Failure", "T + 5 calendar days", "₹100 per calendar day"],
      ["Card-to-Card Fund Transfer", "T + 1 calendar day", "₹100 per calendar day"]]),

    ("Credit_Card_Billing_and_Closure_Rules", "Department of Regulation", "RBI/DOR/CARD-DIR/2024",
     "Credit Card Issuance, Billing Cycle Flexibility & Account Closure",
     [("Q1: Can I choose my credit card billing cycle date?",
       "A: Yes. RBI mandates that cardholders must be given a one-time option to choose and modify their billing cycle."),
      ("Q2: What is the timeline for closing a credit card upon customer request?",
       "A: Bank must close the credit card within 7 working days of request. Failure attracts a penalty of ₹500 per day of delay.")],
     [["Card Governance Parameter", "Mandatory Rule", "Regulatory Penalty"],
      ["Unsolicited Card Activation", "Strictly barred without explicit OTP", "Full refund + double billed sum"],
      ["Card Closure TAT", "7 working days max", "₹500 per day payable to user"],
      ["Wrong Credit Bureau Report", "Update within 30 days", "₹100 per day delay compensation"]]),

    ("UPI_Failed_Transactions_and_Refunds", "DPSS", "RBI/DPSS/UPI-TAT/2024",
     "Unified Payments Interface (UPI) - Auto-Reversal & Redressal",
     [("Q1: If UPI payment fails but account is debited, what is the reversal SLA?",
       "A: Auto-reversal must happen by T + 1 day (next business day) for beneficiary bank or remitter bank."),
      ("Q2: What compensation applies if UPI debit is not reversed in time?",
       "A: ₹100 per day delay compensation payable to customer automatically if not resolved within T + 1 day.")],
     [["UPI Transaction Flow", "Auto-Reversal TAT", "Default Compensation"],
      ["P2P (Person to Person)", "T + 1 day", "₹100 per day"],
      ["P2M (Person to Merchant)", "T + 1 day", "₹100 per day"],
      ["Offline UPI Lite Wallet", "Immediate local ledger rollback", "Direct app reversal"]]),

    ("Card_on_File_Tokenization_CoFT", "DPSS", "RBI/DPSS/COFT-FAQ/2024",
     "Card-on-File Tokenization: Safety of Online Card Payments",
     [("Q1: Can online merchants store my 16-digit debit/credit card number?",
       "A: No. Merchants, payment aggregators, and payment gateways are prohibited from storing card PAN and CVV details."),
      ("Q2: What is Tokenization?",
       "A: Tokenization replaces sensitive card numbers with an encrypted, unique 'Token' valid only for that specific merchant and device.")],
     [["Participant", "Card Storage Authority", "Token Generation Role"],
      ["E-commerce Merchant", "Prohibited from storing actual card", "Stores merchant-specific token"],
      ["Card Network (Visa/MC/RuPay)", "Authorized Token Service Provider", "Issues unique cryptogram"],
      ["Card Issuing Bank", "PAN to Token mapping vault", "Allows customer to view/delete tokens"]]),

    ("Positive_Pay_System_for_Cheques", "DPSS", "RBI/DPSS/PPS-CHEQUE/2024",
     "Positive Pay System (PPS) for CTS Cheque Clearing Protection",
     [("Q1: What is the Positive Pay System (PPS)?",
       "A: PPS reconfirms key cheque details (cheque number, date, payee name, amount) before clearing high-value cheques to prevent fraud."),
      ("Q2: At what value is PPS mandatory?",
       "A: Banks enable it for cheques of ₹50,000 and above, and make it mandatory for cheques of ₹5,00,000 and above.")],
     [["Cheque Value Range", "Positive Pay Status", "Dispute Redressal Protection"],
      ["Cheques < ₹50,000", "Optional", "Standard CTS dispute mechanism"],
      ["Cheques ₹50,000 to ₹5,00,000", "Discretion of customer", "PPS users get priority dispute cover"],
      ["Cheques ≥ ₹5,00,000", "Mandatory by most banks", "Ineligible for redressal if PPS omitted"]]),

    ("Prepaid_Payment_Instruments_Wallets", "DPSS", "RBI/DPSS/PPI-DIR/2024",
     "Know Your Customer (KYC) & Interoperability of PPI Wallets",
     [("Q1: Can I transfer money from my wallet (e.g. Paytm, PhonePe) to a bank account?",
       "A: Yes. Full-KYC PPI wallets are fully interoperable via UPI and permit wallet-to-bank and wallet-to-wallet transfers."),
      ("Q2: What is the maximum balance for a small (minimum detail) wallet?",
       "A: Small wallets are capped at ₹10,000 load per month and must be upgraded to full KYC within 24 months.")],
     [["Wallet Category", "Maximum Load Limit", "Interoperability Features"],
      ["Small / Minimum KYC Wallet", "₹10,000 per month / ₹1,20,000 annual", "Merchant purchase only (No P2P)"],
      ["Full-KYC Wallet", "₹2,00,000 outstanding balance", "Full UPI interoperability & bank cash-out"],
      ["Gift PPI Instruments", "₹10,000 non-reloadable", "Zero cash-out permitted"]]),

    ("Bharat_Bill_Payment_System_BBPS_Redressal", "DPSS", "RBI/DPSS/BBPS-CUST/2024",
     "Consumer Protections in Centralized Utility Bill Payments",
     [("Q1: What is BBPS?",
       "A: An integrated, interoperable bill payment network providing centralized payment proof and unified grievance handling across utility billers."),
      ("Q2: How are failed or double bill payments resolved?",
       "A: Complaint IDs generated on BBPS must be resolved within T + 1 day with automated refund credit.")],
     [["Payment Channel", "Resolution TAT", "Customer Escalation"],
      ["Electricity / Water Bills", "T + 1 working day", "Biller Operating Unit (BOU)"],
      ["Telecom & DTH Recharges", "Immediate auto-reversal", "Customer Operating Unit (BCOU)"],
      ["Loan EMI Payments via BBPS", "T + 2 working days", "Integrated Ombudsman Portal"]]),

    ("Doorstep_Banking_Services_Senior_Citizens", "Department of Regulation", "RBI/DOR/SENIOR-CITIZEN/2024",
     "Doorstep Banking Services for Senior Citizens and Persons with Disabilities",
     [("Q1: Who is eligible for mandatory doorstep banking services?",
       "A: Senior citizens above 70 years of age and differently-abled or visually impaired persons who cannot visit branches."),
      ("Q2: What services must be provided at home?",
       "A: Cash pickup/delivery, cheque pickup, Life Certificate (Jeevan Pramaan), account statement delivery, and Form 15G/15H collection.")],
     [["Service Type", "Availability", "Maximum Cash Limit"],
      ["Cash Withdrawal / Deposit", "At customer residence", "As per bank limit (typically ₹25,000)"],
      ["Cheque / Demand Draft Delivery", "Mandatory at doorstep", "Account Payee instruments only"],
      ["Life Certificate Submission", "Biometric doorstep verification", "Zero fee for basic pensioners"]]),

    ("Basic_Savings_Bank_Deposit_Account_BSBDA", "Department of Regulation", "RBI/DOR/BSBDA-NOFRILL/2024",
     "Zero-Balance Financial Inclusion Accounts (BSBDA / Jan Dhan)",
     [("Q1: Does a BSBDA require any minimum balance?",
       "A: No. There is no requirement for minimum balance. Banks cannot levy penalty for non-maintenance of minimum balance."),
      ("Q2: Are there restrictions on free transactions?",
       "A: Account holders get minimum 4 free cash withdrawals per month (including ATM) and free RuPay debit card.")],
     [["Account Feature", "BSBDA Regulatory Entitlement", "Bank Charges Permitted"],
      ["Minimum Balance", "₹0 (Zero Balance)", "No penalty allowed"],
      ["ATM / Debit Card", "Free ATM-cum-Debit Card", "Zero annual fee for RuPay"],
      ["Withdrawals per Month", "Minimum 4 free withdrawals", "Normal fee for subsequent withdrawals"]]),

    # 11-20: Loans, Interest Rates & Recovery Agent Conduct
    ("Digital_Lending_Apps_and_Customer_Rights", "Department of Regulation", "RBI/DOR/DLA-CUST/2024",
     "Guidelines on Digital Lending Apps (DLA) and Key Fact Statements",
     [("Q1: Can a loan app disburse money through third-party wallets or pooled accounts?",
       "A: Absolutely not. Disbursals and repayments must execute strictly between borrower's bank account and regulated bank/NBFC."),
      ("Q2: Can loan apps access my mobile phone gallery, contacts, and media?",
       "A: No. DLAs cannot access mobile phone resources like camera, contacts, or media. One-time camera access is allowed only for KYC.")],
     [["Digital Lending Rule", "Regulatory Directive", "Customer Recourse"],
      ["Disbursement Flow", "Direct Bank Account to Bank Account", "Report violation to RBI CMS"],
      ["Smartphone Permissions", "No contact list / gallery access", "Immediate app store de-registration"],
      ["Key Fact Statement (KFS)", "Must disclose APR and all fee details", "Borrower can exit within cooling period"]]),

    ("Recovery_Agents_Code_of_Conduct", "Department of Regulation", "RBI/DOR/RECOVERY-AGENTS/2024",
     "Fair Practices Code: Protection from Harassment by Debt Recovery Agents",
     [("Q1: When are loan recovery agents allowed to call or visit me?",
       "A: Recovery agents can call or visit borrowers only between 08:00 AM and 07:00 PM. Calls outside these hours are strictly prohibited."),
      ("Q2: Can recovery agents contact my relatives, friends, or humiliate me publicly?",
       "A: Strictly prohibited. Harassment, physical intimidation, abusive language, or contacting friends/colleagues is a severe punishable violation.")],
     [["Conduct Parameter", "Permissible Window / Standard", "Prohibited Action"],
      ["Calling Hours", "08:00 AM to 07:00 PM only", "No night/early morning calls"],
      ["Privacy of Borrower", "Interaction only with borrower/guarantor", "No calls to family, friends, employer"],
      ["Threats / Abusive Language", "Strict zero tolerance", "Immediate cancellation of recovery agency"]]),

    ("Floating_Rate_Loan_Reset_and_Foreclosure", "Department of Regulation", "RBI/DOR/FLOATING-LOAN/2024",
     "Reset of Floating Interest Rates on Personal & Home Loans",
     [("Q1: Can my bank increase loan tenure indefinitely when interest rates rise?",
       "A: No. Banks must offer borrowers the option to switch to a fixed rate, increase EMI, extend tenure, or pay lump-sum prepayment."),
      ("Q2: Can banks charge foreclosure / prepayment penalties on home loans?",
       "A: No foreclosure charges or prepayment penalties are permitted on floating rate term loans sanctioned to individual borrowers.")],
     [["Loan Type", "Borrower Classification", "Foreclosure / Prepayment Penalty"],
      ["Home Loan (Floating Rate)", "Individual Borrower", "NIL (Zero penalty)"],
      ["Personal Loan (Floating Rate)", "Individual Borrower", "NIL (Zero penalty)"],
      ["Fixed Rate Term Loan", "Individual / Entity", "Permissible as per contract"]]),

    ("Key_Fact_Statement_KFS_for_All_Retail_Loans", "Department of Regulation", "RBI/DOR/KFS-RETAIL/2024",
     "Harmonized Key Fact Statement (KFS) for Retail & MSME Loans",
     [("Q1: What is a Key Fact Statement (KFS)?",
       "A: A standardized document given to borrowers before signing a loan, clearly stating Annual Percentage Rate (APR), EMIs, and all hidden fees."),
      ("Q2: What is the 'Cooling-off / Look-up' period?",
       "A: A mandatory window (min 3 days) during which the borrower can exit the loan without penalty by repaying principal and proportionate APR.")],
     [["KFS Parameter", "Disclosure Mandate", "Cooling-off Protection"],
      ["Annual Percentage Rate (APR)", "All-inclusive annualized interest + fees", "Zero undisclosed charges"],
      ["Cooling-off Period (Tenor ≥ 1 yr)", "Minimum 3 working days to cancel", "No pre-payment penalty"],
      ["Cooling-off Period (Tenor < 1 yr)", "Minimum 1 working day to cancel", "Proportionate APR only"]]),

    ("Compromise_Settlement_and_Cooling_Period", "Department of Regulation", "RBI/DOR/SETTLEMENT/2024",
     "Framework for Compromise Settlements and Technical Write-offs",
     [("Q1: If I enter into a compromise settlement with a bank, when can I get a fresh loan?",
       "A: A minimum cooling period of 12 months applies for non-farm credit before any fresh exposure can be considered."),
      ("Q2: Does a settlement remove my default status from Credit Bureau (CIBIL)?",
       "A: No. The account will be reported as 'Settled' or 'Written Off', which negatively impacts future credit scoring.")],
     [["Borrower Status", "Cooling Period for Fresh Loan", "Bureau Reporting Status"],
      ["Compromise Settlement", "Minimum 12 months", "Reported as 'Settled'"],
      ["Technical Write-off", "At bank's discretion", "Reported as 'Written Off'"],
      ["Wilful Defaulter", "Strict debarment", "No fresh loans across all banks"]]),

    ("Co_Lending_Model_Customer_Interface", "Department of Regulation", "RBI/DOR/CO-LENDING/2024",
     "Co-Lending by Commercial Banks and NBFCs - Transparency for Borrowers",
     [("Q1: In a co-lending arrangement, whom do I pay my EMIs to?",
       "A: The borrower interacts with a single entity (usually the partner NBFC). The NBFC collects EMIs into an escrow account."),
      ("Q2: How is the interest rate calculated in co-lending?",
       "A: The borrower is charged a single, blended interest rate that combines the weighted proportions of the bank's and NBFC's funds.")],
     [["Participant", "Share of Loan", "Customer Interface Role"],
      ["Partner Bank", "Up to 80% of loan amount", "Underlying institutional balance sheet"],
      ["Partner NBFC", "Minimum 20% retention", "Primary customer service and recovery"],
      ["Escrow Account", "Mandatory settlement hub", "T+1 transfer of funds between partners"]]),

    ("Education_Loans_Model_Scheme_and_Collateral", "FIDD", "RBI/FIDD/EDU-LOAN/2024",
     "Model Education Loan Scheme - Collateral Guidelines and Margin Money",
     [("Q1: Is collateral security required for education loans up to ₹4 lakh?",
       "A: No. For education loans up to ₹4,00,000, no collateral security and no third-party guarantee can be demanded."),
      ("Q2: What is the margin money requirement for studies in India?",
       "A: Nil margin money for loans up to ₹4 lakh. Loans above ₹4 lakh require 5% margin for India and 15% for studies abroad.")],
     [["Loan Slab", "Collateral Requirement", "Margin Money"],
      ["Up to ₹4.00 Lakh", "No collateral / No guarantee", "NIL (0%)"],
      ["₹4.00 Lakh to ₹7.50 Lakh", "Third-party guarantee only", "5% (India) / 15% (Abroad)"],
      ["Above ₹7.50 Lakh", "Tangible collateral security", "5% (India) / 15% (Abroad)"]]),

    ("Priority_Sector_Lending_MSME_and_Agriculture", "FIDD", "RBI/FIDD/PSL-CUSTOMER/2024",
     "Customer Entitlements under Priority Sector Lending (PSL)",
     [("Q1: What are the interest subvention rules for short-term crop loans?",
       "A: Farmers can avail short-term crop loans up to ₹3,00,000 at 7% p.a., with prompt repayment incentive reducing effective rate to 4% p.a."),
      ("Q2: Are collateral required for micro-enterprise loans up to ₹10 lakh?",
       "A: Banks are mandated not to accept collateral security in the case of loans up to ₹10 lakh to Micro and Small Enterprises.")],
     [["Beneficiary Segment", "Collateral Exemption Limit", "Regulatory Benefit"],
      ["Crop Loans (Agriculture)", "Exempted up to ₹1.60 lakh", "Prompt repayment incentive (4% net)"],
      ["MSE Business Loans", "Mandatory collateral-free up to ₹10 lakh", "CGTMSE guarantee coverage"],
      ["SHG Bank Linkage Loans", "Collateral-free up to ₹20 lakh", "Special low-risk weighting"]]),

    ("Green_Deposits_Customer_Assurance", "Department of Regulation", "RBI/DOR/GREEN-DEP/2024",
     "Customer Protection in Green Fixed Deposits",
     [("Q1: What is a Green Deposit?",
       "A: An interest-bearing term deposit where proceeds are earmarked by the bank strictly for environmentally sustainable and green projects."),
      ("Q2: How are green deposits protected?",
       "A: Green deposits are covered under DICGC insurance up to ₹5 lakh per depositor, just like regular fixed deposits.")],
     [["Feature", "Green Deposit Standard", "Regulatory Verification"],
      ["Deposit Insurance Cover", "Covered up to ₹5,00,000 via DICGC", "Statutory guarantee"],
      ["Premature Withdrawal", "Permitted as per regular FD terms", "Standard interest penalty applies"],
      ["End-use Allocation", "Renewable energy, green transit only", "Annual third-party audit mandatory"]]),

    ("PMLA_and_Cash_Transaction_Reporting_Thresholds", "Department of Regulation", "RBI/DOR/PMLA-CUST/2024",
     "Cash Transaction Reporting (CTR) & Suspicious Transaction Reporting (STR)",
     [("Q1: When do banks report cash transactions to Financial Intelligence Unit (FIU-IND)?",
       "A: All cash transactions of value more than ₹10,00,000 (or equivalent in foreign currency) in a month are reported via CTR."),
      ("Q2: Is PAN mandatory for cash deposits?",
       "A: Quoting of PAN is mandatory for cash deposits aggregating to ₹50,000 or more in a single day.")],
     [["Transaction Category", "Reporting / Threshold Limit", "Regulatory Filing"],
      ["Cash Deposit / Withdrawal", "Exceeding ₹50,000 in a single day", "Mandatory PAN quotation"],
      ["Monthly Aggregate Cash", "Exceeding ₹10,00,000 in a month", "CTR report to FIU-IND"],
      ["Suspicious Transaction", "Any amount with suspicious origin", "STR report to FIU-IND within 7 days"]]),

    # 21-30: Ombudsman, Grievances, Bureau & Inoperative Accounts
    ("RBI_Integrated_Ombudsman_Scheme_RB_IOS", "Consumer Education & Protection", "RBI/CEPD/OMBUDSMAN-FAQ/2024",
     "How to File a Complaint under Reserve Bank - Integrated Ombudsman Scheme",
     [("Q1: When can I file a complaint with the RBI Ombudsman?",
       "A: If your bank/NBFC rejects your complaint, does not reply within 30 days, or offers an unsatisfactory resolution."),
      ("Q2: Is there any fee for filing a complaint with the RBI Ombudsman?",
       "A: No. The service is completely free of charge. You can file online at https://cms.rbi.org.in.")],
     [["Stage of Grievance", "Turnaround Window", "Authority / Forum"],
      ["Step 1: Bank Grievance Redressal", "30 calendar days to resolve", "Branch Manager / Principal Nodal Officer"],
      ["Step 2: Internal Ombudsman Review", "Automatic internal review", "Independent internal bank reviewer"],
      ["Step 3: RBI Integrated Ombudsman", "Filing on CMS Portal", "Award up to ₹20 lakh + ₹1 lakh agony"]]),

    ("Inoperative_Accounts_and_UDGAM_Portal", "Department of Regulation", "RBI/DOR/INOPERATIVE-UDGAM/2024",
     "Reactivation of Dormant Accounts & Unclaimed Deposits via UDGAM Portal",
     [("Q1: When does a savings or current account become 'Inoperative' / 'Dormant'?",
       "A: When there are no customer-induced transactions in the account for more than 2 years."),
      ("Q2: What is the UDGAM portal?",
       "A: Unclaimed Deposits - Gateway to Access inforMation (UDGAM) is RBI's centralized portal to search unclaimed deposits across multiple banks.")],
     [["Account Status", "Inactivity Threshold", "Reactivation Cost / Charge"],
      ["Inoperative / Dormant", "No transactions for > 2 years", "Zero charge for reactivation"],
      ["Unclaimed Deposit (DEAF)", "No claim for > 10 years", "Refundable with interest via bank"],
      ["UDGAM Search Portal", "Centralized multi-bank search", "Free access for all citizens"]]),

    ("Credit_Information_Companies_Dispute_Resolution", "Department of Supervision", "RBI/DoS/CIBIL-COMP/2024",
     "Dispute Redressal with Credit Bureaus (CIBIL, Experian, Equifax, CRIF)",
     [("Q1: What happens if a bank reports incorrect default data to credit bureaus?",
       "A: The bank and credit bureau must rectify the data within 30 calendar days of receiving the dispute."),
      ("Q2: What compensation is payable if credit bureau data is not corrected in time?",
       "A: The credit institution or bureau must pay ₹100 per calendar day of delay beyond 30 days to the aggrieved consumer.")],
     [["Dispute Stage", "Mandatory SLA", "Statutory Penalty"],
      ["Grievance Submission", "Immediate ticket generation", "Mandatory tracking reference"],
      ["Correction of Wrong Data", "30 calendar days max", "₹100 per day compensation payable"],
      ["Free Annual Credit Score", "One free full score per year", "Mandatory on all 4 bureau portals"]]),

    ("Deceased_Depositor_Claim_Settlement", "Department of Regulation", "RBI/DOR/DECEASED-CLAIM/2024",
     "Settlement of Claims in Respect of Deceased Depositors' Accounts",
     [("Q1: How quickly must a bank settle accounts with a registered nominee?",
       "A: Banks must settle the claim and release funds to the valid nominee within 15 days of submitting death certificate and KYC."),
      ("Q2: Can banks insist on succession certificate or probate for accounts with nomination?",
       "A: No. Banks cannot insist on succession certificate or legal heir certificate where a valid nomination is registered.")],
     [["Nomination Status", "Required Documents", "Prescribed Settlement TAT"],
      ["With Valid Nomination", "Death certificate + Nominee KYC", "Within 15 days maximum"],
      ["Without Nomination (Below Threshold)", "Claim form + Indemnity bond", "Within 15 days of verification"],
      ["Without Nomination (Above Threshold)", "Succession certificate / Legal heir proof", "Immediate upon legal verification"]]),

    ("Bank_Locker_Agreements_and_Liability", "Department of Regulation", "RBI/DOR/LOCKER-DIR/2024",
     "Safe Deposit Locker Facility - Customer Rights & Bank Compensation",
     [("Q1: What is the bank's liability if locker items are stolen due to burglary or fire?",
       "A: Banks cannot disclaim liability. In cases of theft, burglary, or building collapse, bank liability is capped at 100 times the annual locker rent."),
      ("Q2: Can a bank demand fixed deposits as a condition for issuing a locker?",
       "A: Banks can only ask for a Term Deposit covering 3 years of rent plus locker break-open charges. No excessive FDs can be coerced.")],
     [["Locker Event", "Bank Liability Ceiling", "Customer Responsibility"],
      ["Burglary / Building Collapse / Fraud", "100 times the annual locker rent", "Zero negligence from customer"],
      ["Natural Calamity (Flood/Earthquake)", "Not liable (Acts of God)", "Comprehensive insurance advised"],
      ["Locker Rent Default (3 years)", "Break-open after due legal notice", "Notified 3 times prior to break-open"]]),

    ("KYC_Periodic_Updation_and_Video_KYC", "Department of Regulation", "RBI/DOR/KYC-RE-KYC/2024",
     "Know Your Customer (KYC) Updation & Video Identification (V-CIP)",
     [("Q1: How often do I need to update my KYC (Re-KYC)?",
       "A: Every 2 years for High Risk, every 8 years for Medium Risk, and every 10 years for Low Risk customers."),
      ("Q2: Can I update my address without visiting a bank branch?",
       "A: Yes. Address updation can be completed online using DigiLocker, Aadhaar OTP, mobile banking, or Video KYC (V-CIP).")],
     [["Risk Category", "Re-KYC Frequency", "Accepted Online Mode"],
      ["High Risk", "Every 2 years", "Video KYC (V-CIP) / Branch visit"],
      ["Medium Risk", "Every 8 years", "DigiLocker / Aadhaar OTP"],
      ["Low Risk", "Every 10 years", "Self-declaration if address unchanged"]]),

    ("Deposit_Insurance_DICGC_Coverage", "DICGC", "RBI/DICGC/INSURANCE-FAQ/2024",
     "Deposit Insurance and Credit Guarantee Corporation (DICGC) Protection",
     [("Q1: How much of my bank deposits are insured if a bank fails or is liquidated?",
       "A: Up to ₹5,00,000 (principal + interest) per depositor across all branches of that specific insured bank."),
      ("Q2: How quickly is the ₹5 lakh deposit insurance paid if a bank is under moratorium?",
       "A: Under the amended DICGC Act, depositors receive up to ₹5 lakh within 90 days of moratorium imposition.")],
     [["Deposit Type", "Insurance Ceiling", "Payment Timeline Under Moratorium"],
      ["Savings & Current Accounts", "₹5,00,000 total per depositor", "Within 90 days"],
      ["Fixed & Recurring Deposits", "Aggregated with savings balance", "Within 90 days"],
      ["Deposits in Different Banks", "Separate ₹5,00,000 cover per bank", "Independent claim per institution"]]),

    ("Exchange_of_Soiled_and_Mutilated_Notes", "Department of Currency Management", "RBI/DCM/CURRENCY-NOTES/2024",
     "Facility for Exchange of Soiled, Mutilated, and Defaced Currency Notes",
     [("Q1: Can bank branches refuse to accept soiled or scribbled currency notes?",
       "A: No. All public and private bank branches are mandated to exchange soiled, torn, or scribbled notes free of charge."),
      ("Q2: Is there a fee for exchanging mutilated notes?",
       "A: Free for up to 20 notes with maximum value of ₹5,000 per day. For larger volumes, banks can levy nominal service charges.")],
     [["Note Condition", "Exchange Facility", "Payable Value"],
      ["Soiled / Scribbled Note", "Available at any bank branch", "Full face value exchange"],
      ["Mutilated Note (Essential features intact)", "Adjudicated under RBI Note Rules", "Full or half value based on area"],
      ["Extremely Brittle / Burnt Notes", "Not accepted at branches", "Sent to RBI Issue Department"]]),

    ("Customer_Charter_of_Rights", "Consumer Education & Protection", "RBI/CEPD/CHARTER-RIGHTS/2024",
     "Charter of Customer Rights for Banking Consumers",
     [("Q1: What are the five basic rights under the RBI Customer Charter?",
       "A: Right to Fair Treatment, Right to Transparency, Right to Suitability, Right to Privacy, and Right to Grievance Redressal."),
      ("Q2: Does a bank have the right to bundle insurance with loan sanctions?",
       "A: No. Bundling third-party financial products like insurance without explicit customer opt-in violates the Right to Suitability.")],
     [["Pillar of Charter", "Regulatory Protection", "Prohibited Action"],
      ["Right to Fair Treatment", "Non-discriminatory service", "Harassment or unfair terms"],
      ["Right to Transparency", "Clear disclosure of all rates and fees", "Hidden penalties or charges"],
      ["Right to Privacy", "Protection of personal financial data", "Sharing data with third-party telemarketers"]]),

    ("Internal_Ombudsman_Bank_Level_Appeals", "Consumer Education & Protection", "RBI/CEPD/IO-APPEALS/2024",
     "Role of Internal Ombudsman (IO) in Protecting Banking Customers",
     [("Q1: What is an Internal Ombudsman (IO)?",
       "A: An independent apex grievance officer within the bank who automatically examines every customer complaint rejected by the bank."),
      ("Q2: Do I need to apply separately to the Internal Ombudsman?",
       "A: No. The bank's internal system must automatically escalate any partly or wholly rejected complaint to the IO before conveying rejection.")],
     [["Appellate Step", "Customer Action Required", "Authority Mandate"],
      ["Branch / Regional Escalation", "File formal grievance", "Branch must respond in 30 days"],
      ["Internal Ombudsman Review", "Automatic (No customer action)", "Independent review of rejections"],
      ["RBI Integrated Ombudsman", "If rejected after 30 days", "File complaint on cms.rbi.org.in"]]),

    # 31-40: Foreign Exchange, Remittances & Travel
    ("Liberalised_Remittance_Scheme_LRS", "Foreign Exchange Department", "RBI/FED/LRS-REMIT/2024",
     "Liberalised Remittance Scheme (LRS) for Resident Individuals",
     [("Q1: How much money can an Indian resident remit abroad per year?",
       "A: Under LRS, all resident individuals can freely remit up to USD 2,50,000 per financial year for permissible current or capital account transactions."),
      ("Q2: What purposes are permitted under LRS?",
       "A: Overseas education, medical treatment, travel, foreign gift/donation, purchase of foreign shares, and maintenance of close relatives.")],
     [["Annual Limit", "Permissible Purposes", "Tax Collected at Source (TCS)"],
      ["Up to USD 2,50,000 / fiscal year", "Education & Medical Treatment", "5% TCS above ₹7 lakh"],
      ["Up to USD 2,50,000 / fiscal year", "Overseas Tour Packages", "20% TCS above ₹7 lakh (5% below)"],
      ["Prohibited Remittances", "Lottery, gambling, trading foreign fx", "Strictly barred under FEMA"]]),

    ("International_Credit_Debit_Card_Forex_Rules", "Foreign Exchange Department", "RBI/FED/CARD-FOREX/2024",
     "Use of International Debit and Credit Cards for Overseas Expenses",
     [("Q1: Can I use my Indian debit card when traveling abroad?",
       "A: Yes, provided international transaction permissions are enabled in your mobile banking app. Expenses fall under the LRS USD 250,000 cap."),
      ("Q2: Can I use Indian cards to buy cryptocurrency or gamble online?",
       "A: Strictly prohibited. Transactions on foreign gambling sites, binary options, or unauthorized crypto exchanges violate FEMA.")],
     [["Card Type", "Usage Regime Abroad", "FEMA Compliance"],
      ["International Debit Card", "Permitted within LRS limit", "TCS rules apply as per Income Tax"],
      ["International Credit Card", "Permitted for travel expenses", "Subject to LRS reporting"],
      ["Forex Prepaid Travel Card", "Pre-loaded in foreign currency", "Insulated from exchange volatility"]]),

    ("Inward_Remittances_Rupee_Drawing_Arrangement", "Foreign Exchange Department", "RBI/FED/INWARD-REMIT/2024",
     "Personal Inward Remittances under RDA and MTSS Guidelines",
     [("Q1: Can family members in India receive remittances directly into their bank accounts?",
       "A: Yes. Money remitted by NRIs through banking channels or Rupee Drawing Arrangements (RDA) is credited directly via NEFT/RTGS/IMPS."),
      ("Q2: Is there a cap on personal gifts sent by family members abroad?",
       "A: There is no limit on inward remittances for personal family maintenance under direct banking channels.")],
     [["Remittance Channel", "Single Transaction Cap", "Annual Frequency Cap"],
      ["Rupee Drawing Arrangement (RDA)", "No upper limit for personal family support", "Unlimited family maintenance"],
      ["Money Transfer Service Scheme (MTSS)", "USD 2,500 maximum per transaction", "Maximum 30 remittances per year"],
      ["Direct Cross-Border UPI / NEFT", "As per bilateral corridor limit", "Instant bank account settlement"]]),

    ("NRE_and_NRO_Bank_Accounts_Comparison", "Foreign Exchange Department", "RBI/FED/NRE-NRO/2024",
     "Non-Resident External (NRE) vs Non-Resident Ordinary (NRO) Accounts",
     [("Q1: What is the main difference between NRE and NRO accounts?",
       "A: NRE accounts hold overseas earnings and are freely repatriable and tax-free in India. NRO accounts hold income earned in India (rent, pension) and are subject to TDS."),
      ("Q2: Can an NRE account be maintained in foreign currency?",
       "A: NRE is maintained in Indian Rupees. Foreign Currency Non-Resident (FCNR-B) deposits are maintained in foreign currencies (USD, GBP, EUR).")],
     [["Account Type", "Source of Funds", "Repatriability and Tax Status"],
      ["NRE Savings / FD", "Overseas foreign currency earnings", "Freely repatriable / Tax-free in India"],
      ["NRO Savings / FD", "Income originating inside India", "Repatriable up to USD 1M/yr (Subject to TDS)"],
      ["FCNR(B) Fixed Deposit", "Foreign currency remittance", "Zero foreign exchange fluctuation risk"]]),

    ("Sovereign_Gold_Bonds_SGB_Customer_Guide", "Internal Debt Management", "RBI/IDMD/SGB-GUIDE/2024",
     "Sovereign Gold Bonds (SGB) - Interest, Tenor & Premature Redemptions",
     [("Q1: What is the annual interest rate on Sovereign Gold Bonds?",
       "A: Fixed coupon of 2.50% per annum paid semi-annually on the initial nominal investment value."),
      ("Q2: What is the maturity period and how is capital gains tax handled?",
       "A: Total tenor is 8 years. Capital gains tax on redemption of SGB to an individual is completely exempted at maturity.")],
     [["Parameter", "Individual / HUF Limit", "Customer Benefit"],
      ["Annual Subscription Limit", "Min 1 gram, Max 4 kg per fiscal year", "Physical gold risk eliminated"],
      ["Fixed Coupon Interest", "2.50% per annum", "Credited directly to bank account semi-annually"],
      ["Redemption Window", "8 years maturity (exit from 5th year)", "100% Capital Gains Tax exemption"]]),

    ("Senior_Citizens_Savings_Scheme_SCSS_Banking", "Department of Regulation", "RBI/DOR/SCSS-OPS/2024",
     "Senior Citizens Savings Scheme (SCSS) Operations through Bank Branches",
     [("Q1: Who is eligible to open an SCSS account at bank branches?",
       "A: Individuals aged 60 years or above, or retired individuals aged 55-60 under Voluntary Retirement Schemes."),
      ("Q2: What is the maximum investment limit under SCSS?",
       "A: The maximum investment limit is ₹30,00,000 per individual, earning sovereign-guaranteed quarterly interest.")],
     [["Parameter", "SCSS Regulatory Specification", "Tax Implications"],
      ["Maximum Deposit Ceiling", "₹30,00,000 per individual", "Eligible for Section 80C deduction"],
      ["Tenor and Extension", "5 years (extendable by 3 years)", "Premature exit with nominal penalty"],
      ["Interest Payment", "Quarterly automated payout", "Subject to TDS under Income Tax rules"]]),

    ("Account_Aggregator_Framework_Customer_Consent", "Fintech Department", "RBI/FinTech/AA-CONSENT/2024",
     "Account Aggregator (AA) Network - Customer Data Privacy and Consent",
     [("Q1: What is an Account Aggregator (AA)?",
       "A: An RBI-regulated entity that helps you securely share financial data (bank statements, investments) with lenders without paper documents."),
      ("Q2: Can an Account Aggregator see or sell my financial data?",
       "A: No. AAs operate on 'data-blind' encrypted architecture. They cannot see, decrypt, or store your financial data.")],
     [["Entity in AA Flow", "Role in Ecosystem", "Data Privacy Standard"],
      ["Financial Information Provider (FIP)", "Your Bank / Mutual Fund", "Shares encrypted data upon OTP consent"],
      ["Account Aggregator (AA)", "Consent manager / Data pipeline", "Completely data-blind (Cannot read data)"],
      ["Financial Information User (FIU)", "Loan / Wealth App requesting data", "Uses data strictly for agreed purpose"]]),

    ("Digital_Rupee_eRupee_Retail_CBDC", "Fintech Department", "RBI/FinTech/ERUPEE-RETAIL/2024",
     "Digital Rupee (e₹-R): Sovereign Central Bank Digital Currency for Citizens",
     [("Q1: What is Digital Rupee (e₹-R)?",
       "A: A digital form of sovereign legal currency issued by RBI, holding the exact same value as physical cash notes and coins."),
      ("Q2: How does e₹-R differ from money in my bank account or UPI?",
       "A: UPI transfers money between bank accounts. e₹-R is sovereign cash held directly in your digital wallet on your phone without bank intermediation.")],
     [["Feature", "Digital Rupee (e₹-R)", "UPI / Net Banking"],
      ["Issuer & Liability", "Direct liability of Reserve Bank of India", "Commercial bank deposit liability"],
      ["Offline Usability", "Supports offline P2P transactions", "Requires internet / telecom connectivity"],
      ["QR Interoperability", "Works on standard UPI merchant QR codes", "Standard UPI rail"]]),

    ("Gold_Loan_LTV_and_Auction_Regulations", "Department of Regulation", "RBI/DOR/GOLD-LOAN/2024",
     "Gold Jewelry Loans - Loan to Value (LTV) and Public Auction Norms",
     [("Q1: What is the maximum loan I can get against gold jewelry?",
       "A: RBI caps the Loan-to-Value (LTV) ratio at 75% of the market value of gold."),
      ("Q2: What is the rule if a bank auctions gold jewelry upon default?",
       "A: Banks must issue prior notice, auction transparently in the borrower's town/district, and return any surplus proceeds to the borrower.")],
     [["Gold Loan Parameter", "Regulatory Prescribed Standard", "Customer Safeguard"],
      ["Maximum LTV Ratio", "75% of gold market value", "Protection against price crashes"],
      ["Auction Notice Period", "Minimum 14 days written notice", "Right to settle before auction"],
      ["Auction Surplus Proceeds", "Must be refunded to borrower within 30 days", "Mandatory tracking audit"]]),

    ("Central_KYC_Registry_CKYCR_System", "Department of Regulation", "RBI/DOR/CKYCR-FAQ/2024",
     "Central KYC Records Registry (CKYCR) and 14-Digit KIN Number",
     [("Q1: What is Central KYC (CKYC)?",
       "A: A unified repository that stores your verified KYC documents, eliminating the need to re-submit identity papers when opening new accounts."),
      ("Q2: What is a KYC Identifier / KIN?",
       "A: A unique 14-digit number assigned to you upon successful CKYC registration. Quoting your KIN is sufficient to open accounts across all banks.")],
     [["KYC Milestone", "Operational Timeline", "Customer Benefit"],
      ["CKYC Upload by Bank", "Within 10 days of account opening", "Generation of 14-digit KIN"],
      ["Opening Second Account", "Quote KIN number only", "No physical photocopies needed"],
      ["Address Updation", "Updated across registry automatically", "Single notification point"]]),

    # 41-50: Frauds, Safe Banking & Cyber Resilience
    ("Safe_Digital_Banking_Do_and_Donts", "Department of Supervision", "RBI/DoS/CYBER-SAFE/2024",
     "BE(A)WARE - Booklet on Digital Financial Frauds & Customer Safety",
     [("Q1: Does RBI or any commercial bank ever call to ask for OTP, PIN, or CVV?",
       "A: Never. RBI and commercial banks never ask for OTP, CVV, Net Banking passwords, or card numbers over phone, SMS, or email."),
      ("Q2: What is screen-sharing app fraud?",
       "A: Fraudsters induce victims to install remote apps (AnyDesk, TeamViewer) to capture screen credentials. Never install unknown apps.")],
     [["Fraud Modus Operandi", "Pretext Used by Fraudster", "Golden Safety Rule"],
      ["Fake Customer Care Numbers", "Unpaid electricity bill / SIM expiry", "Verify numbers only on official bank websites"],
      ["Lottery / RBI Fund Email", "Prize from RBI or foreign lottery", "RBI never issues funds to individuals"],
      ["Remote Screen Share", "KYC update / refund processing", "Never download screen sharing tools"]]),

    ("Mule_Bank_Accounts_Warning", "Department of Supervision", "RBI/DoS/MULE-ACCOUNTS/2024",
     "Advisory on 'Mule Accounts' and Liability under Criminal Law",
     [("Q1: What is a Money Mule account?",
       "A: A bank account used by criminals to launder stolen money. Fraudsters pay account holders small commissions to use their accounts."),
      ("Q2: What happens if I allow someone else to receive money in my account?",
       "A: You are legally liable as a co-conspirator under criminal law and PMLA. Your account will be frozen, and you will face police arrest.")],
     [["Account Activity", "Legal Consequence", "Regulatory Action"],
      ["Lending Bank Account for Money", "Criminal prosecution under IPC / PMLA", "Immediate account freezing"],
      ["Selling Account Credentials", "Non-bailable cybercrime offense", "Permanent blacklisting across all banks"],
      ["Reporting Suspicious Deposit", "Immediate intimation to cyber helpline", "Immunity upon prompt disclosure"]]),

    ("National_Cyber_Crime_Reporting_Portal_1930", "Consumer Education & Protection", "RBI/CEPD/HELPLINE-1930/2024",
     "Golden Hour Reporting of Financial Frauds on Helpline 1930",
     [("Q1: What should I do immediately after losing money in an online fraud?",
       "A: Call National Cyber Crime Helpline '1930' immediately within the 'Golden Hour' (first 1-2 hours) and register at cybercrime.gov.in."),
      ("Q2: Why is reporting on 1930 crucial?",
       "A: It triggers the Citizen Financial Cyber Fraud Reporting and Management System (CFCFRMS), freezing the stolen funds before the fraudster withdraws cash.")],
     [["Action Step", "Immediate Action", "Outcome / Benefit"],
      ["Step 1: Call 1930 Helpline", "Report within 2 hours of debit", "Stolen money frozen in transit"],
      ["Step 2: Intimate Bank", "Block debit card, net banking & UPI", "Limits further customer liability"],
      ["Step 3: File Formal FIR", "Submit transaction IDs at police station", "Statutory record for insurance recovery"]]),

    ("SIM_Swap_and_Vishing_Frauds", "Department of Supervision", "RBI/DoS/SIM-SWAP/2024",
     "Modus Operandi: SIM Swap, Vishing, and Smishing Attacks",
     [("Q1: What is a SIM Swap fraud?",
       "A: Criminals obtain a duplicate SIM card from your telecom provider using forged documents, blocking your SIM and capturing all bank OTPs."),
      ("Q2: What are the warning signs of a SIM Swap?",
       "A: If your mobile phone suddenly loses network connectivity and shows 'No Service' for prolonged periods, contact your telecom operator immediately.")],
     [["Fraud Vector", "Vulnerability Exploited", "Preventive Safeguard"],
      ["SIM Swap Attack", "Carrier duplicate issuance", "Inquire immediately if mobile signal vanishes"],
      ["Vishing (Voice Call)", "Caller ID spoofing mimicking bank", "Hang up and dial number on bank debit card"],
      ["Smishing (Fake SMS)", "Urgent links claiming account freeze", "Never click on shortened links (bit.ly, etc.)"]]),

    ("Standing_Instructions_eMandates_on_Cards", "DPSS", "RBI/DPSS/E-MANDATE/2024",
     "Framework for Processing e-Mandates & Standing Instructions on Cards",
     [("Q1: Can OTT platforms or utilities auto-debit my credit card without intimation?",
       "A: No. Banks must send a pre-debit notification at least 24 hours prior to the actual debit with an opt-out facility."),
      ("Q2: When is Additional Factor of Authentication (AFA/OTP) required?",
       "A: For recurring e-mandate payments exceeding ₹15,000 (and ₹1,00,000 for insurance and mutual funds), OTP validation is mandatory.")],
     [["e-Mandate Threshold", "Authentication Requirement", "Customer Control"],
      ["Transactions up to ₹15,000", "No OTP needed (Pre-debit SMS 24 hrs prior)", "Can cancel mandate anytime"],
      ["Transactions > ₹15,000", "Mandatory OTP for every debit execution", "Full approval control"],
      ["Central e-Mandate Portal", "Bank portal to view/revoke all mandates", "Immediate revocation capability"]]),

    ("Grievance_Redressal_Mechanism_for_NBFCs", "Department of Regulation", "RBI/DOR/NBFC-GRIEVANCE/2024",
     "Customer Redressal Timelines and Grievance Officer in NBFCs",
     [("Q1: What must an NBFC do if I have a grievance regarding my loan?",
       "A: All NBFCs must display the name and contact details of their Grievance Redressal Officer (GRO) prominently on their website and branch."),
      ("Q2: What is the maximum time an NBFC has to resolve my complaint?",
       "A: The NBFC has 30 days. If not resolved within 30 days, you can escalate to the RBI Ombudsman.")],
     [["Escalation Level", "Designated Authority", "Resolution Timeline"],
      ["Level 1: NBFC Grievance Officer", "Contact details on loan sanction letter", "Maximum 30 calendar days"],
      ["Level 2: Internal Ombudsman", "Automatic review for large NBFCs", "Prior to any rejection"],
      ["Level 3: RBI Integrated Ombudsman", "Escalation via CMS portal", "Binding statutory award"]]),

    ("Cooperative_Banks_Supervision_and_Depositor_Safety", "Department of Supervision", "RBI/DoS/UCB-SAFETY/2024",
     "Primary (Urban) Co-operative Banks (UCBs) - Customer Protection",
     [("Q1: Are deposits in Urban Co-operative Banks safe and insured?",
       "A: Yes. All eligible co-operative banks are insured by DICGC up to ₹5,00,000 per depositor, exactly like commercial banks."),
      ("Q2: What supervisory powers does RBI have over cooperative banks?",
       "A: Under the Banking Regulation (Amendment) Act 2020, RBI has full supervisory oversight over management, auditing, and capital of co-op banks.")],
     [["Regulatory Aspect", "Legal Standard", "Depositor Safeguard"],
      ["DICGC Insurance Protection", "₹5,00,000 per depositor", "Covered under federal insurance"],
      ["RBI Supervision Rigour", "Full BR Act powers applied", "Stringent PCA triggers enforced"],
      ["Board of Management", "Mandatory professional qualifications", "Insulation from political control"]]),

    ("Housing_Finance_Companies_Fair_Practices", "Department of Regulation", "RBI/DOR/HFC-FAIR/2024",
     "Master Direction - Housing Finance Companies (HFCs) Fair Practices Code",
     [("Q1: Can housing finance companies retain my original property documents after loan closure?",
       "A: No. HFCs and banks must release all original movable/immovable property documents within 30 days of full loan repayment."),
      ("Q2: What compensation is payable if property documents are delayed or lost?",
       "A: ₹5,000 per day of delay beyond 30 days, plus the lender must bear all costs of obtaining certified duplicate copies.")],
     [["Title Document Obligation", "Mandatory Timeline", "Lender Penalty"],
      ["Release of Title Deeds", "Within 30 calendar days of loan closure", "₹5,00,000 compensation liability"],
      ["Delay Penalty", "Beyond 30 calendar days", "₹5,000 per calendar day payable to user"],
      ["Loss of Original Documents", "Lender must obtain duplicates at own cost", "Provide 30 days additional compensation"]]),

    ("Interest_Subvention_Scheme_KCC_Farmers", "FIDD", "RBI/FIDD/KCC-SUBVENTION/2024",
     "Kisan Credit Card (KCC) - Short Term Crop Loan Subvention Guidelines",
     [("Q1: What is the effective interest rate for farmers under Kisan Credit Card?",
       "A: Normal interest rate is 7% p.a. for loans up to ₹3 lakh. Farmers who repay promptly receive a 3% prompt repayment incentive, making effective rate 4% p.a."),
      ("Q2: Are collateral required for KCC loans?",
       "A: KCC loans are collateral-free up to ₹1.60 lakh (extendable to ₹2 lakh for milk/fisheries).")],
     [["KCC Parameter", "Normative Rate / Limit", "Incentivized Concession"],
      ["Base Subvention Limit", "Up to ₹3,00,000 crop loan", "Government provides 1.5% subvention"],
      ["Prompt Repayment Incentive", "Payment on or before due date", "Additional 3% discount (Net 4% p.a.)"],
      ["Collateral Exemption", "Up to ₹1,60,000", "Zero hypothecation of land"]]),

    ("Wilful_Defaulter_vs_Genuine_Business_Hardship", "Department of Regulation", "RBI/DOR/WILFUL-HARDSHIP/2024",
     "Distinction Between Wilful Default and Genuine Business Hardship",
     [("Q1: What is a Wilful Default?",
       "A: Deliberate non-payment despite having capacity, or diversion of borrowed funds, or disposing of secured property without lender knowledge."),
      ("Q2: What safeguards protect honest borrowers facing business distress?",
       "A: Honest borrowers facing distress are eligible for restructuring, moratorium, and compromise settlements under the Stressed Assets framework.")],
     [["Borrower Classification", "Prudential Definition", "Regulatory Consequence"],
      ["Genuine Hardship", "Inability to pay due to economic factors", "Eligible for restructuring & resolution"],
      ["Wilful Defaulter", "Intentional diversion or capacity to pay default", "Barred from banking system for 5 years"],
      ["Criminal Action", "Fraud / diversion of funds", "Referral to investigative agencies (CBI/ED)"]]),
]


def clean_filename(text: str) -> str:
    cleaned = re.sub(r"[^\w\s-]", "", str(text))[:45].strip()
    return cleaned.replace(" ", "_")


def create_rbi_faq_deck(filepath: str, idx: int, topic: str, dept: str, ref_no: str, title: str, faqs: list, table_data: list):
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(5.625) # 16:9 Widescreen standard

    # Color Palette: Professional Navy & Slate
    navy = RGBColor(0, 40, 85)
    slate = RGBColor(70, 80, 95)
    white = RGBColor(255, 255, 255)
    dark_text = RGBColor(30, 30, 30)
    accent_blue = RGBColor(15, 100, 180)

    # ----------------------------------------------------
    # SLIDE 1: Title & Reference Slide
    # ----------------------------------------------------
    slide_layout_title = prs.slide_layouts[6] # Blank
    s1 = prs.slides.add_slide(slide_layout_title)

    # Top Banner Accent Box
    top_box = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(1.2))
    top_box.fill.solid()
    top_box.fill.fore_color.rgb = navy
    top_box.line.color.rgb = navy

    tf_top = top_box.text_frame
    tf_top.word_wrap = True
    p_top = tf_top.paragraphs[0]
    p_top.text = "RESERVE BANK OF INDIA | CUSTOMER AWARENESS NOTIFICATION"
    p_top.font.bold = True
    p_top.font.size = Pt(14)
    p_top.font.color.rgb = white
    p_top.alignment = PP_ALIGN.CENTER

    p_top2 = tf_top.add_paragraph()
    p_top2.text = f"{dept} • Public Financial Awareness Circular • Ref: {ref_no}"
    p_top2.font.size = Pt(10)
    p_top2.font.color.rgb = RGBColor(200, 220, 245)
    p_top2.alignment = PP_ALIGN.CENTER

    # Main Title in Center
    title_box = s1.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(8.4), Inches(2.2))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    p_title.text = title
    p_title.font.bold = True
    p_title.font.size = Pt(22)
    p_title.font.color.rgb = navy
    p_title.alignment = PP_ALIGN.CENTER

    p_sub = tf_title.add_paragraph()
    p_sub.text = f"Master FAQ Guide #{idx:02d} for Bank Account Holders, Cardholders and Consumers"
    p_sub.font.size = Pt(13)
    p_sub.font.color.rgb = slate
    p_sub.alignment = PP_ALIGN.CENTER

    # Bottom Footer
    footer_box = s1.shapes.add_textbox(Inches(1.0), Inches(4.5), Inches(8.0), Inches(0.6))
    tf_foot = footer_box.text_frame
    p_foot = tf_foot.paragraphs[0]
    p_foot.text = "Issued in Public Interest under Banking Regulation Act, 1949 and Section 35A • Consumer Education Series"
    p_foot.font.size = Pt(9)
    p_foot.font.color.rgb = RGBColor(120, 120, 120)
    p_foot.alignment = PP_ALIGN.CENTER

    # ----------------------------------------------------
    # SLIDE 2: Core Customer FAQs (Text Chunks)
    # ----------------------------------------------------
    s2 = prs.slides.add_slide(prs.slide_layouts[6])

    # Header Bar
    hdr2 = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.4), Inches(9.0), Inches(0.6))
    hdr2.fill.solid()
    hdr2.fill.fore_color.rgb = navy
    hdr2.line.color.rgb = navy
    p_hdr2 = hdr2.text_frame.paragraphs[0]
    p_hdr2.text = f"Frequently Asked Questions (FAQs) - {topic.replace('_', ' ')}"
    p_hdr2.font.bold = True
    p_hdr2.font.size = Pt(13)
    p_hdr2.font.color.rgb = white

    # FAQ 1 Card
    q1_shape = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.2), Inches(9.0), Inches(1.8))
    q1_shape.fill.solid()
    q1_shape.fill.fore_color.rgb = RGBColor(245, 248, 252)
    q1_shape.line.color.rgb = RGBColor(200, 215, 235)
    tf_q1 = q1_shape.text_frame
    tf_q1.word_wrap = True
    p_q1_title = tf_q1.paragraphs[0]
    p_q1_title.text = faqs[0][0]
    p_q1_title.font.bold = True
    p_q1_title.font.size = Pt(11)
    p_q1_title.font.color.rgb = navy

    p_q1_ans = tf_q1.add_paragraph()
    p_q1_ans.text = faqs[0][1]
    p_q1_ans.font.size = Pt(10)
    p_q1_ans.font.color.rgb = dark_text

    # FAQ 2 Card
    q2_shape = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(3.2), Inches(9.0), Inches(1.8))
    q2_shape.fill.solid()
    q2_shape.fill.fore_color.rgb = RGBColor(245, 248, 252)
    q2_shape.line.color.rgb = RGBColor(200, 215, 235)
    tf_q2 = q2_shape.text_frame
    tf_q2.word_wrap = True
    p_q2_title = tf_q2.paragraphs[0]
    p_q2_title.text = faqs[1][0]
    p_q2_title.font.bold = True
    p_q2_title.font.size = Pt(11)
    p_q2_title.font.color.rgb = navy

    p_q2_ans = tf_q2.add_paragraph()
    p_q2_ans.text = faqs[1][1]
    p_q2_ans.font.size = Pt(10)
    p_q2_ans.font.color.rgb = dark_text

    # ----------------------------------------------------
    # SLIDE 3: Structured Regulatory Matrix (Table)
    # ----------------------------------------------------
    s3 = prs.slides.add_slide(prs.slide_layouts[6])

    hdr3 = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.4), Inches(9.0), Inches(0.6))
    hdr3.fill.solid()
    hdr3.fill.fore_color.rgb = navy
    hdr3.line.color.rgb = navy
    p_hdr3 = hdr3.text_frame.paragraphs[0]
    p_hdr3.text = f"Regulatory Standards & Entitlement Matrix"
    p_hdr3.font.bold = True
    p_hdr3.font.size = Pt(13)
    p_hdr3.font.color.rgb = white

    # Add Table
    num_rows = len(table_data)
    num_cols = len(table_data[0])
    table_shape = s3.shapes.add_table(num_rows, num_cols, Inches(0.5), Inches(1.3), Inches(9.0), Inches(3.4))
    table = table_shape.table

    for r_idx, row in enumerate(table_data):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(10 if r_idx > 0 else 10.5)
            if r_idx == 0:
                p.font.bold = True
                p.font.color.rgb = white
                cell.fill.solid()
                cell.fill.fore_color.rgb = navy
            else:
                p.font.color.rgb = dark_text
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(248, 250, 252) if r_idx % 2 == 1 else white

    # ----------------------------------------------------
    # SLIDE 4: Customer Escalation Flowchart Diagram
    # ----------------------------------------------------
    s4 = prs.slides.add_slide(prs.slide_layouts[6])

    hdr4 = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.4), Inches(9.0), Inches(0.6))
    hdr4.fill.solid()
    hdr4.fill.fore_color.rgb = navy
    hdr4.line.color.rgb = navy
    p_hdr4 = hdr4.text_frame.paragraphs[0]
    p_hdr4.text = "Customer Grievance Redressal Architecture & Escalation"
    p_hdr4.font.bold = True
    p_hdr4.font.size = Pt(13)
    p_hdr4.font.color.rgb = white

    # Step 1 Box
    b1 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.8), Inches(2.2), Inches(1.5))
    b1.fill.solid()
    b1.fill.fore_color.rgb = RGBColor(240, 245, 255)
    b1.line.color.rgb = accent_blue
    b1.line.width = Pt(1.5)
    tf1 = b1.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.text = "Step 1: Bank Branch\n& Principal Nodal Officer"
    p1.font.bold = True
    p1.font.size = Pt(10)
    p1.font.color.rgb = navy
    p1_sub = tf1.add_paragraph()
    p1_sub.text = "File written complaint.\nBank must resolve within 30 days."
    p1_sub.font.size = Pt(8.5)
    p1_sub.font.color.rgb = dark_text

    # Arrow 1
    a1 = s4.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(3.0), Inches(2.3), Inches(0.6), Inches(0.4))
    a1.fill.solid()
    a1.fill.fore_color.rgb = accent_blue
    a1.line.color.rgb = accent_blue

    # Step 2 Box
    b2 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(3.8), Inches(1.8), Inches(2.4), Inches(1.5))
    b2.fill.solid()
    b2.fill.fore_color.rgb = RGBColor(240, 245, 255)
    b2.line.color.rgb = accent_blue
    b2.line.width = Pt(1.5)
    tf2 = b2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    p2.text = "Step 2: Internal Ombudsman\n(Bank Apex Review)"
    p2.font.bold = True
    p2.font.size = Pt(10)
    p2.font.color.rgb = navy
    p2_sub = tf2.add_paragraph()
    p2_sub.text = "Automatic mandatory review of all rejected customer claims."
    p2_sub.font.size = Pt(8.5)
    p2_sub.font.color.rgb = dark_text

    # Arrow 2
    a2 = s4.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.4), Inches(2.3), Inches(0.6), Inches(0.4))
    a2.fill.solid()
    a2.fill.fore_color.rgb = accent_blue
    a2.line.color.rgb = accent_blue

    # Step 3 Box (Apex Ombudsman)
    b3 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(1.8), Inches(2.3), Inches(1.5))
    b3.fill.solid()
    b3.fill.fore_color.rgb = navy
    b3.line.color.rgb = navy
    tf3 = b3.text_frame
    tf3.word_wrap = True
    p3 = tf3.paragraphs[0]
    p3.text = "Step 3: RBI Integrated\nOmbudsman (RB-IOS)"
    p3.font.bold = True
    p3.font.size = Pt(10)
    p3.font.color.rgb = white
    p3_sub = tf3.add_paragraph()
    p3_sub.text = "File at cms.rbi.org.in\nAward up to ₹20,00,000 + ₹1,00,000 mental agony."
    p3_sub.font.size = Pt(8.5)
    p3_sub.font.color.rgb = RGBColor(220, 235, 255)

    # Escalation Note Footer
    note = s4.shapes.add_textbox(Inches(0.6), Inches(4.0), Inches(8.8), Inches(0.8))
    tf_note = note.text_frame
    tf_note.word_wrap = True
    pn = tf_note.paragraphs[0]
    pn.text = "Consumer Safety Rule: If complaint is rejected, partly resolved, or unaddressed after 30 days, customers can file directly with RBI Ombudsman online at zero cost."
    pn.font.size = Pt(9.5)
    pn.font.bold = True
    pn.font.color.rgb = navy

    prs.save(filepath)


def main():
    print(f"Generating 50 Customer-Focused RBI FAQ Presentations into '{OUTPUT_DIR}'...")
    for idx, item in enumerate(FAQ_TOPICS):
        topic_name, dept, ref_no, title, faqs, table_data = item
        filename = f"RBI_FAQ_{idx+1:03d}_{clean_filename(topic_name)}.pptx"
        filepath = os.path.join(OUTPUT_DIR, filename)
        create_rbi_faq_deck(filepath, idx+1, topic_name, dept, ref_no, title, faqs, table_data)
        print(f"[{idx+1:02d}/50] Generated: {filename}")

    print(f"\nDone! Successfully created 50 valid PPTX presentations in '{OUTPUT_DIR}'.")


if __name__ == "__main__":
    main()