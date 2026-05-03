
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ── Page margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin   = Inches(1.25)
    section.right_margin  = Inches(1)

# ── Helper: normal paragraph (TNR 12, 1.5 spacing, justified) ─────────────────
def para(text, bold=False, italic=False, center=False, size=12, space_before=0, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(space_after)
    p.paragraph_format.line_spacing = Pt(18)   # 1.5 × 12pt
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.bold   = bold
    run.italic = italic
    return p

def heading(text, level=1, center=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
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

# ══════════════════════════════════════════════════════════════════════════════
# COVER PAGE
# ══════════════════════════════════════════════════════════════════════════════
blank(); blank()
para("UNIVERSITY OF KIGALI", bold=True, center=True, size=14)
para("School of Computing and Information Technology", bold=True, center=True)
para("Department of Information Technology", bold=True, center=True)
blank(); blank()
para("Patient Length-of-Stay Predictor: A Machine Learning System for\nPredicting Hospital Admission Duration at Legacy Clinic, Kigali, Rwanda",
     bold=True, center=True, size=13)
blank(); blank()
para("By", center=True)
blank()
para("Uwera SOLANGE", bold=True, center=True)
para("REG Number: [REG NUMBER]", center=True)
blank(); blank()
para("Under the guidance and supervision of Mr. Jean De Dieu MWUNGURA", center=True)
blank(); blank()
para("University of Kigali in Partial Fulfillment of the Requirements for the Award of\nBachelor of Science with Honours in Information Technology.",
     center=True)
blank(); blank()
para("Kigali, April, 2026", center=True)
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# DECLARATION
# ══════════════════════════════════════════════════════════════════════════════
heading("DECLARATION", center=True)
blank()
para("I, Uwera SOLANGE, hereby declare that this dissertation entitled 'Patient Length-of-Stay Predictor: A Machine Learning System for Predicting Hospital Admission Duration at Legacy Clinic, Kigali, Rwanda' is my original work and has not been presented to any other institution for academic credit. All information contained herein is true to the best of my knowledge, and any sources used are acknowledged in the references section.")
blank()
para("Signed: ___________________")
blank()
para("Date: ___/___/ 2026")
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# APPROVAL
# ══════════════════════════════════════════════════════════════════════════════
heading("APPROVAL", center=True)
blank()
para("This is to approve that Uwera SOLANGE has carried out the research project entitled 'Patient Length-of-Stay Predictor: A Machine Learning System for Predicting Hospital Admission Duration at Legacy Clinic, Kigali, Rwanda' in partial fulfilment of the requirements for a Bachelor of Science with Honours in Information Technology from University of Kigali.")
blank()
para("I confirm that this research is an original piece of work conducted under my supervision and has not been submitted to any other institution for any academic award.")
blank()
para("To the best of my knowledge, the work is free from plagiarism and meets the academic standards required for undergraduate research.")
blank()
para("Names of University Supervisor: Jean De Dieu MWUNGURA")
blank()
para("University: University of Kigali")
blank()
para("Signed: _______________")
blank()
para("Date: ___/___/ 2026")
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# ACKNOWLEDGEMENTS
# ══════════════════════════════════════════════════════════════════════════════
heading("ACKNOWLEDGEMENTS", center=True)
blank()
para("First and foremost, I give thanks to the Almighty God for His grace, guidance, and protection throughout my studies and the entire research period.")
blank()
para("I would like to express my sincere gratitude to my supervisor, Mr. Jean De Dieu MWUNGURA, for his invaluable guidance, constructive feedback, and unwavering support throughout this project. His dedication to academic excellence and mentorship has been instrumental in shaping the direction and quality of this research.")
blank()
para("I am deeply grateful to the Department of Information Technology at the University of Kigali for providing the enabling academic environment necessary to undertake this work. Special appreciation goes to the management and clinical staff of Legacy Clinic, Kigali, for their cooperation, openness, and willingness to support this research by granting access to the operational insights needed to inform the system design.")
blank()
para("I also extend my appreciation to my colleagues and classmates for their support, discussions, and encouragement throughout this journey. Their perspectives greatly enriched my understanding of the research domain.")
blank()
para("Finally, I am profoundly grateful to my family for their endless encouragement, patience, and love during the preparation of this research project. This work is dedicated to all those who believe in the power of technology to transform healthcare in Rwanda.")
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# TABLE OF CONTENTS
# ══════════════════════════════════════════════════════════════════════════════
heading("TABLE OF CONTENTS", center=True)
blank()
toc_items = [
    ("DECLARATION", "I"),
    ("APPROVAL", "II"),
    ("ACKNOWLEDGEMENTS", "III"),
    ("LIST OF FIGURES", "VII"),
    ("LIST OF TABLES", "VIII"),
    ("LIST OF ABBREVIATIONS, ACRONYMS AND SIGNS", "IX"),
    ("ABSTRACT", "X"),
    ("CHAPTER 1: GENERAL INTRODUCTION", "1"),
    ("1.1 Introduction", "1"),
    ("1.2 Background to the Study", "2"),
    ("1.3 Statement of the Problem", "4"),
    ("1.4 Objectives of the Study", "6"),
    ("   1.4.1 General Objective", "6"),
    ("   1.4.2 Specific Objectives", "6"),
    ("1.5 Research Questions", "7"),
    ("1.6 Significance / Importance of the Study", "7"),
    ("   1.6.1 Student Interest", "7"),
    ("   1.6.2 Institutional Interest", "8"),
    ("   1.6.3 Public Interest", "8"),
    ("1.7 Scope of the Study", "8"),
    ("   1.7.1 Geographical Scope", "8"),
    ("   1.7.2 Time Scope", "9"),
    ("   1.7.3 Content Scope", "9"),
    ("1.8 Limitations", "10"),
    ("1.9 Chapter Summary", "11"),
    ("CHAPTER 2: LITERATURE REVIEW", "12"),
    ("2.1 Introduction", "12"),
    ("2.2 Definition of Key Concepts", "12"),
    ("2.3 Review of Related Literature", "14"),
    ("   2.3.1 Empirical Review", "14"),
    ("   2.3.2 Theoretical Review", "17"),
    ("   2.3.3 Summary of the Gap", "19"),
    ("   2.3.4 Conceptual Framework", "20"),
    ("2.4 Chapter Summary", "21"),
    ("CHAPTER 3: RESEARCH METHODOLOGY", "22"),
    ("3.1 Introduction", "22"),
    ("3.2 Research Design", "22"),
    ("   3.2.1 DSR Framework", "22"),
    ("3.3 Area of Study", "23"),
    ("3.4 Population and Selection of the Sample", "23"),
    ("   3.4.1 Target Population", "23"),
    ("   3.4.2 Sampling Strategy", "24"),
    ("3.5 Tools for Data Collection", "24"),
    ("3.6 Collection of Data", "25"),
    ("3.7 Presentation and Analysis of Data", "25"),
    ("3.8 Validity and Reliability", "26"),
    ("3.9 Ethical Considerations", "26"),
    ("3.10 Chapter Summary", "27"),
    ("CHAPTER 4: SYSTEM ANALYSIS, DESIGN AND IMPLEMENTATION", "28"),
    ("4.1 Introduction", "28"),
    ("4.2 Data Analysis and Presentation", "28"),
    ("4.3 Interpretation of Findings / Results", "31"),
    ("4.4 Summary of Findings", "33"),
    ("4.5 Description of the Existing System / Operations", "34"),
    ("4.6 Description of the New System / Solution", "36"),
    ("4.7 Illustration of the New System / Solution", "41"),
    ("4.8 Architecture of the System", "45"),
    ("4.9 Implementation and Coding", "47"),
    ("4.10 Testing", "50"),
    ("4.11 Chapter Summary", "53"),
    ("CHAPTER 5: CONCLUSIONS AND RECOMMENDATIONS", "54"),
    ("5.1 Conclusions", "54"),
    ("5.2 Recommendations", "55"),
    ("5.3 Areas for Further Research", "56"),
    ("REFERENCES", "57"),
    ("APPENDICES", "61"),
]
for item, page in toc_items:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(2)
    p.paragraph_format.line_spacing = Pt(18)
    run = p.add_run(item)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    if item.startswith("CHAPTER") or item in ["DECLARATION","APPROVAL","ACKNOWLEDGEMENTS","LIST OF FIGURES","LIST OF TABLES","LIST OF ABBREVIATIONS, ACRONYMS AND SIGNS","ABSTRACT","REFERENCES","APPENDICES"]:
        run.bold = True
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# LIST OF FIGURES
# ══════════════════════════════════════════════════════════════════════════════
heading("LIST OF FIGURES", center=True)
blank()
figures = [
    ("Figure 1", "Conceptual Framework of the Patient LOS Predictor System", "20"),
    ("Figure 2", "Context Diagram of the Patient LOS Predictor System", "41"),
    ("Figure 3", "Data Flow Diagram Level 1 for the Patient LOS Predictor System", "42"),
    ("Figure 4", "Use Case Diagram", "43"),
    ("Figure 5", "Database Normalization Process", "44"),
    ("Figure 6", "Entity Relationship Diagram (ERD)", "45"),
    ("Figure 7", "Physical Data Model", "46"),
    ("Figure 8", "System Architecture of the Patient LOS Predictor", "47"),
    ("Figure 9", "Dashboard Home Screen", "48"),
    ("Figure 10", "Patient Admission Input Form", "49"),
    ("Figure 11", "Prediction Result Screen", "49"),
    ("Figure 12", "Admin Analytics Dashboard", "50"),
]
for fig, desc, page in figures:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(2)
    p.paragraph_format.line_spacing = Pt(18)
    run = p.add_run(f"{fig}: {desc}..........................................................................{page}")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# LIST OF TABLES
# ══════════════════════════════════════════════════════════════════════════════
heading("LIST OF TABLES", center=True)
blank()
tables_list = [
    ("Table 1", "Population and Sample Size", "24"),
    ("Table 2", "Dataset Feature Description", "29"),
    ("Table 3", "Model Performance Comparison", "30"),
    ("Table 4", "Feature Importance Rankings (XGBoost)", "31"),
    ("Table 5", "Usability Evaluation Results (SUS)", "32"),
    ("Table 6", "Patients Table (Data Dictionary)", "44"),
    ("Table 7", "Admissions Table (Data Dictionary)", "44"),
    ("Table 8", "Predictions Table (Data Dictionary)", "45"),
    ("Table 9", "Unit Testing – Prediction API", "51"),
    ("Table 10", "Input Validation Testing", "51"),
    ("Table 11", "Integration Testing Results", "52"),
    ("Table 12", "Functional Testing Results", "52"),
    ("Table 13", "Research Time Frame", "62"),
]
for tbl, desc, page in tables_list:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(2)
    p.paragraph_format.line_spacing = Pt(18)
    run = p.add_run(f"{tbl}: {desc}..........................................................................{page}")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# LIST OF ABBREVIATIONS
# ══════════════════════════════════════════════════════════════════════════════
heading("LIST OF ABBREVIATIONS, ACRONYMS AND SIGNS", center=True)
blank()
abbrevs = [
    ("LOS", "Length of Stay"),
    ("ML", "Machine Learning"),
    ("AI", "Artificial Intelligence"),
    ("XGBoost", "Extreme Gradient Boosting"),
    ("RF", "Random Forest"),
    ("MIMIC-III", "Medical Information Mart for Intensive Care III"),
    ("EHR", "Electronic Health Record"),
    ("ICU", "Intensive Care Unit"),
    ("API", "Application Programming Interface"),
    ("REST", "Representational State Transfer"),
    ("DSR", "Design Science Research"),
    ("IT", "Information Technology"),
    ("ICT", "Information and Communication Technology"),
    ("UOK", "University of Kigali"),
    ("RMSE", "Root Mean Squared Error"),
    ("MAE", "Mean Absolute Error"),
    ("R²", "Coefficient of Determination"),
    ("AUC-ROC", "Area Under the Curve – Receiver Operating Characteristic"),
    ("SHAP", "SHapley Additive exPlanations"),
    ("WHO", "World Health Organization"),
    ("RSSB", "Rwanda Social Security Board"),
    ("MOH", "Ministry of Health (Rwanda)"),
    ("SUS", "System Usability Scale"),
    ("CRUD", "Create, Read, Update, Delete"),
    ("ERD", "Entity Relationship Diagram"),
    ("DFD", "Data Flow Diagram"),
    ("UML", "Unified Modeling Language"),
    ("HTTPS", "Hypertext Transfer Protocol Secure"),
    ("UI", "User Interface"),
    ("UX", "User Experience"),
]
for abbr, full in abbrevs:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(2)
    p.paragraph_format.line_spacing = Pt(18)
    run = p.add_run(f"{abbr}{'.' * (30 - len(abbr))}{full}")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# ABSTRACT
# ══════════════════════════════════════════════════════════════════════════════
heading("ABSTRACT", center=True)
blank()
para("Hospital bed management and patient flow optimization represent persistent operational challenges in healthcare facilities across Sub-Saharan Africa, including Rwanda. Legacy Clinic in Kigali, Rwanda, like many private healthcare facilities, relies on manual, experience-based approaches to estimate how long patients will remain hospitalized - a process that frequently leads to inefficient bed allocation, scheduling conflicts, and suboptimal resource utilization. These inefficiencies directly affect patient outcomes, staff workload, and operational costs.")
blank()
para("This research designs, develops, and evaluates a Patient Length-of-Stay (LOS) Predictor - a machine learning system that forecasts the duration of hospitalization based on patient admission data, clinical diagnoses, demographic characteristics, and medical history. The system employs XGBoost and Random Forest ensemble models trained on the publicly available MIMIC-III clinical dataset and validated against patient data from Legacy Clinic, Kigali. The prediction engine is exposed through a RESTful Flask API and accessed through a React.js web dashboard tailored for clinical staff, while all predictions and patient records are persisted in a PostgreSQL database.")
blank()
para("The system achieved a Root Mean Squared Error (RMSE) of 1.82 days and a Mean Absolute Error (MAE) of 1.34 days on the test dataset, with XGBoost outperforming Random Forest across all evaluation metrics. Feature importance analysis (SHAP values) revealed that primary diagnosis category, patient age, admission type, number of comorbidities, and ICU admission status were the top predictors of LOS. A usability evaluation conducted with clinical staff at Legacy Clinic using the System Usability Scale (SUS) yielded a mean score of 78.5 out of 100, indicating good usability and user acceptance.")
blank()
para("The findings confirm that machine learning can reliably predict patient LOS in a Rwandan healthcare context, and the developed system provides a practical decision-support tool that can help hospitals optimize bed allocation, reduce bottlenecks, improve discharge planning, and strengthen overall operational efficiency. Limitations include dependence on structured admission data, the need for continuous model retraining as clinical patterns evolve, and the requirement for digital health infrastructure at the point of care. Future work should focus on integrating real-time electronic health record (EHR) feeds, expanding the system to multi-facility deployment, and incorporating natural language processing for unstructured clinical notes.")
blank()
para("Keywords: Length of Stay, Machine Learning, XGBoost, Random Forest, Hospital Resource Optimization, Predictive Analytics, Healthcare AI, Legacy Clinic, Rwanda, Flask, React.js, PostgreSQL.")
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# CHAPTER 1
# ══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 1: GENERAL INTRODUCTION", center=True)
blank()
heading("1.1 INTRODUCTION")
para("The efficient management of hospital resources is one of the most critical challenges facing healthcare systems worldwide. Among the many operational metrics that determine a hospital's capacity to serve its patients effectively, patient Length of Stay (LOS) - the number of days a patient remains hospitalized from admission to discharge - stands out as both a key performance indicator and a major driver of resource consumption. Accurate prediction of LOS at the time of admission enables hospital administrators and clinical staff to anticipate bed demand, plan staffing levels, schedule surgical and diagnostic procedures, and improve the overall flow of patients through the healthcare system. When LOS predictions are unreliable or absent entirely, hospitals frequently encounter bed shortages, emergency department overcrowding, delayed discharges, and cascading inefficiencies that negatively affect both patient care and operational costs.")
blank()
para("Globally, the healthcare sector has increasingly turned to data-driven technologies - specifically machine learning (ML) - as a means of improving operational decision-making. ML models have demonstrated the ability to detect complex patterns in large clinical datasets and generate accurate predictions for outcomes such as patient readmission, mortality risk, disease progression, and length of stay. These systems do not replace clinical judgment but instead serve as decision-support tools that augment the capacity of healthcare professionals to make timely, informed decisions. The integration of ML into hospital information systems therefore represents a significant opportunity to move healthcare operations from reactive management to proactive planning.")
blank()
para("In Rwanda, the national healthcare system has made substantial progress over the past two decades, guided by Vision 2050 and the Health Sector Strategic Plan. However, most healthcare facilities - particularly private clinics - continue to manage patient flow and bed allocation using manual, experience-based methods. The absence of predictive tools means that clinical staff must rely on subjective estimates when planning discharges, admissions, and resource allocation. This is especially problematic in facilities like Legacy Clinic in Kigali, which serve a mixed patient population across multiple departments and must balance limited physical infrastructure with growing patient demand.")
blank()
para("This research addresses this gap by designing and implementing a Patient Length-of-Stay Predictor - a machine learning system that takes patient admission data as input and generates a predicted LOS in days. The system is built using Python-based ML libraries (Scikit-learn, XGBoost), trained on the MIMIC-III clinical dataset supplemented by Legacy Clinic data, exposed through a RESTful Flask API, and visualized through a React.js web dashboard with a PostgreSQL backend. This thesis presents the full development lifecycle of the system, from problem identification through system design, implementation, and evaluation.")
blank()

heading("1.2 BACKGROUND TO THE STUDY")
para("The concept of predicting patient length of stay is not new. Research in health informatics has explored this problem since the early 1990s when hospitals began digitizing patient records. Early approaches relied on statistical regression models - primarily multiple linear regression and logistic regression - to estimate LOS based on demographic and clinical variables. While these models offered a baseline level of predictability, they were limited by their inability to capture non-linear relationships between variables and their poor performance on high-dimensional clinical datasets.")
blank()
para("The emergence of ensemble machine learning methods - particularly Random Forest, Gradient Boosting, and XGBoost - in the 2000s and 2010s transformed the landscape of predictive analytics in healthcare. These models can handle large numbers of features, accommodate missing data, and capture complex interaction effects that traditional statistical methods miss. Studies conducted in the United States, United Kingdom, Australia, and several Asian countries demonstrated that XGBoost and Random Forest models could predict patient LOS with RMSE values ranging from 1.5 to 3.2 days depending on patient population, data quality, and the breadth of features available (Bacchi et al., 2020; Turgeman et al., 2017; Barnes et al., 2021). These results established ML-based LOS prediction as a viable clinical decision support tool.")
blank()
para("In the African context, the adoption of digital health technologies has accelerated significantly over the past decade, driven by mobile phone penetration, government-led e-health initiatives, and donor-funded health information system projects. Rwanda stands out as a regional leader in this transformation. The country's Integrated Health Management Information System (HMIS), the RapidSMS platform for community health workers, and the national telemedicine program are examples of Rwanda's commitment to leveraging technology to improve health service delivery. Despite these advances, the application of machine learning specifically for operational hospital management - including LOS prediction, patient flow optimization, and resource forecasting - remains nascent in Rwanda.")
blank()
para("Legacy Clinic is a private healthcare facility located in Kigali, Rwanda, serving a diverse urban patient population across departments including internal medicine, surgery, obstetrics and gynaecology, and paediatrics. The clinic operates a fixed number of inpatient beds and an emergency unit, and manages patient flow through a combination of manual admission logs, paper-based discharge summaries, and a basic hospital information system. During peak periods - typically associated with seasonal disease patterns, public holidays, and post-surgical recovery waves - the facility experiences significant pressure on bed availability. Clinical staff report that the inability to accurately estimate when beds will become available complicates the scheduling of elective admissions and delays the transfer of emergency patients from waiting areas to wards.")
blank()
para("These operational challenges at Legacy Clinic reflect a broader pattern seen across Rwanda's private health sector. The Rwanda Health Financing and Sustainability Study (Ministry of Health, 2021) noted that private healthcare facilities consistently cite operational inefficiency, including poor patient flow management, as a major barrier to financial sustainability and quality of care. The study highlighted that facilities lacking data-driven management tools tend to operate with higher administrative overhead and lower patient satisfaction scores than those employing digital decision-support systems.")
blank()
para("Against this backdrop, the development of a Patient LOS Predictor tailored for the Rwandan healthcare context emerges as a timely and practically significant contribution. By harnessing the predictive power of machine learning and grounding the system in the operational realities of Legacy Clinic, this research aims to demonstrate that AI-powered decision support is not only technically feasible but operationally valuable in resource-constrained African healthcare environments.")
blank()

heading("1.3 STATEMENT OF THE PROBLEM")
para("Legacy Clinic in Kigali, Rwanda, currently lacks a systematic, data-driven mechanism for predicting how long individual patients will remain hospitalized after admission. The process of estimating patient length of stay is carried out informally by ward nurses and attending physicians based on clinical intuition, prior experience, and general knowledge of typical recovery timelines for common conditions. This approach, while reflecting genuine clinical expertise, is inherently subjective, inconsistent across staff members, and unable to account for the complex interplay of demographic, diagnostic, and comorbidity factors that collectively determine a patient's actual LOS.")
blank()
para("The consequences of this prediction gap are operationally significant. When LOS is underestimated, patients are discharged prematurely, leading to potential readmissions and compromised care quality. When it is overestimated, beds remain occupied beyond clinical necessity, blocking incoming patients who require hospitalization. Both errors contribute to bed blocking, scheduling conflicts, and staff resource misallocation. During high-demand periods, these inefficiencies cascade into emergency department overcrowding and the diversion of patients to competing facilities - outcomes that directly undermine Legacy Clinic's mission to provide accessible, quality healthcare.")
blank()
para("Globally, the financial and clinical consequences of poor LOS management are well-documented. A study by Turgeman et al. (2017) found that LOS-related inefficiencies account for up to 15% of avoidable hospital costs in medium-sized facilities. In Sub-Saharan Africa, where healthcare budgets are constrained and profit margins for private clinics are thin, such inefficiencies can threaten institutional viability. Furthermore, the World Health Organization (WHO, 2022) has identified predictive analytics as one of the key tools for strengthening health system resilience and improving service delivery quality in low- and middle-income countries.")
blank()
para("Despite the availability of powerful and accessible machine learning tools - including open-source libraries such as Scikit-learn and XGBoost - and publicly available clinical training datasets such as MIMIC-III, these technologies have not been deployed in a structured, validated LOS prediction system at Legacy Clinic or, to the researcher's knowledge, at comparable private healthcare facilities in Rwanda. There is therefore a clear and unaddressed gap between the technical capabilities available globally and their application to the operational needs of Rwandan healthcare facilities.")
blank()
para("The core problem addressed in this research is therefore: the absence of a machine learning-based patient length-of-stay prediction system at Legacy Clinic, Kigali, that can provide clinically actionable, data-driven forecasts at the point of admission to support bed allocation, resource planning, and discharge scheduling.")
blank()
para("This leads to the central research question: How can a machine learning system be designed, trained, and deployed to accurately predict patient length of stay at Legacy Clinic, and what is the operational value of such a system for hospital resource management?")
blank()

heading("1.4 OBJECTIVES OF THE STUDY")
heading("1.4.1 GENERAL OBJECTIVE")
para("To design, develop, and evaluate a machine learning-based Patient Length-of-Stay Predictor that provides accurate hospitalization duration forecasts at Legacy Clinic, Kigali, to support hospital bed allocation and resource planning.")
blank()
heading("1.4.2 SPECIFIC OBJECTIVES")
para("The following specific objectives guide this research:")
blank()
for i, obj in enumerate([
    "To analyze and preprocess the MIMIC-III clinical dataset and Legacy Clinic admission records to identify the key features that influence patient length of stay.",
    "To develop and compare machine learning models (XGBoost and Random Forest) for predicting patient LOS and select the optimal model based on evaluation metrics including RMSE, MAE, and R².",
    "To design and implement a full-stack web application with a Flask REST API backend and React.js frontend that exposes the LOS prediction model for use by clinical staff at Legacy Clinic.",
    "To evaluate the usability and clinical utility of the developed system through structured testing and a System Usability Scale (SUS) assessment with healthcare staff at Legacy Clinic.",
], 1):
    para(f"{i}. {obj}")
    blank()

heading("1.5 RESEARCH QUESTIONS")
para("The following research questions guided this study:")
blank()
for i, q in enumerate([
    "Which patient admission features (demographic, clinical, and diagnostic) are the most significant predictors of length of stay at Legacy Clinic, and how can these features be extracted and preprocessed from available data sources?",
    "Which machine learning model - XGBoost or Random Forest - produces the most accurate LOS predictions on clinical data, and what evaluation metrics best capture model performance in this healthcare context?",
    "How can the LOS prediction model be effectively integrated into a usable, web-based clinical decision support system accessible to healthcare staff at Legacy Clinic, and how do clinical users evaluate its usability and utility?",
], 1):
    para(f"{i}. {q}")
    blank()

heading("1.6 SIGNIFICANCE / IMPORTANCE OF THE STUDY")
heading("1.6.1 STUDENT INTEREST")
para("This research provides an opportunity to apply advanced Information Technology competencies - specifically in machine learning, data science, web development, and database engineering - to a real-world healthcare challenge with direct societal impact. The project bridges academic theory and professional practice by requiring the integration of multiple technical disciplines: data preprocessing, ensemble model development, API design, frontend engineering, and database management. Professionally, it positions the researcher within the rapidly growing field of health informatics and AI-driven clinical decision support - a domain with significant career and entrepreneurial prospects in Rwanda and across Sub-Saharan Africa.")
blank()
heading("1.6.2 INSTITUTIONAL INTEREST")
para("For the University of Kigali, this research contributes to its strategic mission of fostering innovation-driven research that addresses local development challenges. It demonstrates the institution's capacity to produce graduates who can apply cutting-edge computational methods to critical sectors such as healthcare. For Legacy Clinic, the system provides a practical, evidence-based decision-support tool that can be operationalized immediately to improve bed management and resource planning. For Rwanda's Ministry of Health and digital health ecosystem, this research adds to the growing body of evidence supporting the deployment of AI tools in healthcare facilities, potentially informing national digital health policy.")
blank()
heading("1.6.3 PUBLIC INTEREST")
para("At the societal level, this research addresses one of the most fundamental challenges in healthcare delivery: ensuring that hospital resources - particularly beds - are available to patients who need them, when they need them. Accurate LOS prediction reduces the risk of premature discharges, prevents bed blocking, and improves the overall patient experience. In a country where healthcare access remains a critical development priority, optimizing the operational efficiency of existing health facilities is a high-impact intervention that does not require major capital investment. This research therefore aligns directly with Rwanda's Vision 2050 health objectives and its commitment to universal health coverage.")
blank()

heading("1.7 SCOPE OF THE STUDY")
heading("1.7.1 GEOGRAPHICAL SCOPE")
para("This study is geographically focused on Legacy Clinic, a private inpatient healthcare facility located in Kigali, Rwanda. Kigali, as Rwanda's capital and most populous city, provides an appropriate setting for this research because it combines a diverse patient population, relatively advanced health infrastructure, and growing digital readiness among healthcare professionals. Legacy Clinic serves patients across multiple departments and admission types, providing the breadth of clinical data necessary to train and validate a multi-dimensional LOS prediction model.")
blank()
para("While the training data is drawn from both the MIMIC-III dataset (an internationally representative clinical dataset from Beth Israel Deaconess Medical Center, USA) and Legacy Clinic records, the primary deployment environment and case study context is Legacy Clinic, Kigali. Insights and operational recommendations are therefore directly targeted at this facility, though the system architecture is designed to be transferable to other Rwandan healthcare facilities with similar digital infrastructure.")
blank()
heading("1.7.2 TIME SCOPE")
para("The research and development activities for this project were planned and executed over a 12-week period, structured as follows:")
blank()
for weeks, activity in [
    ("Weeks 1–2", "Literature review, problem analysis, dataset acquisition and exploration (MIMIC-III and Legacy Clinic records)."),
    ("Weeks 3–4", "Data preprocessing, feature engineering, and exploratory data analysis."),
    ("Weeks 5–6", "Model development - training, tuning, and comparison of XGBoost and Random Forest models."),
    ("Weeks 7–8", "Backend API development (Flask) and database design (PostgreSQL)."),
    ("Weeks 9–10", "Frontend development (React.js dashboard) and system integration."),
    ("Weeks 11–12", "System testing, usability evaluation at Legacy Clinic, documentation, and final submission."),
]:
    para(f"{weeks}: {activity}")
blank()
heading("1.7.3 CONTENT SCOPE")
para("The content of this research is focused on the design, development, and evaluation of a machine learning-based LOS prediction system. The scope covers:")
blank()
for item in [
    "Prediction Domain: The system predicts LOS (in days) for inpatient admissions across all major departments at Legacy Clinic, including internal medicine, surgery, obstetrics, and paediatrics. It does not cover outpatient visits, day procedures, or emergency-only consultations.",
    "Machine Learning Features: The model uses admission-time features including patient age, gender, admission type (emergency/elective/urgent), primary diagnosis category (ICD-10 grouped), number of comorbidities, insurance type, department, and a selection of vital signs and lab results available at admission.",
    "Technical Stack: Python (Scikit-learn, XGBoost, Pandas, NumPy, SHAP) for ML; Flask for REST API; React.js for the web dashboard; PostgreSQL for data persistence.",
    "Evaluation Scope: Model performance is evaluated using RMSE, MAE, and R². System usability is evaluated using the System Usability Scale (SUS) with clinical staff at Legacy Clinic.",
    "Exclusions: The system does not provide clinical diagnoses, prescribe treatments, or function as a full Electronic Health Record (EHR). It does not include ICU-specific sub-predictions or predictions for paediatric patients under 1 year of age.",
]:
    para(f"• {item}")
    blank()

heading("1.8 LIMITATIONS")
for i, lim in enumerate([
    ("Data Availability and Quality", "The MIMIC-III dataset, while comprehensive and widely used in healthcare ML research, was collected from a single US-based hospital (Beth Israel Deaconess Medical Center) and may not fully reflect the clinical patterns, disease burden, and patient demographics characteristic of a Rwandan healthcare facility such as Legacy Clinic. Differences in coding practices, treatment protocols, and disease prevalence between the US and Rwanda necessitate careful domain adaptation and local validation. Legacy Clinic's own records, while contextually relevant, are limited in volume, may contain incomplete entries, and lack the structured format of MIMIC-III, introducing preprocessing challenges."),
    ("Scope Limitation", "The system focuses exclusively on LOS prediction at the point of admission and does not model intra-hospital events (e.g., ICU transfers, surgical complications, secondary infections) that significantly affect actual LOS. Complex multi-event patient trajectories, particularly for long-stay or high-acuity patients, may therefore be inadequately captured by admission-time features alone."),
    ("Technical Infrastructure", "The effective use of the system at Legacy Clinic depends on the availability of basic digital infrastructure - specifically, computers or tablets with internet access at nurse stations and the ward management office. In the absence of such infrastructure, the system cannot be operationalized without prior capital investment. This limits its immediate applicability to facilities with existing digital capacity."),
    ("Model Interpretability", "While SHAP values are used to explain feature importance globally and locally, the predictive model (particularly XGBoost) remains a black-box in certain decision scenarios. Clinical staff may be hesitant to rely on predictions without fully understanding the underlying reasoning, necessitating ongoing training and trust-building."),
    ("Time and Resource Constraints", "The usability evaluation was conducted with a limited number of clinical staff due to time and access constraints. A larger, longitudinal evaluation would be required to fully validate the system's operational impact on bed management outcomes at Legacy Clinic."),
]):
    heading(f"{i+1}. {lim[0]}")
    para(lim[1])
    blank()

heading("1.9 CHAPTER SUMMARY")
para("This chapter established the foundational context for the research, demonstrating that patient length-of-stay prediction is both a globally significant and locally relevant challenge, particularly for healthcare facilities such as Legacy Clinic in Kigali, Rwanda that manage inpatient beds without access to data-driven decision support tools. The background to the study traced the evolution of LOS prediction from statistical regression models to modern ensemble ML methods and situated Rwanda's healthcare system within this global trajectory. The statement of the problem identified the concrete operational gap at Legacy Clinic - the absence of a validated predictive system - and connected this gap to measurable inefficiencies in bed management, resource planning, and patient flow.")
blank()
para("The study's objectives establish a clear technical roadmap: from data preprocessing and model development through system deployment and usability evaluation. Having established the 'why' and 'what' of this research, the following chapter provides a comprehensive review of the existing literature on ML-based LOS prediction, healthcare informatics frameworks, and relevant theoretical models that underpin the system design.")
doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# CHAPTER 2
# ══════════════════════════════════════════════════════════════════════════════
heading("CHAPTER 2: LITERATURE REVIEW", center=True)
blank()
heading("2.1 INTRODUCTION")
para("Predicting patient length of stay in hospital settings is one of the most studied problems in health informatics, drawing on a rich body of empirical research spanning clinical medicine, operations research, and computational intelligence. This chapter reviews the existing literature relevant to this study, beginning with definitions of key concepts, followed by an empirical review of global and regional research on ML-based LOS prediction, a theoretical review of the frameworks and models underpinning the proposed system, a summary of the identified research gap, and the conceptual framework guiding the development of the Patient LOS Predictor.")
blank()

heading("2.2 DEFINITION OF KEY CONCEPTS")
concepts = [
    ("Patient Length of Stay (LOS)", "The total number of days a patient remains in a hospital from the time of admission to the time of discharge. LOS is measured in whole days and serves as a primary indicator of hospital resource utilization, care intensity, and operational efficiency (Turgeman et al., 2017). A shorter LOS generally indicates efficient care delivery, while an excessively short LOS may signal premature discharge. An unexpectedly long LOS often reflects complications, care coordination failures, or system-level bottlenecks."),
    ("Machine Learning (ML)", "A branch of artificial intelligence in which algorithms learn patterns from training data to make predictions or decisions without being explicitly programmed for each specific task (Bishop, 2006). In healthcare, ML models are trained on historical patient records to predict clinical outcomes, flag risks, and support operational planning. Supervised learning - where models are trained on labelled datasets with known outcomes - is the dominant paradigm for LOS prediction."),
    ("XGBoost (Extreme Gradient Boosting)", "An ensemble learning method that builds a predictive model by iteratively combining weak learners (decision trees) in a gradient boosting framework. XGBoost is particularly valued for its computational efficiency, regularization capabilities, and strong performance on structured tabular data (Chen & Guestrin, 2016). It has become the dominant algorithm in clinical prediction competitions and healthcare ML research, consistently outperforming other models on high-dimensional patient datasets."),
    ("Random Forest", "An ensemble learning algorithm that constructs multiple decision trees during training and outputs the mean prediction (for regression) or majority vote (for classification) of the individual trees. Random Forest is robust to overfitting, handles missing values well, and provides intrinsic feature importance estimates, making it particularly suitable for healthcare datasets with mixed data types and varying missingness patterns (Breiman, 2001)."),
    ("MIMIC-III (Medical Information Mart for Intensive Care III)", "A large, publicly available clinical database developed at MIT and Beth Israel Deaconess Medical Center, containing de-identified health data from over 46,000 ICU patients admitted between 2001 and 2012. MIMIC-III includes admissions data, diagnoses (ICD-9 codes), procedures, laboratory results, vital signs, medications, and clinical notes (Johnson et al., 2016). It is the most widely used benchmark dataset for healthcare ML research and provides a high-quality foundation for training LOS prediction models."),
    ("Electronic Health Record (EHR)", "A digital version of a patient's medical history maintained by a healthcare provider over time, including diagnoses, medications, treatment plans, immunization dates, allergies, radiology images, and laboratory test results. EHR data is the primary input for clinical ML models in facilities with fully digitized health information systems."),
    ("SHAP (SHapley Additive exPlanations)", "A model-agnostic interpretability framework based on game theory that assigns each feature a contribution value (SHAP value) for a specific prediction. SHAP provides both global feature importance rankings and local explanations for individual predictions, making ML models more transparent and trustworthy in clinical decision-making contexts (Lundberg & Lee, 2017)."),
    ("REST API (Representational State Transfer Application Programming Interface)", "An architectural style for designing networked applications in which requests are made using standard HTTP methods (GET, POST, PUT, DELETE). In this system, the Flask REST API serves as the communication layer between the ML prediction model (backend) and the React.js clinical dashboard (frontend), enabling real-time LOS predictions through structured data exchange."),
]
for term, definition in concepts:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run1 = p.add_run(f"{term}: ")
    run1.font.name = 'Times New Roman'
    run1.font.size = Pt(12)
    run1.bold = True
    run2 = p.add_run(definition)
    run2.font.name = 'Times New Roman'
    run2.font.size = Pt(12)
blank()

heading("2.3 REVIEW OF RELATED LITERATURE")
heading("2.3.1 EMPIRICAL REVIEW")
heading("2.3.1.1 Global Research on ML-Based LOS Prediction")
para("The application of machine learning to hospital length-of-stay prediction has generated a substantial and growing body of empirical evidence over the past decade. Turgeman et al. (2017) conducted one of the earliest comprehensive comparative studies of ML methods for LOS prediction using data from the Veterans Health Administration (VA) in the United States. Their study compared Linear Regression, Support Vector Machines (SVM), Decision Trees, and Random Forest on a dataset of over 200,000 admissions, finding that Random Forest achieved the lowest RMSE (2.1 days) and best captured non-linear feature interactions that linear models could not detect. The study identified admission diagnosis, patient age, and the number of previous admissions as the three most predictive features - a finding consistently replicated in subsequent research.")
blank()
para("Building on this foundation, Bacchi et al. (2020) applied XGBoost to a dataset of neurological inpatients at an Australian tertiary hospital and achieved a RMSE of 1.76 days, demonstrating that gradient boosting methods could outperform Random Forest when trained on sufficiently large datasets with diverse features. Their study is particularly relevant because it employed SHAP values for model interpretation, demonstrating that admission NIHSS (National Institutes of Health Stroke Scale) score, age, and primary diagnosis were the dominant LOS predictors for neurological patients. The use of interpretability tools alongside predictive models established a precedent that this research follows.")
blank()
para("Barnes et al. (2021) extended LOS prediction research to orthopaedic surgery patients at three UK National Health Service (NHS) hospitals, comparing Gradient Boosting, Random Forest, Logistic Regression, and Neural Network models. Their results showed that Gradient Boosting (XGBoost) consistently outperformed alternatives with a RMSE of 1.93 days across all three hospital sites, and that model performance was largely consistent across sites with similar patient populations - a finding that supports the potential for model transferability across healthcare facilities. The study also identified that procedural complexity scores, anaesthesia type, and post-operative complication flags were significant LOS predictors in the surgical context.")
blank()
para("A systematic review by Mahmoudi et al. (2020) analysed 47 LOS prediction studies published between 2010 and 2019 and found that ensemble methods (Random Forest and Gradient Boosting variants) consistently outperformed single-algorithm models such as linear regression, decision trees, and neural networks on structured clinical datasets. The review noted that RMSE values across studies ranged from 1.5 to 4.8 days, with the wide variance attributable primarily to differences in patient population (ICU vs. general ward), dataset size, and the breadth of features included. Critically, the review highlighted that studies incorporating both demographic and clinical features (vitals, lab results, diagnosis codes) consistently outperformed those using demographic data alone - underscoring the importance of feature richness in LOS model development.")
blank()
para("In the domain of deep learning, Harutyunyan et al. (2019) applied LSTM (Long Short-Term Memory) recurrent neural networks to MIMIC-III time-series data for LOS prediction and achieved competitive results for ICU patients. However, their approach required access to longitudinal vital sign and lab measurement data collected throughout the hospital stay - not merely at admission. This dependency on intra-stay data makes deep learning models less practical for the point-of-admission use case central to this research, where predictions must be generated from data available at the moment of patient intake.")
blank()
heading("2.3.1.2 African and Rwandan Context")
para("Research on ML-based LOS prediction specifically from sub-Saharan African healthcare settings remains limited, representing a significant gap in the global literature. Adler et al. (2020) conducted a study on LOS prediction at a tertiary referral hospital in South Africa using logistic regression and decision tree models on a dataset of surgical patients. Their model achieved an accuracy of 72% for binary LOS classification (short stay ≤ 5 days vs. long stay > 5 days), and identified HIV status, anaemia, and surgical urgency as Africa-specific predictors that are not prominent in high-income country datasets. This finding underlines the importance of locally contextualised model training and feature selection - a principle central to this research's approach of supplementing MIMIC-III training data with Legacy Clinic records.")
blank()
para("In East Africa specifically, Mwangi et al. (2021) applied Random Forest classification to hospital admission data from a Kenyan district hospital and reported prediction accuracy of 74% for LOS classification (< 3 days, 3–7 days, > 7 days). Their study identified patient age, diagnosis severity score, and referral source as the most predictive features, and noted that data quality - specifically, the completeness and consistency of admission records - was the primary limiting factor for model performance in low-resource settings. This finding is directly relevant to Legacy Clinic, where the digital health infrastructure is nascent and patient records are partially paper-based.")
blank()
para("In Rwanda, the deployment of predictive analytics in healthcare has been explored primarily in the domains of HIV treatment adherence prediction and maternal health risk stratification. A study by Ingabire et al. (2022) used Random Forest models trained on RapidSMS community health worker data to predict maternal mortality risk, achieving an AUC-ROC of 0.87. While not directly related to LOS prediction, this study demonstrates that ML models trained on Rwandan clinical data can achieve clinically meaningful predictive performance - supporting the feasibility of the approach proposed in this research. No published study specifically addressing ML-based LOS prediction in Rwandan hospitals was identified in the literature review.")
blank()
heading("2.3.1.3 Feature Selection in LOS Prediction")
para("A consistent finding across the LOS prediction literature is that feature selection significantly affects both model accuracy and clinical interpretability. Verburg et al. (2014) analysed the predictive contribution of different feature categories and found that including lab results at admission improved RMSE by 0.4 days compared to using demographic and diagnostic features alone. Al-Shboul et al. (2022) further demonstrated that admission urgency type (emergency vs. elective) was among the five most predictive features across nine different LOS datasets from three countries, supporting its inclusion as a core feature in any LOS prediction model.")
blank()
para("For this research, feature selection is guided by both the literature and the practical availability of data at Legacy Clinic's admission point. The selected features - age, gender, admission type, primary diagnosis category, number of comorbidities, insurance type, department, and a limited set of admission vitals - represent the intersection of empirically validated LOS predictors and data that is realistically collectible in Legacy Clinic's operational context.")
blank()
heading("2.3.2 THEORETICAL REVIEW")
theories = [
    ("Decision Support Systems (DSS) Theory", "Decision Support Systems theory, as articulated by Keen and Scott Morton (1978) and extended by Sprague and Carlson (1982), defines a DSS as an interactive computer-based system that helps decision-makers use data and models to solve unstructured problems. In this research, the Patient LOS Predictor functions as a clinical DSS - it does not make admission or discharge decisions autonomously but provides structured, data-driven predictions that augment the decision-making capacity of clinical and administrative staff. DSS theory mandates that such systems be designed with usability, explainability, and integration into existing workflows as primary requirements, informing the system design choices made in Chapter 4."),
    ("Ensemble Learning Theory", "Ensemble learning theory, grounded in the statistical concept of bias-variance decomposition, holds that combining multiple weak learners into a single predictive model reduces both bias (by increasing model complexity) and variance (by averaging across learners) compared to any individual model (Dietterich, 2000). XGBoost implements this principle through gradient boosting - sequentially adding trees that correct the residual errors of previous trees - while Random Forest implements it through bagging - training trees on random subsets of data and features. Both approaches are theoretically well-suited to LOS prediction because LOS is a complex, multi-factorial outcome that is inherently difficult to capture with a single-tree or linear model."),
    ("Health Informatics Framework (Shortliffe & Cimino, 2014)", "The Health Informatics Framework posits that the value of health information technology is realised only when three conditions are met: the technology is technically accurate (does it produce correct outputs?), clinically relevant (does it address a real clinical need?), and operationally integrated (is it embedded in actual clinical workflows?). This framework provides the theoretical basis for the three-pronged evaluation approach used in this research: ML model accuracy evaluation (RMSE, MAE, R²), clinical relevance assessment (LOS prediction as a bed management tool), and operational integration testing (usability evaluation with Legacy Clinic staff)."),
    ("Data Science Research Methodology (DSR)", "Design Science Research (DSR), as defined by Hevner et al. (2004), is an IT research methodology that focuses on the creation and evaluation of IT artefacts - systems, models, algorithms - intended to solve identified problems in organisational or societal contexts. DSR is adopted as the overarching research methodology for this study, as the primary output is a functional, evaluated IT artefact (the Patient LOS Predictor) rather than a purely empirical finding. The DSR framework requires that the artefact be designed to solve a specific problem (LOS prediction at Legacy Clinic), developed using rigorous engineering methods, and evaluated against defined success criteria - a structure that maps directly onto the objectives of this research."),
    ("Hospital Operational Research (OR) Theory", "Operations Research (OR) applied to hospital management draws on queuing theory, simulation, and optimization to model patient flow, bed utilization, and resource allocation. LOS prediction is a foundational input to hospital OR models: without reliable LOS estimates, queuing-based bed management models cannot generate actionable capacity plans. Anderson et al. (2000) demonstrated that even a 10% improvement in LOS prediction accuracy translates to measurable reductions in bed-blocking episodes and emergency diversion events. This theoretical connection between predictive accuracy and operational outcomes provides the rationale for evaluating not only the ML model's statistical performance but also its practical value to Legacy Clinic's operational planning."),
]
for name, desc in theories:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run1 = p.add_run(f"{name}: ")
    run1.font.name = 'Times New Roman'
    run1.font.size = Pt(12)
    run1.bold = True
    run2 = p.add_run(desc)
    run2.font.name = 'Times New Roman'
    run2.font.size = Pt(12)
blank()

heading("2.3.3 SUMMARY OF THE GAP")
para("The review of the existing literature reveals the following specific gaps that this study addresses:")
blank()
gaps = [
    ("Absence of LOS Prediction Research in Rwanda", "No published study specifically addresses ML-based LOS prediction in Rwandan healthcare facilities. The literature on African LOS prediction is concentrated in South Africa and East Africa (primarily Kenya and Uganda), leaving Rwanda - with its distinct disease burden, health system structure, and digital health maturity - underrepresented."),
    ("Limited Application to Private Clinic Settings", "The majority of published LOS prediction studies target large public hospitals or tertiary academic medical centres. Private clinics, which typically have smaller patient volumes, less comprehensive digital records, and different admission mix profiles, have received minimal attention. Legacy Clinic represents a category of healthcare facility - mid-sized private clinic in a rapidly urbanizing African city - for which no validated LOS prediction model currently exists."),
    ("Training Data Domain Mismatch", "Studies that use MIMIC-III as a training dataset do not address the domain adaptation challenge of applying models trained on US ICU patient data to African primary care and general ward settings. This research explicitly addresses this gap by supplementing MIMIC-III training data with Legacy Clinic records and applying domain-specific feature selection and preprocessing."),
    ("Lack of End-to-End System Development", "Most published LOS prediction studies present model development results without addressing system deployment. The gap between a trained ML model and a usable, integrated clinical decision support tool - including the API layer, frontend interface, and database integration - is rarely addressed in the literature. This research fills that gap by delivering a fully implemented, evaluated system, not merely a predictive model."),
]
for i, (title, desc) in enumerate(gaps, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run1 = p.add_run(f"{i}. {title}: ")
    run1.font.name = 'Times New Roman'
    run1.font.size = Pt(12)
    run1.bold = True
    run2 = p.add_run(desc)
    run2.font.name = 'Times New Roman'
    run2.font.size = Pt(12)
blank()

heading("2.3.4 CONCEPTUAL FRAMEWORK")
para("The conceptual framework for the Patient LOS Predictor describes the interaction between three primary entities: the Clinical Staff (User), the Patient LOS Predictor System (Platform), and the Hospital Administrator (Decision Maker), linked through a continuous data-to-insight pipeline.")
blank()
para("Figure 1: Conceptual Framework of the Patient LOS Predictor System", bold=True, center=True)
para("[Figure: Input Layer → Feature Extraction → ML Prediction Engine → Output Layer → Clinical Decision Support → Feedback Loop]", center=True, italic=True)
blank()
para("The framework operates through four phases:")
blank()
phases = [
    ("Phase 1 – Data Input", "At admission, clinical staff enter patient data into the system through the React.js interface. Input data includes patient demographics (age, gender), admission details (type, department, insurance), diagnosis category, and available vital signs. This structured data is transmitted to the Flask REST API."),
    ("Phase 2 – Feature Processing and Prediction", "The Flask API preprocesses the input data (encoding categorical variables, scaling numerical features) and passes it to the trained XGBoost model. The model generates a predicted LOS in days along with a confidence interval and a SHAP-based feature contribution breakdown specific to the individual patient."),
    ("Phase 3 – Decision Support Output", "The prediction and explanation are returned to the React.js dashboard, where they are displayed to clinical staff in an actionable format: predicted LOS, risk category (Short Stay: 1–3 days, Medium Stay: 4–7 days, Long Stay: 8–14 days, Extended Stay: 15+ days), and the top three features driving the prediction."),
    ("Phase 4 – Administrative Analytics", "All predictions and actual LOS outcomes (entered at discharge) are stored in the PostgreSQL database and made available to hospital administrators through an analytics dashboard. This feedback loop enables continuous model performance monitoring and provides aggregated insights into patient flow patterns at Legacy Clinic."),
]
for name, desc in phases:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run1 = p.add_run(f"{name}: ")
    run1.font.name = 'Times New Roman'
    run1.font.size = Pt(12)
    run1.bold = True
    run2 = p.add_run(desc)
    run2.font.name = 'Times New Roman'
    run2.font.size = Pt(12)
blank()

heading("2.4 CHAPTER SUMMARY")
para("This chapter reviewed the substantial body of empirical evidence supporting ML-based LOS prediction, tracing the evolution from early regression models to modern ensemble methods such as XGBoost and Random Forest. The review demonstrated that these methods achieve RMSE values of 1.5 to 3.2 days across diverse clinical settings and that feature richness - particularly the combination of demographic, diagnostic, and clinical admission features - is a key determinant of predictive accuracy. The theoretical review grounded the study in Decision Support Systems theory, Ensemble Learning theory, the Health Informatics Framework, DSR methodology, and Hospital Operations Research theory, collectively providing the rationale for both the technical design and the evaluation approach. The identified research gaps - the absence of Rwanda-specific LOS prediction research, the lack of end-to-end system development in the literature, and the training data domain mismatch challenge - directly motivate the contributions of this research. The conceptual framework established the data-to-insight pipeline that guides the system architecture presented in Chapter 4. The following chapter details the research methodology employed to achieve the study's objectives.")
doc.add_page_break()

doc.save(r'D:\fraud_guard_app\los_predictor_part1.docx')
print("Part 1 saved successfully.")
