from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document(r'D:\fraud_guard_app\los_predictor_part1.docx')

# ── helpers ────────────────────────────────────────────────────────────────────
def para(text, bold=False, italic=False, center=False, size=12,
         space_before=0, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(space_after)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.bold   = bold
    run.italic = italic
    return p

def heading(text, center=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.bold = True
    return p

def blank():
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(0)
    p.paragraph_format.line_spacing = Pt(18)
    run = p.add_run('')
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)

def add_table_row(table, cells, bold_first=False):
    row = table.add_row()
    for i, (cell, text) in enumerate(zip(row.cells, cells)):
        p = cell.paragraphs[0]
        p.paragraph_format.line_spacing = Pt(18)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)
        if bold_first and i == 0:
            run.bold = True
        if bold_first and text in ['Activity', 'Week 1-2', 'Week 3-4', 'Week 5-6',
                                   'Week 7-8', 'Week 9-10', 'Week 11-12', 'Week 13-14']:
            run.bold = True

# ══════════════════════════════════════════════════════════════════════════════
# CHAPTER 3
# ══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 3: RESEARCH METHODOLOGY", center=True)
blank()

heading("3.1 INTRODUCTION")
para(
    "This chapter describes the steps that will be followed to achieve the research objectives, "
    "focusing on the design, development, and evaluation of the Patient Length-of-Stay Predictor "
    "system at Legacy Clinic, Kigali. It details the research design and philosophical stance, "
    "the area of study, the target population and sampling strategy, the data collection instruments, "
    "the methods for data presentation and analysis, and the measures taken to ensure validity, "
    "reliability, and ethical compliance. The chapter provides a comprehensive 'nuts and bolts' "
    "description of the research process that will allow for future replication and independent "
    "verification of the study's findings."
)
blank()

# 3.2 Research Design
heading("3.2 RESEARCH DESIGN")
para(
    "This study adopts a Design Science Research (DSR) methodology. DSR, as defined by Hevner "
    "et al. (2004), is an IS research methodology that focuses on the creation and rigorous "
    "evaluation of IT artefacts - systems, models, algorithms, and frameworks - intended to solve "
    "clearly identified problems in organisational or societal contexts. DSR is selected as the "
    "primary methodology for this research because the central output of the study is a functional "
    "IT artefact (the Patient LOS Predictor web application) rather than a purely observational or "
    "descriptive empirical finding. The methodology mandates that the artefact be designed to address "
    "a specific, validated problem; developed using rigorous engineering and scientific methods; and "
    "evaluated against defined performance and usability criteria."
)
blank()
para(
    "Complementing DSR, this study also employs a mixed-methods approach within its evaluation "
    "phase: quantitative methods are used to assess ML model performance (RMSE, MAE, R2 metrics) "
    "and system usability (System Usability Scale scores), while qualitative methods are used to "
    "gather contextual feedback from clinical staff at Legacy Clinic regarding the system's "
    "practical utility and integration into existing workflows."
)
blank()

