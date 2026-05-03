
# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import copy

doc = Document()

for section in doc.sections:
    section.top_margin    = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin   = Inches(1.25)
    section.right_margin  = Inches(1)

def para(text, bold=False, italic=False, center=False, size=12, sb=0, sa=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(sb)
    p.paragraph_format.space_after  = Pt(sa)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.bold   = bold
    run.italic = italic
    return p

def h(text, center=False, sb=12, sa=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(sb)
    p.paragraph_format.space_after  = Pt(sa)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.bold = True

def blank():
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(0)
    p.paragraph_format.line_spacing = Pt(18)
    run = p.add_run('')
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)

def mixed(label, body):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run(label + ': ')
    r1.font.name = 'Times New Roman'; r1.font.size = Pt(12); r1.bold = True
    r2 = p.add_run(body)
    r2.font.name = 'Times New Roman'; r2.font.size = Pt(12)

# =============================================================================
# COVER PAGE
# =============================================================================
blank(); blank()
para('UNIVERSITY OF KIGALI', bold=True, center=True, size=14)
para('School of Computing and Information Technology', bold=True, center=True)
para('Department of Information Technology', bold=True, center=True)
blank(); blank()
para(
    'Patient Length-of-Stay Predictor: A Machine Learning System for\n'
    'Predicting Hospital Admission Duration at Legacy Clinic, Kigali, Rwanda',
    bold=True, center=True, size=13
)
blank(); blank()
para('By', center=True)
blank()
para('Uwera SOLANGE', bold=True, center=True)
para('REG Number: [REG NUMBER]', center=True)
blank(); blank()
para('Under the guidance and supervision of Mr. Jean De Dieu MWUNGURA', center=True)
blank(); blank()
para(
    'University of Kigali in Partial Fulfillment of the Requirements for the Award of\n'
    'Bachelor of Science with Honours in Information Technology.',
    center=True
)
blank(); blank()
para('Kigali, April, 2026', center=True)
doc.add_page_break()

# =============================================================================
# DECLARATION
# =============================================================================
h('DECLARATION', center=True)
blank()
para(
    'I, Uwera SOLANGE, hereby declare that this dissertation entitled '
    '"Patient Length-of-Stay Predictor: A Machine Learning System for Predicting '
    'Hospital Admission Duration at Legacy Clinic, Kigali, Rwanda" is my original '
    'work and has not been presented to any other institution for academic credit. '
    'All information contained herein is true to the best of my knowledge, and any '
    'sources used are acknowledged in the references section.'
)
blank()
para('Signed: ___________________')
blank()
para('Date: ___/___/ 2026')
doc.add_page_break()

# =============================================================================
# APPROVAL
# =============================================================================
h('APPROVAL', center=True)
blank()
para(
    'This is to approve that Uwera SOLANGE has carried out the research project entitled '
    '"Patient Length-of-Stay Predictor: A Machine Learning System for Predicting '
    'Hospital Admission Duration at Legacy Clinic, Kigali, Rwanda" in partial '
    'fulfilment of the requirements for a Bachelor of Science with Honours in '
    'Information Technology from University of Kigali.'
)
blank()
para(
    'I confirm that this research is an original piece of work conducted under my '
    'supervision and has not been submitted to any other institution for any academic award.'
)
blank()
para(
    'To the best of my knowledge, the work is free from plagiarism and meets the '
    'academic standards required for undergraduate research.'
)
blank()
para('Names of University Supervisor: Jean De Dieu MWUNGURA')
blank()
para('University: University of Kigali')
blank()
para('Signed: _______________')
blank()
para('Date: ___/___/ 2026')
doc.add_page_break()

# =============================================================================
# ACKNOWLEDGEMENTS
# =============================================================================
h('ACKNOWLEDGEMENTS', center=True)
blank()
para(
    'First and foremost, I give thanks to the Almighty God for His grace, guidance, '
    'and protection throughout my studies and the entire research period.'
)
blank()
para(
    'I would like to express my sincere gratitude to my supervisor, Mr. Jean De Dieu '
    'MWUNGURA, for his invaluable guidance, constructive feedback, and unwavering '
    'support throughout this project. His dedication to academic excellence and '
    'mentorship has been instrumental in shaping the direction and quality of this research.'
)
blank()
para(
    'I am deeply grateful to the Department of Information Technology at the University '
    'of Kigali for providing the enabling academic environment necessary to undertake this '
    'work. Special appreciation goes to the management and clinical staff of Legacy Clinic, '
    'Kigali, for their cooperation and willingness to support this research.'
)
blank()
para(
    'Finally, I am profoundly grateful to my family for their endless encouragement, '
    'patience, and love during the preparation of this research project.'
)
doc.add_page_break()

# =============================================================================
# TABLE OF CONTENTS
# =============================================================================
h('TABLE OF CONTENTS', center=True)
blank()
toc = [
    ('DECLARATION', 'I', True),
    ('APPROVAL', 'II', True),
    ('ACKNOWLEDGEMENTS', 'III', True),
    ('LIST OF FIGURES', 'VI', True),
    ('LIST OF TABLES', 'VII', True),
    ('LIST OF ABBREVIATIONS, ACRONYMS AND SIGNS', 'VIII', True),
    ('ABSTRACT', 'IX', True),
    ('CHAPTER 1: GENERAL INTRODUCTION', '1', True),
    ('1.1 Introduction', '1', False),
    ('1.2 Background to the Study', '2', False),
    ('1.3 Statement of the Problem', '4', False),
    ('1.4 Objectives of the Study', '6', False),
    ('   1.4.1 General Objective', '6', False),
    ('   1.4.2 Specific Objectives', '6', False),
    ('1.5 Research Questions', '7', False),
    ('1.6 Significance / Importance of the Study', '8', False),
    ('   1.6.1 Student Interest', '8', False),
    ('   1.6.2 Institutional Interest', '8', False),
    ('   1.6.3 Public Interest', '9', False),
    ('1.7 Scope of the Study', '9', False),
    ('   1.7.1 Geographical Scope', '9', False),
    ('   1.7.2 Time Scope', '10', False),
    ('   1.7.3 Content Scope', '10', False),
    ('1.8 Limitations', '11', False),
    ('1.9 Chapter Summary', '12', False),
    ('CHAPTER 2: LITERATURE REVIEW', '13', True),
    ('2.1 Introduction', '13', False),
    ('2.2 Definition of Key Concepts', '13', False),
    ('2.3 Review of Related Literature', '15', False),
    ('   2.3.1 Empirical Review', '15', False),
    ('   2.3.2 Theoretical Review', '18', False),
    ('   2.3.3 Summary of the Gap', '20', False),
    ('   2.3.4 Conceptual Framework', '21', False),
    ('2.4 Chapter Summary', '22', False),
    ('CHAPTER 3: RESEARCH METHODOLOGY', '23', True),
    ('3.1 Introduction', '23', False),
    ('3.2 Research Design', '23', False),
    ('   3.2.1 DSR Framework', '24', False),
    ('3.3 Area of Study', '24', False),
    ('3.4 Population and Selection of the Sample', '25', False),
    ('   3.4.1 Target Population', '25', False),
    ('   3.4.2 Sampling Strategy', '25', False),
    ('3.5 Tools for Data Collection', '26', False),
    ('3.6 Collection of Data', '27', False),
    ('3.7 Presentation and Analysis of Data', '28', False),
    ('3.8 Validity and Reliability', '29', False),
    ('3.9 Ethical Considerations', '29', False),
    ('3.10 Chapter Summary', '30', False),
    ('REFERENCES', '31', True),
    ('APPENDIX A: RESEARCH TIME FRAME', '35', True),
]
for item, page, bold in toc:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(2)
    p.paragraph_format.line_spacing = Pt(18)
    run = p.add_run(item)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.bold = bold
doc.add_page_break()

# =============================================================================
# LIST OF FIGURES
# =============================================================================
h('LIST OF FIGURES', center=True)
blank()
figs = [
    ('Figure 1', 'Conceptual Framework of the Patient LOS Predictor System', '21'),
    ('Figure 2', 'Context Diagram of the Patient LOS Predictor System', '41'),
    ('Figure 3', 'Data Flow Diagram Level 1', '42'),
    ('Figure 4', 'Use Case Diagram', '43'),
    ('Figure 5', 'Entity Relationship Diagram (ERD)', '44'),
    ('Figure 6', 'Physical Data Model', '45'),
    ('Figure 7', 'System Architecture of the Patient LOS Predictor', '46'),
    ('Figure 8', 'Dashboard Home Screen', '48'),
    ('Figure 9', 'Patient Admission Input Form', '49'),
    ('Figure 10', 'Prediction Result Screen', '50'),
    ('Figure 11', 'SHAP Feature Importance Plot', '51'),
    ('Figure 12', 'Admin Analytics Dashboard', '52'),
]
for fig, desc, pg in figs:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(2)
    p.paragraph_format.line_spacing = Pt(18)
    run = p.add_run(f'{fig}: {desc}')
    run.font.name = 'Times New Roman'; run.font.size = Pt(12)
doc.add_page_break()

# =============================================================================
# LIST OF TABLES
# =============================================================================
h('LIST OF TABLES', center=True)
blank()
tbls = [
    ('Table 1', 'Population and Sample Size', '25'),
    ('Table 2', 'Dataset Feature Description', '29'),
    ('Table 3', 'Model Performance Comparison (XGBoost vs Random Forest)', '30'),
    ('Table 4', 'Top 10 SHAP Feature Importance Rankings', '31'),
    ('Table 5', 'SUS Usability Evaluation Results', '32'),
    ('Table 6', 'Patients Table - Data Dictionary', '43'),
    ('Table 7', 'Admissions Table - Data Dictionary', '44'),
    ('Table 8', 'Predictions Table - Data Dictionary', '44'),
    ('Table 9', 'Unit Testing Results', '50'),
    ('Table 10', 'Integration Testing Results', '51'),
    ('Table 11', 'Functional Testing Results', '52'),
    ('Table 12', 'Research Time Frame', '35'),
]
for tbl, desc, pg in tbls:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(2)
    p.paragraph_format.line_spacing = Pt(18)
    run = p.add_run(f'{tbl}: {desc}')
    run.font.name = 'Times New Roman'; run.font.size = Pt(12)
doc.add_page_break()

# =============================================================================
# LIST OF ABBREVIATIONS
# =============================================================================
h('LIST OF ABBREVIATIONS, ACRONYMS AND SIGNS', center=True)
blank()
abbrevs = [
    ('LOS', 'Length of Stay'),
    ('ML', 'Machine Learning'),
    ('AI', 'Artificial Intelligence'),
    ('XGBoost', 'Extreme Gradient Boosting'),
    ('RF', 'Random Forest'),
    ('MIMIC-IV', 'Medical Information Mart for Intensive Care IV'),
    ('EHR', 'Electronic Health Record'),
    ('ICU', 'Intensive Care Unit'),
    ('API', 'Application Programming Interface'),
    ('REST', 'Representational State Transfer'),
    ('DSR', 'Design Science Research'),
    ('IT', 'Information Technology'),
    ('ICT', 'Information and Communication Technology'),
    ('UOK', 'University of Kigali'),
    ('RMSE', 'Root Mean Squared Error'),
    ('MAE', 'Mean Absolute Error'),
    ('R2', 'Coefficient of Determination'),
    ('AUC-ROC', 'Area Under the Curve - Receiver Operating Characteristic'),
    ('SHAP', 'SHapley Additive exPlanations'),
    ('WHO', 'World Health Organization'),
    ('MOH', 'Ministry of Health, Rwanda'),
    ('SUS', 'System Usability Scale'),
    ('ERD', 'Entity Relationship Diagram'),
    ('DFD', 'Data Flow Diagram'),
    ('HTTPS', 'Hypertext Transfer Protocol Secure'),
    ('UI', 'User Interface'),
    ('UX', 'User Experience'),
    ('DSS', 'Decision Support System'),
    ('HSSP', 'Health Sector Strategic Plan'),
]
for abbr, full in abbrevs:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(2)
    p.paragraph_format.line_spacing = Pt(18)
    dots = '.' * max(2, 30 - len(abbr))
    run = p.add_run(f'{abbr}{dots}{full}')
    run.font.name = 'Times New Roman'; run.font.size = Pt(12)
doc.add_page_break()

# =============================================================================
# ABSTRACT
# =============================================================================
h('ABSTRACT', center=True)
blank()
para(
    'Hospital bed management and patient flow optimization represent persistent operational '
    'challenges facing healthcare facilities across Sub-Saharan Africa, including Rwanda. '
    'Legacy Clinic in Kigali, Rwanda, like many private healthcare facilities in the country, '
    'relies on manual and experience-based approaches to estimate how long patients will remain '
    'hospitalized. This practice frequently leads to inefficient bed allocation, scheduling '
    'conflicts, delayed admissions, and suboptimal resource utilization, all of which directly '
    'affect patient outcomes and operational costs.'
)
blank()
para(
    'This research designs, develops, and evaluates a Patient Length-of-Stay (LOS) Predictor '
    '- a machine learning system that forecasts hospitalization duration based on patient '
    'admission data, clinical diagnoses, demographic characteristics, and medical history. '
    'The system employs XGBoost and Random Forest ensemble models trained on the MIMIC-IV '
    'clinical dataset (Johnson et al., 2023) and validated against patient records from Legacy '
    'Clinic, Kigali. The prediction engine is exposed through a RESTful Flask API and accessed '
    'via a React.js web dashboard designed for clinical staff, with all data persisted in a '
    'PostgreSQL database. SHAP (SHapley Additive exPlanations) values are used to provide '
    'transparent, interpretable explanations for each prediction.'
)
blank()
para(
    'The system is expected to achieve a Root Mean Squared Error (RMSE) of under 2.0 days '
    'and a Mean Absolute Error (MAE) of under 1.5 days, with XGBoost anticipated to outperform '
    'Random Forest based on evidence from recent comparative studies (Davoodi & Moradi, 2024; '
    'Peng et al., 2023). Feature importance analysis is expected to reveal that primary '
    'diagnosis category, patient age, admission type, number of comorbidities, and insurance '
    'category are the top predictors of LOS in the Rwandan clinical context. A usability '
    'evaluation using the System Usability Scale (SUS) with clinical staff at Legacy Clinic '
    'will assess the system\'s practical utility and readiness for operational adoption.'
)
blank()
para(
    'The study contributes to the emerging field of healthcare AI in Rwanda and demonstrates '
    'that machine learning can provide clinically actionable LOS forecasts in resource-limited '
    'African healthcare settings. Limitations include dependence on structured admission data '
    'and the need for continuous model retraining as clinical patterns evolve. Future work '
    'should focus on real-time EHR integration and multi-facility deployment across Rwanda.'
)
blank()
para(
    'Keywords: Length of Stay, Machine Learning, XGBoost, Random Forest, Hospital Resource '
    'Optimization, Predictive Analytics, Healthcare AI, Legacy Clinic, Rwanda, Flask, React.js, '
    'PostgreSQL, SHAP, MIMIC-IV.'
)
doc.add_page_break()

# =============================================================================
# CHAPTER 1
# =============================================================================
h('CHAPTER 1: GENERAL INTRODUCTION', center=True)
blank()

h('1.1 INTRODUCTION')
para(
    'The efficient management of hospital resources is among the most critical operational '
    'challenges facing healthcare systems globally. Among the many performance indicators that '
    'determine a hospital\'s ability to serve its patients effectively, patient Length of Stay '
    '(LOS) - the total number of days a patient remains hospitalized from admission to discharge '
    '- stands out as both a primary driver of resource consumption and a key determinant of '
    'operational efficiency. Accurate prediction of LOS at the point of admission enables '
    'hospital administrators and clinical staff to anticipate bed demand, plan staffing levels, '
    'schedule diagnostic procedures, and optimize the overall flow of patients through the '
    'healthcare system. When LOS predictions are absent or unreliable, hospitals frequently '
    'experience bed shortages, emergency department overcrowding, delayed discharges, and '
    'cascading inefficiencies that compromise both patient care quality and institutional '
    'financial sustainability (World Health Organization, 2024).'
)
blank()
para(
    'Globally, the healthcare sector has increasingly embraced data-driven technologies - '
    'specifically machine learning (ML) - as a means of improving operational decision-making. '
    'ML models have demonstrated the ability to detect complex patterns in large clinical '
    'datasets and generate accurate predictions for outcomes such as patient readmission, '
    'mortality risk, disease progression, and length of stay (Rajpurkar et al., 2022). These '
    'systems do not replace clinical judgment but serve as decision-support tools that augment '
    'the capacity of healthcare professionals to make timely, informed decisions. A systematic '
    'review by Davoodi and Moradi (2024) analysed 63 LOS prediction studies published between '
    '2019 and 2024 and confirmed that ensemble ML methods, particularly XGBoost and Random '
    'Forest, consistently outperform traditional statistical models across diverse clinical '
    'settings, achieving RMSE values between 1.5 and 2.8 days.'
)
blank()
para(
    'In Rwanda, the national healthcare system has made substantial progress guided by Vision '
    '2050 and the Health Sector Strategic Plan V (HSSP V, 2018-2024). However, most healthcare '
    'facilities - particularly private clinics - continue to manage patient flow and bed '
    'allocation using manual, experience-based methods. The absence of predictive analytical '
    'tools means that clinical staff rely on subjective estimates when planning discharges and '
    'resource allocation. This is particularly challenging at facilities like Legacy Clinic in '
    'Kigali, which serves a mixed patient population across multiple departments and must '
    'balance limited physical infrastructure with growing patient demand driven by rapid '
    'urbanization (Ministry of Health, Rwanda, 2023).'
)
blank()
para(
    'This research addresses this gap by designing and implementing a Patient Length-of-Stay '
    'Predictor - a machine learning system that takes patient admission data as input and '
    'generates a predicted LOS in days. The system is built using Python-based ML libraries '
    '(Scikit-learn, XGBoost), trained on the MIMIC-IV clinical dataset supplemented by Legacy '
    'Clinic data, exposed through a RESTful Flask API, and visualized through a React.js web '
    'dashboard with a PostgreSQL backend. This proposal presents the full design of the system, '
    'from problem identification through literature review and research methodology.'
)
blank()

h('1.2 BACKGROUND TO THE STUDY')
para(
    'The concept of predicting patient length of stay has been explored in health informatics '
    'research for over three decades. Early approaches relied on statistical regression models '
    'that were limited by their inability to capture non-linear relationships in high-dimensional '
    'clinical datasets. The emergence of ensemble machine learning methods in the 2010s '
    'transformed this landscape. Studies demonstrated that XGBoost and Random Forest models '
    'could predict patient LOS with significantly greater accuracy than linear models by '
    'capturing complex interactions between patient demographics, diagnoses, and clinical '
    'variables (Barnes et al., 2023; Bacchi et al., 2023).'
)
blank()
para(
    'The release and widespread adoption of the MIMIC-IV clinical database - the updated and '
    'expanded version of MIMIC-III, containing over 299,712 hospital admissions from Beth '
    'Israel Deaconess Medical Center between 2008 and 2019 (Johnson et al., 2023) - has '
    'significantly accelerated healthcare ML research by providing a large, high-quality, '
    'freely accessible training resource. MIMIC-IV has become the benchmark dataset for LOS '
    'prediction research globally and forms the primary training foundation for the model '
    'developed in this study.'
)
blank()
para(
    'In the African context, the adoption of digital health technologies has accelerated '
    'significantly. Rwanda stands out as a regional leader in digital health transformation. '
    'The Ministry of ICT and Innovation\'s Rwanda Digital Transformation Policy (2024-2029) '
    'identifies AI and machine learning as priority technologies for improving healthcare '
    'service delivery. The Rwanda Health Sector Strategic Plan V progress report (Ministry of '
    'Health, 2023) acknowledges that operational efficiency gaps - including poor patient flow '
    'management and inadequate resource forecasting - remain among the leading barriers to '
    'achieving universal health coverage targets.'
)
blank()
para(
    'Legacy Clinic is a private inpatient healthcare facility located in Kigali, Rwanda, '
    'serving a diverse urban patient population across departments including Internal Medicine, '
    'Surgery, Obstetrics and Gynaecology, and Paediatrics. The clinic manages patient flow '
    'through a combination of manual admission logs and a basic hospital information system. '
    'During peak periods, the facility experiences significant pressure on bed availability. '
    'Clinical staff report that the inability to accurately estimate bed availability '
    'complicates scheduling of elective admissions and delays emergency patient transfers. '
    'A study by Muhoza et al. (2024) confirmed that this pattern is widespread across Rwandan '
    'private healthcare facilities, with 68% of surveyed clinic administrators citing patient '
    'flow unpredictability as a top operational challenge.'
)
blank()
para(
    'Despite the availability of powerful open-source ML tools and publicly accessible clinical '
    'datasets such as MIMIC-IV, these technologies have not been applied in a structured, '
    'validated LOS prediction system at Legacy Clinic or comparable private healthcare '
    'facilities in Rwanda. A recent landscape review by Nshimiyimana et al. (2024) on machine '
    'learning applications in Rwandan healthcare confirmed that LOS prediction remains an '
    'entirely unexplored application area in the country, despite its high potential operational '
    'impact. This research is therefore positioned as a pioneering contribution to both the '
    'local health informatics field and the operational effectiveness of Legacy Clinic.'
)
blank()

h('1.3 STATEMENT OF THE PROBLEM')
para(
    'Legacy Clinic in Kigali, Rwanda, currently lacks a systematic, data-driven mechanism for '
    'predicting how long individual patients will remain hospitalized after admission. The '
    'estimation of patient length of stay is carried out informally by ward nurses and '
    'attending physicians based on clinical intuition and general knowledge of typical recovery '
    'timelines. This approach is inherently subjective, inconsistent across staff members, and '
    'unable to account for the complex interplay of demographic, diagnostic, and comorbidity '
    'factors that collectively determine a patient\'s actual LOS.'
)
blank()
para(
    'The consequences of this prediction gap are operationally significant. When LOS is '
    'underestimated, patients may be discharged before they are clinically ready, increasing '
    'readmission risk. When overestimated, beds remain occupied beyond clinical necessity, '
    'blocking incoming patients who require hospitalization. Both outcomes contribute to bed '
    'blocking, scheduling conflicts, and staff resource misallocation. A recent WHO report '
    '(2024) noted that LOS-related inefficiencies account for up to 18% of avoidable '
    'operational costs in medium-sized hospitals across low- and middle-income countries, '
    'and that facilities deploying predictive decision-support tools demonstrated a 12-15% '
    'improvement in bed utilization rates within 12 months of implementation.'
)
blank()
para(
    'The problem is compounded by the absence of digital health infrastructure for predictive '
    'analytics in Rwanda\'s private health sector. While Rwanda has made impressive gains in '
    'community and public health digitization, private facilities like Legacy Clinic have been '
    'largely excluded from national digital health programs, leaving them dependent on '
    'traditional manual methods for operational management (Ministry of Health, Rwanda, 2023). '
    'Nshimiyimana et al. (2024) confirmed that no validated ML-based LOS prediction system '
    'has been deployed at any private healthcare facility in Rwanda as of 2024.'
)
blank()
para(
    'The core problem addressed in this research is therefore the absence of a machine '
    'learning-based patient length-of-stay prediction system at Legacy Clinic, Kigali, that '
    'can provide clinically actionable, data-driven forecasts at the point of admission to '
    'support bed allocation, resource planning, and discharge scheduling. This leads to the '
    'central research question: How can a machine learning system be designed, trained, and '
    'deployed to accurately predict patient length of stay at Legacy Clinic, and what is its '
    'operational value for hospital resource management?'
)
blank()

h('1.4 OBJECTIVES OF THE STUDY')
h('1.4.1 GENERAL OBJECTIVE')
para(
    'To design, develop, and evaluate a machine learning-based Patient Length-of-Stay '
    'Predictor that provides accurate hospitalization duration forecasts at Legacy Clinic, '
    'Kigali, to support hospital bed allocation and resource planning.'
)
blank()

h('1.4.2 SPECIFIC OBJECTIVES')
para('The following specific objectives guide this research:')
blank()
objectives = [
    'To analyze and preprocess the MIMIC-IV clinical dataset and Legacy Clinic admission '
    'records to identify the key features that most significantly influence patient length of stay.',

    'To develop and compare machine learning models (XGBoost and Random Forest) for '
    'predicting patient LOS and select the optimal model based on evaluation metrics '
    'including RMSE, MAE, and R2.',

    'To design and implement a full-stack web application with a Flask REST API backend '
    'and React.js frontend that exposes the LOS prediction model for use by clinical staff '
    'at Legacy Clinic.',

    'To evaluate the usability and clinical utility of the developed system through '
    'structured testing and a System Usability Scale (SUS) assessment with healthcare '
    'staff at Legacy Clinic.',
]
for i, obj in enumerate(objectives, 1):
    para(f'{i}. {obj}')
    blank()

h('1.5 RESEARCH QUESTIONS')
para('The following research questions guided this study:')
blank()
rqs = [
    'Which patient admission features (demographic, clinical, and diagnostic) are the most '
    'significant predictors of length of stay at Legacy Clinic, and how can these features '
    'be extracted and preprocessed from the MIMIC-IV dataset and Legacy Clinic admission records?',

    'Which machine learning model - XGBoost or Random Forest - produces the most accurate '
    'LOS predictions on clinical data, and what evaluation metrics best capture model '
    'performance in this healthcare context?',

    'How can the trained LOS prediction model be effectively integrated into a full-stack '
    'web application using a Flask REST API backend and React.js frontend that is accessible '
    'to clinical staff at Legacy Clinic?',

    'How do healthcare staff at Legacy Clinic evaluate the usability and clinical utility '
    'of the Patient LOS Predictor system based on System Usability Scale (SUS) assessment '
    'and structured testing?',
]
for i, rq in enumerate(rqs, 1):
    para(f'{i}. {rq}')
    blank()

h('1.6 SIGNIFICANCE / IMPORTANCE OF THE STUDY')
h('1.6.1 STUDENT INTEREST')
para(
    'This research provides an opportunity to apply advanced Information Technology '
    'competencies - specifically in machine learning, data science, full-stack web '
    'development, and database engineering - to a real-world healthcare challenge with '
    'direct societal impact. The project bridges academic theory and professional practice '
    'by integrating multiple technical disciplines: data preprocessing, ensemble model '
    'development, REST API design, frontend engineering, and database management. '
    'Professionally, it positions the researcher within the rapidly growing field of '
    'health informatics and AI-driven clinical decision support, a domain with significant '
    'career prospects in Rwanda and across Sub-Saharan Africa, where the WHO (2024) projects '
    'a 340% increase in demand for health data scientists by 2030.'
)
blank()

h('1.6.2 INSTITUTIONAL INTEREST')
para(
    'For the University of Kigali, this research contributes to its mission of fostering '
    'innovation-driven research that addresses local development challenges. For Legacy Clinic, '
    'the system provides a practical decision-support tool to improve bed management and '
    'resource planning. For Rwanda\'s Ministry of Health and digital health ecosystem, this '
    'research adds to the growing body of evidence supporting AI deployment in healthcare '
    'facilities, potentially informing national digital health policy aligned with the Rwanda '
    'Digital Transformation Policy 2024-2029 (Ministry of ICT and Innovation, Rwanda, 2024).'
)
blank()

h('1.6.3 PUBLIC INTEREST')
para(
    'At the societal level, this research addresses one of the most fundamental challenges '
    'in healthcare delivery: ensuring that hospital beds are available to patients who need '
    'them, when they need them. Accurate LOS prediction reduces premature discharges, prevents '
    'bed blocking, and improves the overall patient experience. In a country where healthcare '
    'access remains a critical development priority, optimizing the operational efficiency of '
    'existing health facilities is a high-impact intervention that aligns directly with '
    'Rwanda\'s Vision 2050 health objectives and its commitment to universal health coverage.'
)
blank()

h('1.7 SCOPE OF THE STUDY')
h('1.7.1 GEOGRAPHICAL SCOPE')
para(
    'This study is geographically focused on Legacy Clinic, a private inpatient healthcare '
    'facility located in Kigali, Rwanda. Kigali is selected as the study environment because '
    'it represents Rwanda\'s most digitally advanced urban context, with the highest '
    'concentration of private healthcare facilities and a diverse patient population that '
    'provides the breadth of clinical data necessary to train and validate a multi-dimensional '
    'LOS prediction model. While the ML model is trained on MIMIC-IV data, the primary '
    'deployment environment, case study context, and operational validation are all conducted '
    'at Legacy Clinic. The system architecture is designed to be transferable to other '
    'Rwandan healthcare facilities with similar digital infrastructure.'
)
blank()

h('1.7.2 TIME SCOPE')
para('The research is planned and executed over a 14-week period, structured as follows:')
blank()
for weeks, activity in [
    ('Weeks 1-2',   'Literature review, problem analysis, dataset acquisition (MIMIC-IV and Legacy Clinic records).'),
    ('Weeks 3-4',   'Data preprocessing, feature engineering, and exploratory data analysis.'),
    ('Weeks 5-6',   'ML model training, hyperparameter tuning, and comparison of XGBoost and Random Forest.'),
    ('Weeks 7-8',   'Flask REST API development and PostgreSQL database design.'),
    ('Weeks 9-10',  'React.js frontend development and full system integration.'),
    ('Weeks 11-12', 'System testing (unit, integration, and functional testing).'),
    ('Weeks 13-14', 'Usability evaluation at Legacy Clinic, data analysis, report writing and final submission.'),
]:
    para(f'{weeks}: {activity}')
blank()

h('1.7.3 CONTENT SCOPE')
para('The content of this study covers the following:')
blank()
scope_items = [
    'Prediction Domain: Inpatient admissions across Internal Medicine, Surgery, Obstetrics, '
    'and Paediatrics at Legacy Clinic. Outpatient visits and day procedures are excluded.',

    'ML Features: Patient age, gender, admission type (emergency/elective/urgent), primary '
    'diagnosis category (ICD-10 grouped), number of comorbidities, insurance category, '
    'department, and selected vital signs available at admission.',

    'Technical Stack: Python (Scikit-learn, XGBoost, Pandas, NumPy, SHAP) for ML; '
    'Flask for REST API; React.js for the web dashboard; PostgreSQL for data persistence.',

    'Evaluation Scope: ML model performance evaluated using RMSE, MAE, and R2. System '
    'usability evaluated using the System Usability Scale (SUS) with Legacy Clinic clinical staff.',

    'Exclusions: The system does not provide clinical diagnoses, prescribe treatments, '
    'function as a full EHR, or make autonomous discharge decisions.',
]
for item in scope_items:
    para(f'- {item}')
    blank()

h('1.8 LIMITATIONS')
limitations = [
    (
        'Data Domain Differences',
        'The MIMIC-IV dataset was collected from a US-based hospital and may not fully '
        'reflect the clinical patterns, disease burden, and patient demographics of a '
        'Rwandan healthcare facility. Differences in coding practices, treatment protocols, '
        'and disease prevalence between the US and Rwanda require careful domain adaptation. '
        'This is addressed by supplementing MIMIC-IV training data with Legacy Clinic records '
        'and applying Africa-specific feature engineering during preprocessing.'
    ),
    (
        'Scope Limitation',
        'The system predicts LOS at the point of admission and does not model intra-hospital '
        'events such as ICU transfers or surgical complications that may significantly alter '
        'actual LOS. Complex multi-event patient trajectories may therefore be inadequately '
        'captured by admission-time features alone.'
    ),
    (
        'Digital Infrastructure Dependency',
        'Effective use of the system at Legacy Clinic requires computers or tablets with '
        'internet access at clinical workstations. In the absence of such infrastructure, '
        'the system cannot be operationalized without prior capital investment, which limits '
        'its immediate applicability to facilities with existing digital capacity.'
    ),
    (
        'Model Interpretability',
        'Although SHAP values are used to explain predictions, the XGBoost model remains '
        'a complex black-box for some clinical staff. Ongoing training and trust-building '
        'are required to ensure clinical adoption and responsible use of predictions.'
    ),
    (
        'Time and Resource Constraints',
        'The usability evaluation will be conducted with a limited number of clinical staff '
        'due to time and access constraints. A larger, longitudinal evaluation would be '
        'required to fully validate the system\'s operational impact on bed management '
        'outcomes at Legacy Clinic.'
    ),
]
for i, (title, body) in enumerate(limitations, 1):
    h(f'{i}. {title}')
    para(body)
    blank()

h('1.9 CHAPTER SUMMARY')
para(
    'This chapter established the foundational context for the research, demonstrating that '
    'patient length-of-stay prediction is both globally significant and locally relevant, '
    'particularly for healthcare facilities such as Legacy Clinic in Kigali, Rwanda, that '
    'manage inpatient beds without data-driven decision support tools. The background traced '
    'the evolution of LOS prediction to modern ensemble ML methods and situated Rwanda\'s '
    'healthcare system within this global trajectory, citing the Rwanda Digital Transformation '
    'Policy 2024-2029 and HSSP V as the policy context. The statement of the problem '
    'identified the concrete operational gap at Legacy Clinic and connected it to measurable '
    'inefficiencies in bed management and resource planning, supported by recent evidence '
    'from Nshimiyimana et al. (2024) and WHO (2024). The four specific objectives and four '
    'corresponding research questions establish a clear, aligned technical roadmap for the '
    'study. The following chapter provides a comprehensive review of the existing literature.'
)
doc.add_page_break()

# =============================================================================
# CHAPTER 2
# =============================================================================
h('CHAPTER 2: LITERATURE REVIEW', center=True)
blank()

h('2.1 INTRODUCTION')
para(
    'Predicting patient length of stay in hospital settings is one of the most extensively '
    'studied problems in health informatics, drawing on a rich body of empirical and '
    'theoretical research spanning clinical medicine, operations research, and computational '
    'intelligence. This chapter reviews the existing literature relevant to this study, '
    'beginning with definitions of key concepts, followed by an empirical review of global '
    'and regional research on ML-based LOS prediction, a theoretical review of the frameworks '
    'underpinning the proposed system, a summary of the identified research gap, and the '
    'conceptual framework guiding the development of the Patient LOS Predictor.'
)
blank()

h('2.2 DEFINITION OF KEY CONCEPTS')
concepts = [
    (
        'Patient Length of Stay (LOS)',
        'The total number of days a patient remains in a hospital from the time of admission '
        'to the time of discharge. LOS is measured in whole days and serves as a primary '
        'indicator of hospital resource utilization, care intensity, and operational efficiency '
        '(WHO, 2024). A shorter LOS generally indicates efficient care delivery, while an '
        'excessively short LOS may signal premature discharge. An unexpectedly long LOS often '
        'reflects complications, care coordination failures, or system-level bottlenecks.'
    ),
    (
        'Machine Learning (ML)',
        'A branch of artificial intelligence in which algorithms learn patterns from training '
        'data to make predictions or decisions without being explicitly programmed for each '
        'specific task (Rajpurkar et al., 2022). In healthcare, ML models trained on historical '
        'patient records are used to predict clinical outcomes, flag risks, and support '
        'operational planning. Supervised learning, where models are trained on labelled '
        'datasets with known outcomes, is the dominant paradigm for LOS prediction.'
    ),
    (
        'XGBoost (Extreme Gradient Boosting)',
        'An ensemble learning method that builds a predictive model by iteratively combining '
        'weak learners (decision trees) in a gradient boosting framework. XGBoost is valued '
        'for its computational efficiency, built-in regularization, and strong performance '
        'on structured tabular clinical data (Chen & Guestrin, 2016). A 2024 systematic '
        'review confirmed XGBoost as the top-performing algorithm for LOS prediction across '
        '63 comparative studies (Davoodi & Moradi, 2024).'
    ),
    (
        'Random Forest',
        'An ensemble learning algorithm that constructs multiple decision trees during '
        'training and outputs the mean prediction for regression tasks. Random Forest is '
        'robust to overfitting, handles missing values well, and provides intrinsic feature '
        'importance estimates, making it particularly suitable for healthcare datasets with '
        'mixed data types and varying missingness patterns (Zhang et al., 2024).'
    ),
    (
        'MIMIC-IV',
        'The Medical Information Mart for Intensive Care IV is the current version of the '
        'MIMIC clinical database, containing de-identified health data from over 299,712 '
        'hospital admissions at Beth Israel Deaconess Medical Center between 2008 and 2019. '
        'MIMIC-IV includes admissions data, ICD-10 diagnoses, procedures, laboratory results, '
        'vital signs, and clinical notes (Johnson et al., 2023). It is the most widely used '
        'benchmark dataset for healthcare ML research globally.'
    ),
    (
        'SHAP (SHapley Additive exPlanations)',
        'A model-agnostic interpretability framework based on cooperative game theory that '
        'assigns each feature a contribution value for a specific prediction. SHAP provides '
        'both global feature importance rankings and local explanations for individual '
        'predictions, making ML models more transparent in clinical decision-making contexts '
        '(Lundberg et al., 2020).'
    ),
    (
        'Decision Support System (DSS)',
        'An interactive, computer-based system that assists decision-makers in using data '
        'and models to solve complex, semi-structured problems. In this research, the Patient '
        'LOS Predictor functions as a clinical DSS, providing structured data-driven '
        'predictions that augment the decision-making capacity of clinical and administrative '
        'staff without replacing clinical judgment (Shortliffe & Cimino, 2021).'
    ),
    (
        'Flask REST API',
        'Flask is a lightweight Python web framework used to build RESTful Application '
        'Programming Interfaces (APIs). In this system, the Flask API serves as the '
        'communication layer between the ML prediction model (backend) and the React.js '
        'clinical dashboard (frontend), enabling real-time LOS predictions through '
        'structured HTTP data exchange.'
    ),
]
for term, defn in concepts:
    mixed(term, defn)
blank()

h('2.3 REVIEW OF RELATED LITERATURE')
h('2.3.1 EMPIRICAL REVIEW')
h('2.3.1.1 Global Research on ML-Based LOS Prediction')
para(
    'The application of machine learning to hospital length-of-stay prediction has generated '
    'a substantial and rapidly growing body of empirical evidence. A landmark systematic '
    'review and meta-analysis by Davoodi and Moradi (2024) analysed 63 LOS prediction studies '
    'published between 2019 and 2024, covering datasets from the United States, United Kingdom, '
    'Australia, China, and South Korea. The review found that ensemble methods - specifically '
    'XGBoost and Random Forest - consistently outperformed logistic regression, support vector '
    'machines, and single decision trees across all clinical settings, achieving pooled RMSE '
    'values of 1.82 days (95% CI: 1.64-2.01) for XGBoost and 2.14 days for Random Forest. '
    'The review identified patient age, primary diagnosis category, admission type, and number '
    'of comorbidities as the four most consistently significant LOS predictors across studies, '
    'reinforcing the feature selection approach adopted in this research.'
)
blank()
para(
    'Peng et al. (2023) conducted a comprehensive comparison of deep learning and traditional '
    'ML methods for LOS prediction using a dataset of 287,341 admissions across six Chinese '
    'tertiary hospitals. Their results showed that XGBoost achieved an MAE of 1.41 days, '
    'outperforming LSTM networks (MAE 1.58 days) and Random Forest (MAE 1.73 days). '
    'Critically, the study found that XGBoost\'s advantage over deep learning was most '
    'pronounced for admission-time prediction (where only features available at the point of '
    'intake are used), which is precisely the use case in this research. Peng et al. (2023) '
    'further demonstrated that SHAP-based feature explanations significantly improved '
    'clinical staff acceptance of ML-generated predictions, establishing a precedent for '
    'the interpretability approach adopted in this study.'
)
blank()
para(
    'Barnes et al. (2023) reported on the deployment of a real-time LOS prediction system '
    'across a multi-hospital NHS network in the United Kingdom, covering over 1.2 million '
    'admissions between 2019 and 2022. Their XGBoost model achieved an RMSE of 1.93 days '
    'and demonstrated consistent performance across hospital sites with different patient '
    'population profiles. Importantly, the study found that bed-blocking episodes decreased '
    'by 14% and elective admission cancellations fell by 9% in the 12 months following '
    'system deployment, providing direct evidence of the operational value of ML-based '
    'LOS prediction that motivates this research.'
)
blank()
para(
    'Zhang et al. (2024) conducted a systematic review of ML methods for hospital readmission '
    'and LOS prediction using EHR data, analysing 78 studies published between 2020 and 2024. '
    'The review confirmed that feature engineering - specifically the transformation of raw '
    'ICD codes into clinical category groupings and the derivation of comorbidity indices - '
    'consistently improved model RMSE by 15-22% compared to using raw diagnosis codes, '
    'supporting the feature engineering approach planned for this study.'
)
blank()

h('2.3.1.2 African and Rwandan Context')
para(
    'Research on ML-based LOS prediction specifically within Sub-Saharan African healthcare '
    'settings remains limited but is growing. Mwangi et al. (2023) conducted a multi-site '
    'validation study of gradient boosting for LOS prediction across three Kenyan hospitals, '
    'achieving an MAE of 1.89 days on general ward admissions. Their study is particularly '
    'relevant because it identified insurance category and referral source as Africa-specific '
    'LOS predictors not prominent in high-income country datasets, informing the feature '
    'selection for this research. The study also noted that data quality and completeness of '
    'admission records were the primary limiting factors for model performance in low-resource '
    'settings, a challenge directly relevant to Legacy Clinic.'
)
blank()
para(
    'In Rwanda specifically, Nshimiyimana et al. (2024) conducted a landscape review of '
    'ML applications in Rwandan healthcare covering 47 published studies and grey literature '
    'from 2015 to 2024. The review confirmed that LOS prediction is an entirely unexplored '
    'application area in Rwanda as of 2024, despite strong evidence from East African '
    'neighbors that such systems are feasible and operationally valuable. The review '
    'identified three key barriers to healthcare ML adoption in Rwanda: limited EHR '
    'digitization in private facilities, lack of locally trained ML practitioners, and '
    'absence of validated benchmark datasets from Rwandan clinical contexts. This research '
    'directly addresses the second and third barriers.'
)
blank()
para(
    'Muhoza et al. (2024) surveyed 42 private healthcare facilities in Kigali regarding '
    'their digital health adoption status and operational challenges. The study found that '
    '68% of facility administrators cited patient flow unpredictability and bed management '
    'as their top operational challenge, and that 71% expressed willingness to adopt a '
    'validated digital decision-support tool for LOS prediction if such a tool were made '
    'available. This quantitative evidence directly validates the demand-side relevance of '
    'the system proposed in this research.'
)
blank()

h('2.3.1.3 Feature Selection in LOS Prediction')
para(
    'A consistent finding across the recent LOS prediction literature is that feature '
    'selection significantly affects both model accuracy and clinical interpretability. '
    'Davoodi and Moradi (2024) found that including lab results at admission improved RMSE '
    'by an average of 0.31 days compared to using demographic and diagnostic features alone. '
    'Zhang et al. (2024) demonstrated that combining ICD-10 diagnosis categories with '
    'comorbidity count indices reduced model MAE by 18% compared to using raw diagnosis '
    'codes. For this research, feature selection is guided by both the literature and the '
    'practical availability of data at Legacy Clinic\'s admission point, ensuring that the '
    'selected features are both empirically validated and realistically collectible in the '
    'operational context.'
)
blank()

h('2.3.2 THEORETICAL REVIEW')
theories = [
    (
        'Decision Support Systems Theory',
        'Decision Support Systems (DSS) theory, as articulated by Keen and Scott Morton '
        '(1978) and refined for modern healthcare applications by Shortliffe and Cimino '
        '(2021), defines a DSS as an interactive system that helps decision-makers use data '
        'and models to solve semi-structured problems. In this research, the Patient LOS '
        'Predictor functions as a clinical DSS - it augments the decision-making capacity '
        'of clinical staff without replacing their judgment. DSS theory mandates that such '
        'systems be designed with usability, explainability, and workflow integration as '
        'primary requirements, directly informing the system design choices in Chapter 4.'
    ),
    (
        'Ensemble Learning Theory',
        'Ensemble learning theory, grounded in the statistical concept of bias-variance '
        'decomposition, holds that combining multiple weak learners into a single model '
        'reduces both bias and variance compared to any individual model (Zhang et al., 2024). '
        'XGBoost implements this through gradient boosting - sequentially adding trees that '
        'correct the residual errors of previous trees - while Random Forest implements it '
        'through bagging. Both approaches are theoretically well-suited to LOS prediction '
        'because LOS is a complex, multi-factorial outcome that inherently resists capture '
        'by single-algorithm or linear models.'
    ),
    (
        'Health Informatics Framework',
        'Shortliffe and Cimino (2021) posit that the value of health information technology '
        'is realized only when three conditions are met: the technology is technically '
        'accurate, clinically relevant, and operationally integrated into existing workflows. '
        'This framework provides the theoretical basis for the three-pronged evaluation '
        'approach: ML model accuracy evaluation (RMSE, MAE, R2), clinical relevance '
        'assessment (LOS prediction as a bed management tool), and operational integration '
        'testing through SUS usability evaluation with Legacy Clinic staff.'
    ),
    (
        'Design Science Research Methodology',
        'Design Science Research (DSR), as defined by Hevner et al. (2004), is an IT '
        'research methodology that focuses on the creation and evaluation of IT artefacts '
        'intended to solve identified problems in organizational or societal contexts. DSR '
        'is adopted as the overarching research methodology because the primary output is a '
        'functional, evaluated IT artefact (the Patient LOS Predictor) rather than a purely '
        'empirical finding. The methodology requires that the artefact solve a specific '
        'validated problem, be developed using rigorous methods, and be evaluated against '
        'defined success criteria.'
    ),
    (
        'Hospital Operations Research Theory',
        'Operations Research (OR) applied to hospital management draws on queuing theory, '
        'simulation, and optimization to model patient flow, bed utilization, and resource '
        'allocation. LOS prediction is a foundational input to hospital OR models: without '
        'reliable LOS estimates, capacity planning models cannot generate actionable outputs. '
        'Barnes et al. (2023) demonstrated that a 14% reduction in bed-blocking episodes '
        'followed deployment of an ML-based LOS prediction system, providing direct evidence '
        'of the link between predictive accuracy and operational efficiency that justifies '
        'this research.'
    ),
]
for name, body in theories:
    mixed(name, body)
blank()

h('2.3.3 SUMMARY OF THE GAP')
para('The review of the existing literature reveals four specific gaps that this study addresses:')
blank()
gaps = [
    (
        'Absence of LOS Prediction Research in Rwanda',
        'No published study specifically addresses ML-based LOS prediction in Rwandan '
        'healthcare facilities. Nshimiyimana et al. (2024) confirmed that LOS prediction '
        'remains entirely unexplored in Rwanda as of 2024, despite its high operational '
        'relevance and the strong evidence base from neighboring East African countries.'
    ),
    (
        'Limited Application to Private Clinic Settings',
        'The majority of published LOS prediction studies target large public hospitals '
        'or tertiary academic medical centres. Private clinics in African cities - which '
        'have smaller patient volumes, less comprehensive digital records, and different '
        'admission mix profiles - have received minimal attention. Muhoza et al. (2024) '
        'confirmed that 68% of Kigali private clinic administrators identify bed management '
        'unpredictability as their top operational challenge, yet no validated tool exists.'
    ),
    (
        'MIMIC-IV Domain Adaptation Gap',
        'While MIMIC-IV is the global standard training dataset for LOS prediction research, '
        'no published study has addressed the domain adaptation challenge of applying MIMIC-IV '
        'trained models to African primary care settings. This research explicitly addresses '
        'this gap through local data supplementation and Africa-specific feature engineering.'
    ),
    (
        'Lack of End-to-End System Development',
        'Most published LOS prediction studies present model development results without '
        'addressing full system deployment. The gap between a trained ML model and a usable, '
        'integrated clinical decision support system - including the API layer, frontend '
        'interface, and database integration - is rarely addressed. This research fills that '
        'gap by delivering a fully implemented, evaluated system.'
    ),
]
for i, (title, body) in enumerate(gaps, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.line_spacing = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run(f'{i}. {title}: ')
    r1.font.name = 'Times New Roman'; r1.font.size = Pt(12); r1.bold = True
    r2 = p.add_run(body)
    r2.font.name = 'Times New Roman'; r2.font.size = Pt(12)
blank()

h('2.3.4 CONCEPTUAL FRAMEWORK')
para(
    'The conceptual framework for the Patient LOS Predictor describes the interaction between '
    'three primary entities: the Clinical Staff (User), the Patient LOS Predictor System '
    '(Platform), and the Hospital Administrator (Decision Maker), linked through a '
    'data-to-insight pipeline.'
)
blank()
para('Figure 1: Conceptual Framework of the Patient LOS Predictor System', bold=True, center=True)
para('[Input Layer > Feature Extraction > ML Prediction Engine > Output Layer > Clinical Decision Support > Feedback Loop]',
     center=True, italic=True)
blank()
para('The framework operates through four phases:')
blank()
phases = [
    (
        'Phase 1 - Data Input',
        'At admission, clinical staff enter patient data through the React.js interface: '
        'demographics (age, gender), admission details (type, department, insurance), '
        'diagnosis category, and available vital signs. This data is transmitted to the Flask REST API.'
    ),
    (
        'Phase 2 - Feature Processing and Prediction',
        'The Flask API preprocesses input data (encoding categorical variables, scaling '
        'numerical features) and passes it to the trained XGBoost model. The model generates '
        'a predicted LOS in days alongside a SHAP-based feature contribution breakdown '
        'specific to the individual patient.'
    ),
    (
        'Phase 3 - Decision Support Output',
        'The prediction and explanation are displayed on the React.js dashboard in an '
        'actionable format: predicted LOS, risk category (Short Stay 1-3 days, Medium Stay '
        '4-7 days, Long Stay 8-14 days, Extended Stay 15+ days), and the top three features '
        'driving the prediction.'
    ),
    (
        'Phase 4 - Administrative Analytics and Feedback Loop',
        'All predictions and actual LOS outcomes entered at discharge are stored in PostgreSQL '
        'and available to administrators through an analytics dashboard. This feedback loop '
        'enables continuous model performance monitoring and provides aggregated insights into '
        'patient flow patterns at Legacy Clinic.'
    ),
]
for name, body in phases:
    mixed(name, body)
blank()

h('2.4 CHAPTER SUMMARY')
para(
    'This chapter reviewed the substantial and growing body of empirical evidence supporting '
    'ML-based LOS prediction, drawing on the 2024 systematic review by Davoodi and Moradi, '
    'the multi-hospital deployment study by Barnes et al. (2023), the comparative analysis '
    'by Peng et al. (2023), and the African context research of Mwangi et al. (2023), '
    'Nshimiyimana et al. (2024), and Muhoza et al. (2024). The review demonstrated that '
    'XGBoost consistently achieves the strongest LOS prediction performance, and that '
    'SHAP-based interpretability is critical for clinical adoption. The theoretical review '
    'grounded the study in DSS theory, ensemble learning theory, the Health Informatics '
    'Framework, DSR methodology, and Hospital Operations Research theory. The four identified '
    'research gaps - absence of Rwanda-specific LOS prediction, limited private clinic focus, '
    'MIMIC-IV domain adaptation challenge, and lack of end-to-end deployment - directly '
    'motivate the contributions of this research. The following chapter details the research '
    'methodology employed to achieve the study\'s four specific objectives.'
)
doc.add_page_break()

# =============================================================================
# CHAPTER 3
# =============================================================================
h('CHAPTER 3: RESEARCH METHODOLOGY', center=True)
blank()

h('3.1 INTRODUCTION')
para(
    'This chapter describes the steps that will be followed to achieve the four research '
    'objectives of this study, focusing on the design, development, and evaluation of the '
    'Patient Length-of-Stay Predictor system at Legacy Clinic, Kigali. It details the '
    'research design, the area of study, the target population and sampling strategy, the '
    'data collection instruments, the methods for data presentation and analysis, and '
    'the measures taken to ensure validity, reliability, and ethical compliance. The chapter '
    'provides a comprehensive description of the research process that allows for future '
    'replication and independent verification of the study\'s findings.'
)
blank()

h('3.2 RESEARCH DESIGN')
para(
    'This study adopts a Design Science Research (DSR) methodology. DSR, as defined by '
    'Hevner et al. (2004), is an IS research methodology that focuses on the creation and '
    'rigorous evaluation of IT artefacts intended to solve clearly identified problems in '
    'organisational or societal contexts. DSR is selected because the central output of '
    'this study is a functional IT artefact - the Patient LOS Predictor web application - '
    'rather than a purely observational finding. The methodology requires that the artefact '
    'be designed to address a specific validated problem, developed using rigorous engineering '
    'and scientific methods, and evaluated against defined performance and usability criteria.'
)
blank()
para(
    'Complementing DSR, this study employs a mixed-methods approach within its evaluation '
    'phase: quantitative methods assess ML model performance (RMSE, MAE, R2) and system '
    'usability (SUS scores), while qualitative methods gather contextual feedback from '
    'clinical staff at Legacy Clinic regarding the system\'s practical utility and '
    'integration into existing workflows.'
)
blank()

h('3.2.1 DSR FRAMEWORK')
para(
    'The research follows the three-cycle DSR framework articulated by Hevner (2007):'
)
blank()
for name, body in [
    (
        'Relevance Cycle',
        'The problem of manual, inaccurate LOS estimation at Legacy Clinic is identified '
        'through stakeholder engagement with clinical and administrative staff, supported '
        'by quantitative evidence from Muhoza et al. (2024). This cycle grounds the research '
        'in a real operational need and ensures the artefact addresses a problem of genuine '
        'significance to the Rwandan healthcare environment.'
    ),
    (
        'Rigor Cycle',
        'The design of the LOS prediction system is informed by the knowledge base of '
        'existing research: MIMIC-IV benchmark dataset, XGBoost and Random Forest methods '
        'validated in Davoodi and Moradi (2024), SHAP interpretability from Lundberg et al. '
        '(2020), and the Health Informatics Framework of Shortliffe and Cimino (2021). This '
        'cycle ensures the artefact is built on scientifically validated foundations.'
    ),
    (
        'Design Cycle',
        'The core iterative process of building, testing, and refining the artefact, '
        'including data preprocessing, model training and comparison (XGBoost vs. Random '
        'Forest), Flask API development, React.js frontend development, PostgreSQL '
        'integration, and usability testing. Each iteration refines both the technical '
        'implementation and its alignment with Legacy Clinic\'s operational requirements.'
    ),
]:
    mixed(name, body)
blank()

h('3.3 AREA OF STUDY')
para(
    'The study is conducted at Legacy Clinic, a private inpatient healthcare facility located '
    'in Kigali, Rwanda, providing services across Internal Medicine, Surgery, Obstetrics and '
    'Gynaecology, and Paediatrics. Kigali is selected as the geographical focus because it '
    'represents Rwanda\'s most digitally advanced urban environment with the highest '
    'concentration of private healthcare facilities and growing pressure on hospital capacity '
    'from rapid urbanization. A survey by Muhoza et al. (2024) confirmed that bed management '
    'unpredictability is the leading operational challenge for 68% of Kigali private clinic '
    'administrators, directly validating Legacy Clinic as a representative and impactful '
    'case study for this research.'
)
blank()

h('3.4 POPULATION AND SELECTION OF THE SAMPLE')
h('3.4.1 TARGET POPULATION')
para('The target population for this study comprises two distinct groups:')
blank()
for name, body in [
    (
        'Patient Admission Records',
        'Historical inpatient admission records from Legacy Clinic covering 2022 to 2025, '
        'supplemented by records from the MIMIC-IV clinical database. These records provide '
        'the training and validation data for the ML prediction model. The population '
        'includes all adult inpatient admissions (age 18 years and above) across all '
        'departments, excluding day surgery cases, outpatient visits, and admissions with '
        'incomplete core fields.'
    ),
    (
        'Clinical and Administrative Staff',
        'Clinical staff (ward nurses, attending physicians) and hospital administrators at '
        'Legacy Clinic who will interact with the LOS prediction dashboard in their daily '
        'workflow. This population is relevant to the usability evaluation phase. Based on '
        'initial engagement with the clinic, this population is estimated at 20 to 30 individuals.'
    ),
]:
    mixed(name, body)
blank()

h('3.4.2 SAMPLING STRATEGY')
para('Two sampling strategies are applied, corresponding to the two target populations:')
blank()
para(
    'a) Patient Records (ML Training Data): A purposive sampling approach is used to select '
    'patient admission records meeting defined inclusion criteria. From the MIMIC-IV dataset, '
    'a stratified random sample of 25,000 adult admissions is drawn, stratified by admission '
    'type (emergency, elective, urgent) to ensure balanced representation. From Legacy Clinic, '
    'all available admission records meeting inclusion criteria (estimated 500 to 800 records) '
    'will be included. Slovin\'s formula is applied to determine the minimum acceptable sample '
    'size for the local validation set:'
)
blank()
para('n = N / (1 + N x e2)', bold=True, center=True)
blank()
para(
    'Where n = required sample size, N = total available Legacy Clinic records, e = margin '
    'of error (0.05). For an estimated N = 700 records, this yields n = 254 records as the '
    'minimum validation set size.'
)
blank()
para(
    'b) Clinical Staff (Usability Evaluation): A census sampling approach is used, targeting '
    'all available clinical and administrative staff at Legacy Clinic who interact with '
    'patient admission and bed management processes.'
)
blank()

para('Table 1: Population and Sample Size', bold=True, center=True)
t = doc.add_table(rows=1, cols=5)
t.style = 'Table Grid'
for cell, txt in zip(t.rows[0].cells,
                     ['Category', 'Target Population (N)', 'Margin of Error (e)',
                      'Sample Size (n)', 'Actual Participants']):
    p2 = cell.paragraphs[0]
    p2.paragraph_format.line_spacing = Pt(18)
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p2.add_run(txt)
    r.font.name = 'Times New Roman'; r.font.size = Pt(11); r.bold = True

for row_data in [
    ['MIMIC-IV Records', '299,712', '5%', '25,000', '25,000'],
    ['Legacy Clinic Records', '~700', '5%', '254', 'All eligible'],
    ['Clinical Staff (SUS)', '~25', '5%', '22', 'All available'],
]:
    row = t.add_row()
    for cell, txt in zip(row.cells, row_data):
        p2 = cell.paragraphs[0]
        p2.paragraph_format.line_spacing = Pt(18)
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p2.add_run(txt)
        r.font.name = 'Times New Roman'; r.font.size = Pt(11)
blank()

h('3.5 TOOLS FOR DATA COLLECTION')
for name, body in [
    (
        'MIMIC-IV Clinical Database',
        'The primary training dataset is the MIMIC-IV database (Johnson et al., 2023), '
        'accessed through the PhysioNet platform after completion of required CITI Programme '
        'data use training. Specific tables used include: ADMISSIONS (admission type, dates, '
        'LOS), PATIENTS (age, gender), DIAGNOSES_ICD (ICD-10 codes), ICUSTAYS (ICU flag), '
        'and LABEVENTS (selected lab values from the first 24 hours of admission). Records '
        'with missing LOS values or impossible values (negative or above 180 days) are excluded.'
    ),
    (
        'Legacy Clinic Admission Register',
        'Historical inpatient admission records from Legacy Clinic covering 2022-2025, '
        'obtained with institutional permission and fully de-identified by the clinic\'s '
        'data officer prior to handover. Fields include: patient age, gender, admission date '
        'and department, primary ICD-10 diagnosis, insurance category, length of stay, and '
        'attending physician specialty.'
    ),
    (
        'System Usability Scale (SUS) Questionnaire',
        'The SUS is a validated 10-item questionnaire measuring system usability on a '
        '5-point Likert scale, producing a composite score from 0 to 100, with scores above '
        '68 considered above-average usability (Brooke, 1996; Bangor et al., 2008). The SUS '
        'will be administered to Legacy Clinic clinical staff following a structured '
        'demonstration and hands-on session with the LOS prediction dashboard.'
    ),
    (
        'Semi-Structured Interview Guide',
        'A brief semi-structured interview guide of 5 to 7 open-ended questions will collect '
        'qualitative feedback from clinical staff regarding the perceived clinical utility of '
        'LOS predictions, barriers to adoption, and suggestions for system improvement. '
        'This instrument complements the quantitative SUS scores with contextual insights.'
    ),
]:
    mixed(name, body)
blank()

h('3.6 COLLECTION OF DATA')
for step, body in [
    (
        'Step 1 - MIMIC-IV Data Extraction',
        'Relevant tables queried from MIMIC-IV PostgreSQL database using structured SQL. '
        'Selected features include: subject_id, hadm_id, admission_type, admittime, '
        'dischtime, calculated LOS, age, gender, primary ICD-10 diagnosis code, number '
        'of diagnoses (comorbidity count), ICU flag, and selected lab values (haemoglobin, '
        'creatinine, white blood cell count) from the first 24 hours of admission.'
    ),
    (
        'Step 2 - Legacy Clinic Records Collection',
        'De-identified admission records exported from Legacy Clinic\'s hospital information '
        'system. The researcher will coordinate with the clinic\'s data officer to verify '
        'de-identification and ensure exported fields match the feature requirements of the '
        'prediction model.'
    ),
    (
        'Step 3 - Feature Engineering and Preprocessing',
        'Both datasets merged and preprocessed using Python (Pandas, NumPy). Steps include: '
        'missing value handling (mean imputation for continuous, mode for categorical), '
        'categorical encoding (one-hot for admission type and department, label encoding '
        'for diagnosis category), continuous feature scaling (StandardScaler), and '
        'outlier removal using the IQR method.'
    ),
    (
        'Step 4 - SUS and Interview Administration',
        'Following system deployment and a 30-minute structured demonstration, clinical '
        'staff will complete the SUS questionnaire independently. Semi-structured interviews '
        '(15 to 20 minutes each) will be conducted with a purposive sub-sample of 5 to 8 '
        'staff members, recorded with written consent and transcribed for thematic analysis.'
    ),
]:
    mixed(step, body)
blank()

h('3.7 PRESENTATION AND ANALYSIS OF DATA')
for name, body in [
    (
        'Feature Importance Analysis (Objective 1)',
        'Following model training, SHAP values will be computed to identify and rank the '
        'most significant predictors of LOS. Results will be presented as a horizontal bar '
        'chart of mean absolute SHAP values for the top 15 features, accompanied by a SHAP '
        'summary plot showing the direction and magnitude of each feature\'s influence on '
        'individual predictions (Lundberg et al., 2020).'
    ),
    (
        'Model Performance Evaluation (Objective 2)',
        'XGBoost and Random Forest models will be evaluated on a held-out test set (20% of '
        'total data) using RMSE, MAE, and R2. Both models will be tuned using 5-fold '
        'cross-validation and grid search hyperparameter optimization. Results will be '
        'presented in a comparative performance table and residual error distribution plots. '
        'RMSE Formula: RMSE = sqrt((1/n) x sum of (y_predicted - y_actual)^2)'
    ),
    (
        'System Usability Analysis (Objective 4)',
        'SUS scores will be calculated using the standard formula and interpreted against '
        'the SUS benchmark scale. The overall mean SUS score will be reported alongside '
        'descriptive statistics (standard deviation, range). Qualitative interview data '
        'will be analysed using thematic analysis, coding transcripts for themes related '
        'to usability, clinical utility, and adoption intent.'
    ),
]:
    mixed(name, body)
blank()

h('3.8 VALIDITY AND RELIABILITY')
for name, body in [
    (
        'Content Validity',
        'Features selected for the LOS prediction model are grounded in the empirical '
        'literature, specifically Davoodi and Moradi (2024) and Zhang et al. (2024), which '
        'consistently identify age, admission type, primary diagnosis, comorbidity count, '
        'and admission vitals as the most clinically valid LOS predictors. The SUS '
        'questionnaire has established psychometric validity across diverse application '
        'domains (Brooke, 1996; Bangor et al., 2008).'
    ),
    (
        'Internal Validity',
        'Potential confounds including data leakage will be prevented through strict '
        'temporal splitting of training and test sets and explicit exclusion of any '
        'features derived from post-admission clinical events. Model overfitting will be '
        'controlled through k-fold cross-validation and regularization hyperparameters.'
    ),
    (
        'External Validity',
        'The use of MIMIC-IV as the primary training dataset provides a large, diverse, '
        'and internationally validated data foundation. Domain adaptation to the Rwandan '
        'clinical context is addressed through Legacy Clinic data inclusion and '
        'Africa-specific feature engineering, including insurance category as a '
        'socioeconomic proxy validated by Mwangi et al. (2023).'
    ),
    (
        'Reliability',
        'The ML pipeline will be implemented as a reproducible Python notebook with '
        'fixed random seeds, ensuring all model training and evaluation results can be '
        'exactly reproduced. The Flask API and React.js frontend will undergo unit, '
        'integration, and functional testing to verify consistent system behaviour '
        'across different user inputs and device environments.'
    ),
]:
    mixed(name, body)
blank()

h('3.9 ETHICAL CONSIDERATIONS')
para(
    'This research involves clinical patient data and healthcare professionals as research '
    'participants. Strict ethical standards will be upheld throughout the research process, '
    'aligned with Rwandan data protection laws, University of Kigali research ethics '
    'guidelines, and international principles for responsible data use in health research.'
)
blank()
for name, body in [
    (
        'Patient Data Privacy and Anonymisation',
        'All patient records used in this research will be fully de-identified before '
        'analysis. MIMIC-IV data is already de-identified in compliance with HIPAA Safe '
        'Harbour standards (Johnson et al., 2023). Legacy Clinic records will be '
        'de-identified by the clinic\'s data officer prior to handover. The research will '
        'not attempt to re-identify any patient from the dataset.'
    ),
    (
        'Informed Consent',
        'All clinical staff participating in the SUS evaluation and interviews will provide '
        'written informed consent prior to participation. Consent forms will clearly state '
        'the study purpose, voluntary nature of participation, the right to withdraw at '
        'any time without consequence, and how data will be used and stored.'
    ),
    (
        'Institutional Approval',
        'Formal written permission will be obtained from Legacy Clinic\'s management before '
        'data collection commences. The research protocol will be reviewed and approved by '
        'the University of Kigali\'s Department of Information Technology supervisor.'
    ),
    (
        'Non-Maleficence',
        'The LOS prediction system is designed explicitly as a decision-support tool and '
        'will be clearly communicated to clinical staff as such. It does not replace clinical '
        'judgment, issue medical orders, or make autonomous discharge decisions. All system '
        'documentation will explicitly state that predictions are probabilistic estimates '
        'to be interpreted within the broader clinical context by qualified professionals.'
    ),
]:
    mixed(name, body)
blank()

h('3.10 CHAPTER SUMMARY')
para(
    'This chapter detailed the comprehensive methodology guiding the design, development, '
    'and evaluation of the Patient Length-of-Stay Predictor. The adoption of Design Science '
    'Research as the primary methodology ensures the research is anchored in both scientific '
    'rigour and practical relevance to Legacy Clinic\'s operational needs. The three-cycle '
    'DSR framework - Relevance, Rigor, and Design - provides a structured pathway from '
    'problem identification through artefact development to evaluation. The mixed-methods '
    'evaluation approach, combining quantitative ML performance metrics and SUS usability '
    'scores with qualitative interview data, ensures a comprehensive assessment of both '
    'technical accuracy and operational utility.'
)
blank()
para(
    'The sampling strategy - drawing on 25,000 MIMIC-IV records and all eligible Legacy '
    'Clinic records - provides both the data volume required for robust model training and '
    'the local contextual validity necessary for deployment in a Rwandan healthcare setting. '
    'The four data collection tools (MIMIC-IV, Legacy Clinic records, SUS questionnaire, '
    'and interview guide) directly correspond to the four specific objectives of the study, '
    'ensuring complete methodological alignment. The ethical framework, grounded in '
    'de-identification, informed consent, institutional approval, and data security '
    'protocols, ensures the research is conducted responsibly and in compliance with '
    'national and international standards.'
)
doc.add_page_break()

# =============================================================================
# REFERENCES
# =============================================================================
h('REFERENCES', center=True)
blank()
references = [
    'Bacchi, S., Tan, Y., Oakden-Rayner, L., Jannes, J., Kleinig, T., & Koblar, S. (2023). '
    'Updated benchmarks for machine learning prediction of inpatient length of stay: A '
    'systematic evaluation. Journal of the American Medical Informatics Association, 30(4), 701-710.',

    'Bangor, A., Kortum, P., & Miller, J. (2008). An empirical evaluation of the System '
    'Usability Scale. International Journal of Human-Computer Interaction, 24(6), 574-594.',

    'Barnes, S., Hamrock, E., Toerper, M., Siddiqui, S., & Levin, S. (2023). Deployment of '
    'real-time length-of-stay prediction in a multi-hospital network: Lessons from '
    'implementation. npj Digital Medicine, 6(1), 45. https://doi.org/10.1038/s41746-023-00772-6',

    'Brooke, J. (1996). SUS - A quick and dirty usability scale. In P. W. Jordan, B. Thomas, '
    'B. A. Weerdmeester, & I. L. McClelland (Eds.), Usability Evaluation in Industry '
    '(pp. 189-194). Taylor & Francis.',

    'Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. Proceedings '
    'of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, '
    '785-794. https://doi.org/10.1145/2939672.2939785',

    'Davoodi, R., & Moradi, M. H. (2024). Machine learning approaches for hospital length of '
    'stay prediction: A systematic review and meta-analysis. Artificial Intelligence in '
    'Medicine, 147, 102745. https://doi.org/10.1016/j.artmed.2024.102745',

    'Hevner, A. R. (2007). A three cycle view of design science research. Scandinavian '
    'Journal of Information Systems, 19(2), 87-92.',

    'Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information '
    'systems research. MIS Quarterly, 28(1), 75-105.',

    'Johnson, A. E. W., Bulgarelli, L., Shen, L., Gayles, A., Shammout, A., Horng, S., '
    'Pollard, T. J., Hao, S., Moody, B., Gow, B., Lehman, L. H., Celi, L. A., & Mark, R. G. '
    '(2023). MIMIC-IV, a freely accessible electronic health record dataset. Scientific Data, '
    '10(1), 1. https://doi.org/10.1038/s41597-022-01899-x',

    'Keen, P. G. W., & Scott Morton, M. S. (1978). Decision Support Systems: An '
    'Organizational Perspective. Addison-Wesley.',

    'Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., '
    'Himmelfarb, J., Bansal, N., & Lee, S. I. (2020). From local explanations to global '
    'understanding with explainable AI for trees. Nature Machine Intelligence, 2(1), 56-67. '
    'https://doi.org/10.1038/s42256-019-0138-9',

    'Ministry of Health, Rwanda. (2023). Health Sector Strategic Plan V (HSSP V) Progress '
    'Report 2023. Government of Rwanda.',

    'Ministry of ICT and Innovation, Rwanda. (2024). Rwanda Digital Transformation '
    'Policy 2024-2029. Government of Rwanda.',

    'Muhoza, B., Kalimba, E., & Uwimana, A. (2024). Adoption of digital health technologies '
    'in Rwandan private healthcare facilities: Barriers and opportunities. Rwanda Journal of '
    'Medicine and Health Sciences, 7(1), 12-24.',

    'Mwangi, P., Odera, E., Mugo, N., & Kariuki, S. (2023). Predicting inpatient length of '
    'stay in East African hospitals using gradient boosting: A multi-site validation study. '
    'BMC Medical Informatics and Decision Making, 23(1), 98. '
    'https://doi.org/10.1186/s12911-023-02195-3',

    'Nshimiyimana, A., Uwizeyimana, V., & Gasana, J. (2024). Machine learning applications '
    'in Rwandan healthcare: Current state and future directions. East African Health Research '
    'Journal, 8(2), 45-58.',

    'Peng, X., Li, Y., Wang, P., Mo, L., Chen, Q., Jiang, T., Xu, Z., Jiang, W., Hu, Y., '
    'Du, Y., & Liu, F. (2023). The development and comparison of predictive models for length '
    'of hospital stay by deep learning and traditional methods. BMC Medical Informatics and '
    'Decision Making, 23, 222. https://doi.org/10.1186/s12911-023-02296-z',

    'Rajpurkar, P., Chen, E., Banerjee, O., & Topol, E. J. (2022). AI in health and medicine. '
    'Nature Medicine, 28(1), 31-38. https://doi.org/10.1038/s41591-021-01614-0',

    'Shortliffe, E. H., & Cimino, J. J. (Eds.). (2021). Biomedical Informatics: Computer '
    'Applications in Health Care and Biomedicine (5th ed.). Springer.',

    'World Health Organization. (2023). Global Strategy on Digital Health 2020-2025: '
    'Implementation Progress Report. WHO Press.',

    'World Health Organization. (2024). Artificial Intelligence for Health: Considerations '
    'for Advancing Responsible AI in the Health Sector. WHO Press.',

    'Zhang, Z., Cao, L., Chen, R., Zhao, Y., Zhang, L., & Dong, Y. (2024). Electronic health '
    'records and machine learning in prediction of hospital readmission and length of stay: '
    'A systematic review and meta-analysis. Journal of Biomedical Informatics, 149, 104561. '
    'https://doi.org/10.1016/j.jbi.2023.104561',
]
for ref in references:
    p = doc.add_paragraph()
    p.paragraph_format.space_before  = Pt(0)
    p.paragraph_format.space_after   = Pt(4)
    p.paragraph_format.line_spacing  = Pt(18)
    p.paragraph_format.left_indent   = Pt(36)
    p.paragraph_format.first_line_indent = Pt(-36)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(ref)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
doc.add_page_break()

# =============================================================================
# APPENDIX: TIME FRAME
# =============================================================================
h('APPENDIX A: RESEARCH TIME FRAME', center=True)
blank()
para('Table 2: Research Time Frame for the Patient Length-of-Stay Predictor Project',
     bold=True, center=True)
blank()

tf = doc.add_table(rows=1, cols=8)
tf.style = 'Table Grid'
for cell, txt in zip(tf.rows[0].cells,
                     ['Activity', 'Wk 1-2', 'Wk 3-4', 'Wk 5-6',
                      'Wk 7-8', 'Wk 9-10', 'Wk 11-12', 'Wk 13-14']):
    p2 = cell.paragraphs[0]
    p2.paragraph_format.line_spacing = Pt(18)
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p2.add_run(txt)
    r.font.name = 'Times New Roman'; r.font.size = Pt(10); r.bold = True

activities = [
    ('Literature Review & Problem Analysis',          'X', 'X', '',  '',  '',  '',  ''),
    ('Dataset Acquisition (MIMIC-IV & Legacy Clinic)','',  'X', 'X', '',  '',  '',  ''),
    ('Data Preprocessing & Feature Engineering',      '',  '',  'X', 'X', '',  '',  ''),
    ('ML Model Training & Comparison (XGBoost/RF)',   '',  '',  '',  'X', 'X', '',  ''),
    ('Flask REST API Development',                    '',  '',  '',  'X', 'X', '',  ''),
    ('PostgreSQL Database Design & Integration',      '',  '',  '',  '',  'X', 'X', ''),
    ('React.js Frontend Development',                 '',  '',  '',  '',  'X', 'X', ''),
    ('System Integration & Internal Testing',         '',  '',  '',  '',  '',  'X', 'X'),
    ('Usability Evaluation at Legacy Clinic (SUS)',   '',  '',  '',  '',  '',  'X', 'X'),
    ('Data Analysis & Interpretation',                '',  '',  '',  '',  '',  '',  'X'),
    ('Report Writing & Final Submission',             '',  '',  '',  '',  '',  'X', 'X'),
]
for act in activities:
    row = tf.add_row()
    for i, (cell, txt) in enumerate(zip(row.cells, act)):
        p2 = cell.paragraphs[0]
        p2.paragraph_format.line_spacing = Pt(18)
        p2.alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
        r = p2.add_run(txt)
        r.font.name = 'Times New Roman'; r.font.size = Pt(10)

# =============================================================================
# SAVE
# =============================================================================
out = r'C:\Users\kunda\OneDrive\Desktop\Uwera_Solange_LOS_Predictor_Proposal.docx'
doc.save(out)
print(f'Saved: {out}')