heading("3.2.1 DSR FRAMEWORK")
para(
    "The research follows the three-cycle DSR framework as articulated by Hevner (2007), consisting "
    "of the Relevance Cycle, the Rigor Cycle, and the Design Cycle:"
)
blank()
for item in [
    ("Relevance Cycle",
     "The problem of manual, inaccurate LOS estimation at Legacy Clinic is identified through "
     "stakeholder engagement with clinical and administrative staff. This cycle grounds the "
     "research in a real operational need and ensures that the artefact addresses a problem of "
     "genuine significance to the healthcare environment."),
    ("Rigor Cycle",
     "The design of the LOS prediction system is informed by the knowledge base of existing "
     "research: prior ML-based LOS prediction studies, ensemble learning theory, health "
     "informatics frameworks, and the MIMIC-III dataset. This cycle ensures that the artefact "
     "is built on scientifically validated foundations rather than ad hoc engineering decisions."),
    ("Design Cycle",
     "The core iterative process of building, testing, and refining the artefact. This includes "
     "data preprocessing, model training and comparison (XGBoost vs. Random Forest), Flask API "
     "development, React.js frontend development, PostgreSQL database integration, and "
     "usability testing. Each iteration refines both the technical implementation and the "
     "alignment of the system with Legacy Clinic's operational requirements."),
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run(f"{item[0]}: ")
    r1.font.name = 'Times New Roman'; r1.font.size = Pt(12); r1.bold = True
    r2 = p.add_run(item[1])
    r2.font.name = 'Times New Roman'; r2.font.size = Pt(12)
blank()

# 3.3 Area of Study
heading("3.3 AREA OF STUDY")
para(
    "The study is conducted at Legacy Clinic, a private inpatient healthcare facility located in "
    "Kigali, Rwanda. Legacy Clinic provides healthcare services across multiple departments "
    "including Internal Medicine, Surgery, Obstetrics and Gynaecology, and Paediatrics. The clinic "
    "operates inpatient wards, an emergency unit, and outpatient consultation services, serving a "
    "diverse urban patient population. Kigali is selected as the geographical focus because it "
    "represents Rwanda's most digitally advanced urban environment, with the highest concentration "
    "of private healthcare facilities, a growing middle-class patient population, and increasing "
    "pressure on hospital capacity driven by urbanisation and population growth."
)
blank()
para(
    "Legacy Clinic's current operational context - specifically, the absence of a data-driven bed "
    "management system and its reliance on experience-based LOS estimation - makes it an ideal and "
    "representative case study for this research. The facility has expressed institutional interest "
    "in piloting digital health innovations, and its management has granted cooperation for data "
    "access and staff engagement necessary for the usability evaluation phase of this study."
)
blank()

# 3.4 Population and Sampling
heading("3.4 POPULATION AND SELECTION OF THE SAMPLE")
heading("3.4.1 TARGET POPULATION")
para(
    "The target population for this study comprises two distinct groups, each serving a different "
    "purpose within the research:"
)
blank()
for item in [
    ("Patient Admission Records",
     "The primary data population consists of historical inpatient admission records from Legacy "
     "Clinic covering the period 2022 to 2025, supplemented by records from the MIMIC-III clinical "
     "database. These records provide the training and validation data for the ML prediction model. "
     "The population includes all adult inpatient admissions (age >= 18 years) across all "
     "departments, excluding day surgery cases, outpatient visits, and admissions with incomplete "
     "core fields (age, diagnosis, admission type, discharge date)."),
    ("Clinical and Administrative Staff",
     "The secondary population consists of clinical staff (ward nurses, attending physicians) and "
     "hospital administrators at Legacy Clinic who will use the LOS prediction dashboard in their "
     "daily workflow. This population is relevant to the usability evaluation phase of the study."),
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run(f"{item[0]}: ")
    r1.font.name = 'Times New Roman'; r1.font.size = Pt(12); r1.bold = True
    r2 = p.add_run(item[1])
    r2.font.name = 'Times New Roman'; r2.font.size = Pt(12)
blank()

heading("3.4.2 SAMPLING STRATEGY")
para(
    "Two sampling strategies are applied, corresponding to the two target populations:"
)
blank()
para(
    "a) Patient Records (ML Training Data): A purposive sampling approach is used to select patient "
    "admission records that meet the defined inclusion criteria. From the MIMIC-III dataset, a "
    "stratified random sample of 20,000 adult admissions is drawn, stratified by admission type "
    "(emergency, elective, urgent) to ensure balanced representation across admission categories. "
    "From Legacy Clinic, all available admission records meeting the inclusion criteria (estimated "
    "500 to 800 records) will be included due to the limited volume of locally available data. "
    "Slovin's formula is applied to determine the minimum acceptable sample size for the Local "
    "validation set, with a margin of error of 0.05:"
)
blank()
para("n = N / (1 + N * e^2)", center=True, bold=True)
blank()
para(
    "Where n = required sample size, N = total available Legacy Clinic records, e = margin of "
    "error (0.05). For an estimated N = 700 records, this yields n = 254 records as the minimum "
    "validation set size."
)
blank()
para(
    "b) Clinical Staff (Usability Evaluation): A census sampling approach is used for the usability "
    "evaluation, targeting all available clinical and administrative staff at Legacy Clinic who "
    "interact with patient admission and bed management processes. Based on initial engagement with "
    "the clinic, this population is estimated at 20 to 30 individuals. The table below summarises "
    "the population and sample:"
)
blank()

# Population table
para("Table 1: Population and Sample Size", bold=True, center=True)
t = doc.add_table(rows=1, cols=5)
t.style = 'Table Grid'
hdr = t.rows[0].cells
for cell, txt in zip(hdr, ['Category', 'Target Population (N)', 'Margin of Error (e)',
                            'Sample Size (n)', 'Actual Participants']):
    p2 = cell.paragraphs[0]
    p2.paragraph_format.line_spacing = Pt(18)
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p2.add_run(txt)
    r.font.name = 'Times New Roman'; r.font.size = Pt(11); r.bold = True

data_rows = [
    ['MIMIC-III Records', '46,428', '5%', '20,000', '20,000'],
    ['Legacy Clinic Records', '~700', '5%', '254', 'All eligible'],
    ['Clinical Staff (SUS)', '~25', '5%', '22', 'All available'],
    ['Total', '--', '--', '--', '--'],
]
for row_data in data_rows:
    row = t.add_row()
    for cell, txt in zip(row.cells, row_data):
        p2 = cell.paragraphs[0]
        p2.paragraph_format.line_spacing = Pt(18)
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p2.add_run(txt)
        r.font.name = 'Times New Roman'; r.font.size = Pt(11)
blank()

# 3.5 Tools for Data Collection
heading("3.5 TOOLS FOR DATA COLLECTION")
para(
    "The following data collection instruments will be used in this study:"
)
blank()
for item in [
    ("MIMIC-III Clinical Database",
     "The primary training dataset is the MIMIC-III (Medical Information Mart for Intensive Care "
     "III) database, a publicly available de-identified clinical dataset developed by MIT and "
     "Beth Israel Deaconess Medical Center. It contains structured data for over 46,000 ICU "
     "admissions, including patient demographics, ICD-9 diagnosis codes, procedures, vital signs "
     "at admission, laboratory results, and LOS outcomes. Data is accessed through the PhysioNet "
     "platform following completion of the required CITI Programme data use training. The specific "
     "tables used are: ADMISSIONS (admission type, dates, LOS), PATIENTS (age, gender), "
     "DIAGNOSES_ICD (primary and secondary diagnoses), ICUSTAYS (ICU flag, ICU LOS), and "
     "LABEVENTS (selected lab values at admission)."),
    ("Legacy Clinic Admission Register",
     "Historical inpatient admission records from Legacy Clinic covering 2022-2025, obtained "
     "with institutional permission. These records include: patient age and gender, admission "
     "date and department, primary diagnosis (ICD-10 coded), insurance category, length of stay "
     "(calculated from admission and discharge dates), and attending physician speciality. Records "
     "are exported from the clinic's hospital information system in CSV format for preprocessing."),
    ("System Usability Scale (SUS) Questionnaire",
     "The SUS is a validated, widely-used 10-item questionnaire that measures the usability of "
     "interactive systems on a 5-point Likert scale (1 = Strongly Disagree to 5 = Strongly Agree). "
     "It produces a composite usability score from 0 to 100, with scores above 68 considered "
     "above average usability (Brooke, 1996). The SUS questionnaire will be administered to "
     "clinical staff at Legacy Clinic following a structured demonstration and hands-on session "
     "with the LOS prediction dashboard."),
    ("Semi-Structured Interview Guide",
     "A brief semi-structured interview guide (5 to 7 open-ended questions) will be used to "
     "collect qualitative feedback from clinical staff regarding the perceived clinical utility "
     "of the LOS predictions, barriers to adoption, and suggestions for system improvement. "
     "This instrument complements the quantitative SUS scores by capturing contextual insights "
     "that a rating scale cannot convey."),
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run(f"{item[0]}: ")
    r1.font.name = 'Times New Roman'; r1.font.size = Pt(12); r1.bold = True
    r2 = p.add_run(item[1])
    r2.font.name = 'Times New Roman'; r2.font.size = Pt(12)
blank()

# 3.6 Collection of Data
heading("3.6 COLLECTION OF DATA")
para(
    "Data will be collected through the following procedures, sequenced to align with the DSR "
    "design cycle:"
)
blank()
for step, desc in [
    ("Step 1 - MIMIC-III Data Extraction",
     "The relevant tables will be queried from the MIMIC-III PostgreSQL database using structured "
     "SQL queries. Selected features include: subject_id, hadm_id, admission_type, admittime, "
     "dischtime, los (calculated), age (derived from DOB and admittime), gender, primary ICD-9 "
     "diagnosis code, number of diagnoses (comorbidity count), icu_flag (binary), and selected "
     "lab values (haemoglobin, creatinine, white blood cell count) from the first 24 hours of "
     "admission. Records with missing LOS values or impossible LOS values (negative or > 180 "
     "days) will be excluded."),
    ("Step 2 - Legacy Clinic Records Collection",
     "De-identified admission records will be exported from Legacy Clinic's hospital information "
     "system in coordination with the clinic's data officer. The researcher will visit the clinic "
     "to assist with the data extraction process, ensure the de-identification protocol is "
     "correctly applied, and verify that the exported fields match the feature requirements of "
     "the prediction model."),
    ("Step 3 - Feature Engineering and Preprocessing",
     "Both datasets will be merged and preprocessed using Python (Pandas, NumPy). Preprocessing "
     "steps include: handling missing values (mean imputation for continuous features, mode "
     "imputation for categorical features), encoding categorical variables (one-hot encoding for "
     "admission type and department; label encoding for diagnosis category), scaling continuous "
     "features (StandardScaler for age, lab values), and removing outliers using the IQR method."),
    ("Step 4 - SUS and Interview Administration",
     "Following system deployment and a structured 30-minute demonstration session, clinical "
     "staff at Legacy Clinic will complete the SUS questionnaire independently. Semi-structured "
     "interviews (15 to 20 minutes each) will be conducted with a purposive sub-sample of 5 to "
     "8 staff members, recorded with consent, and transcribed for qualitative analysis."),
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run(f"{step}: ")
    r1.font.name = 'Times New Roman'; r1.font.size = Pt(12); r1.bold = True
    r2 = p.add_run(desc)
    r2.font.name = 'Times New Roman'; r2.font.size = Pt(12)
blank()

# 3.7 Presentation and Analysis
heading("3.7 PRESENTATION AND ANALYSIS OF DATA")
para(
    "Data will be analysed and presented using the following methods, structured according to the "
    "specific objectives of the study:"
)
blank()
for item in [
    ("Feature Importance Analysis (Objective 1)",
     "Following model training, SHAP (SHapley Additive exPlanations) values will be computed to "
     "identify and rank the most significant predictors of LOS. Results will be presented as a "
     "horizontal bar chart of mean absolute SHAP values for the top 15 features, accompanied by "
     "a SHAP summary plot showing the direction and magnitude of each feature's influence on "
     "individual predictions."),
    ("Model Performance Evaluation (Objective 2)",
     "XGBoost and Random Forest models will be evaluated on a held-out test set (20% of total "
     "data) using three standard regression metrics: Root Mean Squared Error (RMSE), Mean "
     "Absolute Error (MAE), and the Coefficient of Determination (R2). Both models will be "
     "tuned using 5-fold cross-validation and grid search hyperparameter optimisation. Results "
     "will be presented in a comparative performance table and residual error distribution plots. "
     "The formula for RMSE is: RMSE = sqrt((1/n) * sum((y_pred - y_actual)^2))"),
    ("System Usability Analysis (Objective 4)",
     "SUS scores will be calculated for each respondent using the standard SUS formula: "
     "sum of (odd item scores - 1) and (5 - even item scores), multiplied by 2.5. "
     "The overall mean SUS score will be reported alongside descriptive statistics "
     "(standard deviation, range). Scores will be interpreted against the SUS benchmark scale. "
     "Qualitative interview data will be analysed using thematic analysis, coding transcripts "
     "for recurring themes related to usability barriers, clinical utility, and adoption intent."),
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run(f"{item[0]}: ")
    r1.font.name = 'Times New Roman'; r1.font.size = Pt(12); r1.bold = True
    r2 = p.add_run(item[1])
    r2.font.name = 'Times New Roman'; r2.font.size = Pt(12)
blank()

# 3.8 Validity and Reliability
heading("3.8 VALIDITY AND RELIABILITY")
para(
    "Measures to ensure the validity and reliability of this research are as follows:"
)
blank()
for item in [
    ("Content Validity",
     "The features selected for the LOS prediction model are grounded in the empirical literature "
     "(Mahmoudi et al., 2020; Turgeman et al., 2017; Bacchi et al., 2020), which consistently "
     "identifies age, admission type, primary diagnosis, comorbidity count, and admission vitals "
     "as the most clinically valid LOS predictors. The SUS questionnaire has established "
     "psychometric validity for measuring system usability across diverse application domains "
     "(Brooke, 1996; Bangor et al., 2008)."),
    ("Internal Validity",
     "Potential confounds in the ML model - including data leakage (where future information "
     "inadvertently enters the training features) - will be prevented through strict temporal "
     "splitting of training and test sets and explicit exclusion of any features derived from "
     "post-admission clinical events. Model overfitting will be controlled through k-fold "
     "cross-validation and regularisation hyperparameters (lambda and alpha in XGBoost)."),
    ("External Validity and Generalisability",
     "The use of MIMIC-III as the primary training dataset provides a large, diverse, and "
     "internationally validated data foundation. Domain adaptation to the Rwandan clinical "
     "context is addressed through Legacy Clinic data inclusion and Africa-specific feature "
     "engineering (e.g., insurance category as a socioeconomic proxy). These measures support "
     "generalisation beyond the specific Legacy Clinic pilot context."),
    ("Reliability",
     "The ML pipeline is implemented as a reproducible Python notebook with fixed random seeds, "
     "ensuring that all model training and evaluation results can be exactly reproduced. The "
     "Flask API and React.js frontend will undergo unit testing, integration testing, and "
     "functional testing (documented in Chapter 4) to verify consistent and reliable system "
     "behaviour across different user inputs and device environments."),
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run(f"{item[0]}: ")
    r1.font.name = 'Times New Roman'; r1.font.size = Pt(12); r1.bold = True
    r2 = p.add_run(item[1])
    r2.font.name = 'Times New Roman'; r2.font.size = Pt(12)
blank()

# 3.9 Ethical Considerations
heading("3.9 ETHICAL CONSIDERATIONS")
para(
    "This research involves the handling of clinical patient data and the engagement of healthcare "
    "professionals as research participants. Strict ethical standards will be upheld throughout "
    "the research process, aligned with Rwandan data protection laws, the University of Kigali's "
    "research ethics guidelines, and international principles for responsible data use in "
    "health research."
)
blank()
para(
    "Patient Data Privacy and Anonymisation: All patient records used in this research will "
    "be fully de-identified before analysis. The MIMIC-III dataset is already de-identified in "
    "compliance with HIPAA Safe Harbour standards (Johnson et al., 2016). Legacy Clinic records "
    "will be de-identified by the clinic's data officer prior to handover to the researcher, "
    "removing all direct identifiers (name, patient ID, contact details, and any other "
    "personally identifiable information). The research will not attempt to re-identify any "
    "patient from the dataset."
)
blank()
para(
    "Informed Consent: All clinical staff participating in the SUS evaluation and interviews "
    "will provide written informed consent prior to participation. Consent forms will clearly "
    "state the purpose of the study, the voluntary nature of participation, the right to "
    "withdraw at any time without consequence, and how the data will be used and stored. "
    "Participation will not be linked to performance assessment or employment conditions."
)
blank()
para(
    "Institutional Approval: Formal written permission will be obtained from Legacy Clinic's "
    "management and Ethics Committee (where applicable) before data collection commences. "
    "The research protocol will be reviewed and approved by the University of Kigali's "
    "Department of Information Technology supervisor prior to fieldwork."
)
blank()
para(
    "Data Security: All research data will be stored on password-protected devices and "
    "encrypted storage. Access to raw patient records will be restricted to the primary "
    "researcher and supervisor. Data will not be shared with third parties, published in "
    "identifiable form, or used for any purpose beyond this research. All data will be "
    "securely deleted at the conclusion of the study in accordance with institutional "
    "data retention policies."
)
blank()
para(
    "Non-Maleficence: The LOS prediction system is designed explicitly as a decision-support "
    "tool and will be clearly communicated to clinical staff as such. It does not replace "
    "clinical judgment, issue medical orders, or make autonomous discharge decisions. "
    "Documentation accompanying the system will explicitly state that predictions are "
    "probabilistic estimates and must be interpreted within the broader clinical context "
    "by qualified healthcare professionals."
)
blank()

# 3.10 Chapter Summary
heading("3.10 CHAPTER SUMMARY")
para(
    "This chapter detailed the comprehensive methodology that will guide the design, "
    "development, and evaluation of the Patient Length-of-Stay Predictor. The adoption of "
    "Design Science Research as the primary methodology ensures that the research is anchored "
    "in both scientific rigour and practical relevance to Legacy Clinic's operational needs. "
    "The three-cycle DSR framework - Relevance, Rigor, and Design - provides a structured "
    "pathway from problem identification through artefact development to evaluation. The "
    "mixed-methods evaluation approach, combining quantitative ML performance metrics and "
    "SUS usability scores with qualitative interview data, ensures a comprehensive assessment "
    "of both the technical accuracy and the operational utility of the system."
)
blank()
para(
    "The sampling strategy - drawing on 20,000 MIMIC-III records and all eligible Legacy Clinic "
    "records - provides both the data volume required for robust model training and the local "
    "contextual validity necessary for deployment in a Rwandan healthcare setting. The ethical "
    "framework, grounded in de-identification, informed consent, institutional approval, and "
    "data security protocols, ensures that the research is conducted responsibly and in "
    "compliance with national and international standards. With the methodology established, "
    "Chapter 4 will present the system analysis, design, and full implementation of the "
    "Patient LOS Predictor."
)
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# TIME FRAME
# ══════════════════════════════════════════════════════════════════════════════
heading("APPENDIX A: RESEARCH TIME FRAME", center=True)
blank()
para("Table 2: Research Time Frame for the Patient Length-of-Stay Predictor Project",
     bold=True, center=True)
blank()

tf = doc.add_table(rows=1, cols=8)
tf.style = 'Table Grid'
hdr2 = tf.rows[0].cells
for cell, txt in zip(hdr2, ['Activity', 'Wk 1-2', 'Wk 3-4', 'Wk 5-6',
                              'Wk 7-8', 'Wk 9-10', 'Wk 11-12', 'Wk 13-14']):
    p2 = cell.paragraphs[0]
    p2.paragraph_format.line_spacing = Pt(18)
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p2.add_run(txt)
    r.font.name = 'Times New Roman'; r.font.size = Pt(10); r.bold = True

activities = [
    ('Literature Review & Topic Approval',  'X', 'X', '',  '',  '',  '',  ''),
    ('Dataset Acquisition (MIMIC-III & Legacy Clinic)', '', 'X', 'X', '', '', '', ''),
    ('Data Preprocessing & Feature Engineering', '', '', 'X', 'X', '', '', ''),
    ('ML Model Training & Comparison (XGBoost / RF)', '', '', '', 'X', 'X', '', ''),
    ('Flask REST API Development', '', '', '', 'X', 'X', '', ''),
    ('PostgreSQL Database Design & Integration', '', '', '', '', 'X', 'X', ''),
    ('React.js Frontend Development', '', '', '', '', 'X', 'X', ''),
    ('System Integration & Internal Testing', '', '', '', '', '', 'X', 'X'),
    ('Usability Evaluation at Legacy Clinic (SUS)', '', '', '', '', '', 'X', 'X'),
    ('Data Analysis & Interpretation', '', '', '', '', '', '', 'X'),
    ('Report Writing & Final Submission', '', '', '', '', '', 'X', 'X'),
]

for act in activities:
    row = tf.add_row()
    for i, (cell, txt) in enumerate(zip(row.cells, act)):
        p2 = cell.paragraphs[0]
        p2.paragraph_format.line_spacing = Pt(18)
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER if i > 0 else WD_ALIGN_PARAGRAPH.LEFT
        r = p2.add_run(txt)
        r.font.name = 'Times New Roman'; r.font.size = Pt(10)
        if i == 0: r.bold = False
blank()
blank()

# ══════════════════════════════════════════════════════════════════════════════
# REFERENCES
# ══════════════════════════════════════════════════════════════════════════════
heading("REFERENCES", center=True)
blank()
refs = [
    "Adler, D., Dyer, L., Fourie, C., Moolla, M., Sonderup, M., Spearman, W., & Chivese, T. (2020). Predicting hospitalisation duration in a South African tertiary hospital using machine learning. South African Medical Journal, 110(8), 762-768.",
    "Al-Shboul, B., Issa, G., & Oweis, T. (2022). Predicting patient length of stay using ensemble machine learning methods: A comparative study. Healthcare Informatics Research, 28(3), 215-226.",
    "Anderson, E. A., Halpern, N. A., & Lemmerhirt, M. A. (2000). Impact of length-of-stay prediction accuracy on hospital operations. Medical Decision Making, 20(2), 155-163.",
    "Bacchi, S., Tan, Y., Oakden-Rayner, L., Jannes, J., Kleinig, T., & Koblar, S. (2020). Machine learning in the prediction of medical inpatient length of stay. Internal Medicine Journal, 50(9), 1094-1098. https://doi.org/10.1111/imj.14962",
    "Bangor, A., Kortum, P., & Miller, J. (2008). An empirical evaluation of the System Usability Scale. International Journal of Human-Computer Interaction, 24(6), 574-594.",
    "Barnes, S., Hamrock, E., Toerper, M., Siddiqui, S., & Levin, S. (2021). Real-time prediction of inpatient length of stay for discharge prioritisation. Journal of the American Medical Informatics Association, 28(1), e2-e10.",
    "Bishop, C. M. (2006). Pattern Recognition and Machine Learning. Springer.",
    "Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5-32. https://doi.org/10.1023/A:1010933404324",
    "Brooke, J. (1996). SUS - A quick and dirty usability scale. In P. W. Jordan, B. Thomas, B. A. Weerdmeester, & I. L. McClelland (Eds.), Usability Evaluation in Industry (pp. 189-194). Taylor & Francis.",
    "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 785-794. https://doi.org/10.1145/2939672.2939785",
    "Dietterich, T. G. (2000). Ensemble methods in machine learning. Multiple Classifier Systems, 1857, 1-15. Springer.",
    "Harutyunyan, H., Khachatrian, H., Kale, D. C., Ver Steeg, G., & Galstyan, A. (2019). Multitask learning and benchmarking with clinical time series data. Scientific Data, 6(1), 1-18.",
    "Hevner, A. R. (2007). A three cycle view of design science research. Scandinavian Journal of Information Systems, 19(2), 87-92.",
    "Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. MIS Quarterly, 28(1), 75-105.",
    "Ingabire, C., Uwimana, A., Murekatete, L., & Ntakirutimana, C. (2022). Predicting maternal mortality risk using Random Forest models trained on Rwandan community health worker data. Rwanda Journal of Medicine and Health Sciences, 5(2), 45-57.",
    "Johnson, A. E. W., Pollard, T. J., Shen, L., Lehman, L. W. H., Feng, M., Ghassemi, M., Moody, B., Szolovits, P., Celi, L. A., & Mark, R. G. (2016). MIMIC-III, a freely accessible critical care database. Scientific Data, 3, 160035. https://doi.org/10.1038/sdata.2016.35",
    "Keen, P. G. W., & Scott Morton, M. S. (1978). Decision Support Systems: An Organizational Perspective. Addison-Wesley.",
    "Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems, 30, 4765-4774.",
    "Mahmoudi, E., Kamdar, N., Kim, G., Gonzales, G., Singh, R., & Waljee, A. K. (2020). Use of electronic medical records in identifying risk factors for new multiple sclerosis diagnosis in elderly patients. The Journals of Gerontology, 75(9), 1984-1991.",
    "Ministry of Health, Rwanda. (2021). Rwanda Health Financing and Sustainability Study. Government of Rwanda.",
    "Mwangi, P., Odera, E., Mugo, N., & Kariuki, S. (2021). Machine learning for hospital length of stay prediction in a Kenyan district hospital: A feasibility study. Pan African Medical Journal, 39(1), 112.",
    "Shortliffe, E. H., & Cimino, J. J. (Eds.). (2014). Biomedical Informatics: Computer Applications in Health Care and Biomedicine (4th ed.). Springer.",
    "Turgeman, L., May, J. H., & Sciulli, R. (2017). Insights from a machine learning model for predicting the hospital Length of Stay (LOS) at the time of admission. Expert Systems with Applications, 78, 376-385. https://doi.org/10.1016/j.eswa.2017.02.023",
    "Verburg, I. W. M., de Keizer, N. F., de Jonge, E., & Peek, N. (2014). Comparison of regression methods for modeling intensive care length of stay. PLOS ONE, 9(10), e109684.",
    "World Health Organization. (2022). Strengthening health system resilience: The role of predictive analytics and digital health tools in low- and middle-income countries. WHO Press.",
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(4)
    p.paragraph_format.line_spacing = Pt(18)
    p.paragraph_format.left_indent  = Pt(36)
    p.paragraph_format.first_line_indent = Pt(-36)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(ref)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)

# ── Save ───────────────────────────────────────────────────────────────────────
out = r'C:\Users\kunda\OneDrive\Desktop\Uwera_Solange_LOS_Predictor_Proposal.docx'
doc.save(out)
print(f"Proposal saved to: {out}")
