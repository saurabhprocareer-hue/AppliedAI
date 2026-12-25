"""Fictional patient records used to populate a demo database.

Each patient carries their own visits, and each visit carries the diagnoses
and lab results recorded during it, so no cross-referencing by index is needed.
Diagnosis and lab dates are taken from the visit they belong to.
"""

from __future__ import annotations

from typing import NamedTuple, Optional


class Dx(NamedTuple):
    code: str
    name: str
    kind: str  # "acute" | "chronic"


class Lab(NamedTuple):
    test: str
    value: float
    unit: str
    normal_range: str
    flagged: bool


class Visit(NamedTuple):
    admitted: str
    discharged: str
    kind: str
    department: str
    doctor: str
    diagnoses: tuple[Dx, ...] = ()
    labs: tuple[Lab, ...] = ()


class Rx(NamedTuple):
    drug: str
    dose: str
    started: str
    stopped: Optional[str] = None


class Patient(NamedTuple):
    name: str
    age: int
    gender: str
    blood_type: str
    phone: str
    visits: tuple[Visit, ...]
    meds: tuple[Rx, ...]


# Reusable diagnoses
CHF = Dx("I50.9", "Congestive Heart Failure", "chronic")
T2DM = Dx("E11.9", "Type 2 Diabetes Mellitus", "chronic")
HTN = Dx("I10", "Essential Hypertension", "chronic")
CAD = Dx("I25.10", "Coronary Artery Disease", "chronic")
CKD3 = Dx("N18.3", "Chronic Kidney Disease Stage 3", "chronic")
COPD = Dx("J44.1", "COPD Exacerbation", "chronic")
PNEUMONIA = Dx("J18.9", "Pneumonia", "acute")
AFIB = Dx("I48.91", "Atrial Fibrillation", "chronic")

# Reusable reference ranges
A1C = ("%", "4.0-5.6")
GLUCOSE = ("mg/dL", "70-99")
CREAT = ("mg/dL", "0.6-1.2")
BNP = ("pg/mL", "<100")
LDL = ("mg/dL", "<100")
TROP = ("ng/mL", "<0.04")
SPO2 = ("%", "95-100")
WBC = ("x10^9/L", "4.0-11.0")
EGFR = ("mL/min", ">60")
HGB_F = ("g/dL", "12.0-16.0")
CEA = ("ng/mL", "<5.0")
INR = ("", "2.0-3.0")


def lab(test: str, value: float, ref: tuple[str, str], flagged: bool = True) -> Lab:
    return Lab(test, value, ref[0], ref[1], flagged)


PATIENTS: tuple[Patient, ...] = (
    Patient(
        "Margaret Collins", 72, "F", "A+", "555-0101",
        visits=(
            Visit("2024-01-10", "2024-01-14", "Emergency", "Cardiology", "Dr. Reeves",
                  (CHF, T2DM),
                  (lab("HbA1c", 8.9, A1C), lab("BNP", 850, BNP), lab("Creatinine", 1.4, CREAT),
                   lab("Sodium", 132, ("mEq/L", "136-145")))),
            Visit("2024-03-22", "2024-03-25", "Follow-up", "Endocrinology", "Dr. Shah", (T2DM,)),
            Visit("2024-06-05", "2024-06-08", "Emergency", "Cardiology", "Dr. Reeves", (CHF, HTN)),
            Visit("2024-09-18", "2024-09-20", "Routine", "Endocrinology", "Dr. Shah", (),
                  (lab("HbA1c", 7.8, A1C), lab("Fasting Glucose", 162, GLUCOSE))),
            Visit("2024-12-01", "2024-12-04", "Emergency", "Cardiology", "Dr. Reeves", (CHF,)),
        ),
        meds=(
            Rx("Metformin", "500mg twice daily", "2022-06-01"),
            Rx("Furosemide", "40mg daily", "2023-01-10"),
            Rx("Lisinopril", "10mg daily", "2021-03-15"),
            Rx("Aspirin", "81mg daily", "2021-03-15"),
            Rx("Atorvastatin", "40mg at night", "2022-01-01"),
        ),
    ),
    Patient(
        "Robert Nguyen", 65, "M", "O+", "555-0102",
        visits=(
            Visit("2024-02-14", "2024-02-17", "Emergency", "Cardiology", "Dr. Reeves",
                  (CAD, HTN),
                  (lab("Troponin I", 0.08, TROP), lab("LDL Cholesterol", 148, LDL),
                   lab("HDL Cholesterol", 38, ("mg/dL", ">40")))),
            Visit("2024-05-30", "2024-06-01", "Follow-up", "Cardiology", "Dr. Reeves", (CAD,)),
            Visit("2024-11-10", "2024-11-12", "Routine", "Cardiology", "Dr. Reeves",
                  (CAD, HTN),
                  (lab("LDL Cholesterol", 112, LDL), lab("Creatinine", 1.1, CREAT, flagged=False))),
        ),
        meds=(
            Rx("Metoprolol", "25mg twice daily", "2023-02-14"),
            Rx("Atorvastatin", "80mg at night", "2023-02-14"),
            Rx("Aspirin", "81mg daily", "2023-02-14"),
            Rx("Lisinopril", "20mg daily", "2023-02-14"),
        ),
    ),
    Patient(
        "Linda Patel", 58, "F", "B+", "555-0103",
        visits=(
            Visit("2024-03-05", "2024-03-07", "Emergency", "Nephrology", "Dr. Okafor",
                  (T2DM, CKD3),
                  (lab("HbA1c", 9.2, A1C), lab("eGFR", 38, EGFR), lab("Creatinine", 2.1, CREAT),
                   lab("Potassium", 5.6, ("mEq/L", "3.5-5.1")))),
            Visit("2024-07-22", "2024-07-24", "Routine", "Endocrinology", "Dr. Shah", (T2DM,)),
            Visit("2024-10-15", "2024-10-16", "Follow-up", "Nephrology", "Dr. Okafor",
                  (CKD3,),
                  (lab("eGFR", 35, EGFR), lab("Creatinine", 2.3, CREAT))),
        ),
        meds=(
            Rx("Metformin", "1000mg twice daily", "2021-05-01"),
            Rx("Insulin Glargine", "20 units nightly", "2023-03-05"),
            Rx("Amlodipine", "5mg daily", "2022-08-10"),
            Rx("Erythropoietin", "3000 IU weekly", "2024-03-05"),
        ),
    ),
    Patient(
        "James Walker", 81, "M", "AB+", "555-0104",
        visits=(
            Visit("2024-01-08", "2024-01-15", "Emergency", "Pulmonology", "Dr. Cho",
                  (COPD, CHF),
                  (lab("SpO2", 84, SPO2), lab("FEV1", 32, ("% predicted", ">=80")),
                   lab("BNP", 1240, BNP), lab("WBC", 14.2, WBC))),
            Visit("2024-02-20", "2024-02-25", "Emergency", "Cardiology", "Dr. Reeves",
                  (CHF, PNEUMONIA),
                  (lab("Troponin I", 0.12, TROP), lab("BNP", 980, BNP))),
            Visit("2024-04-10", "2024-04-14", "Follow-up", "Pulmonology", "Dr. Cho", (COPD,)),
            Visit("2024-06-28", "2024-07-02", "Emergency", "Cardiology", "Dr. Reeves", (CHF,)),
            Visit("2024-09-05", "2024-09-09", "Emergency", "Pulmonology", "Dr. Cho", (COPD,)),
            Visit("2024-11-30", "2024-12-05", "Emergency", "Cardiology", "Dr. Reeves",
                  (CHF, PNEUMONIA),
                  (lab("SpO2", 88, SPO2), lab("WBC", 16.5, WBC))),
        ),
        meds=(
            Rx("Tiotropium", "18mcg inhaled daily", "2020-01-01"),
            Rx("Furosemide", "80mg twice daily", "2020-06-01"),
            Rx("Carvedilol", "6.25mg twice daily", "2020-06-01"),
            Rx("Warfarin", "5mg daily", "2021-01-01"),
            Rx("Prednisone", "10mg daily", "2024-01-08", "2024-01-21"),
            Rx("Oxygen therapy", "2L/min continuous", "2023-06-01"),
        ),
    ),
    Patient(
        "Susan Martinez", 47, "F", "A-", "555-0105",
        visits=(
            Visit("2024-04-18", "2024-04-19", "Emergency", "Pulmonology", "Dr. Cho",
                  (Dx("J45.41", "Moderate Persistent Asthma", "chronic"),),
                  (lab("SpO2", 91, SPO2), lab("Peak Flow", 65, ("% predicted", ">=80")))),
            Visit("2024-09-10", "2024-09-10", "Routine", "Primary Care", "Dr. Pham",
                  (Dx("F41.1", "Generalized Anxiety Disorder", "chronic"),),
                  (lab("SpO2", 97, SPO2, flagged=False),)),
        ),
        meds=(
            Rx("Albuterol inhaler", "2 puffs as needed", "2019-04-01"),
            Rx("Fluticasone", "220mcg inhaled daily", "2020-01-01"),
            Rx("Sertraline", "50mg daily", "2023-09-10"),
        ),
    ),
    Patient(
        "David Kim", 55, "M", "O-", "555-0106",
        visits=(
            Visit("2024-03-12", "2024-03-14", "Routine", "Endocrinology", "Dr. Shah",
                  (T2DM, Dx("E66.9", "Obesity", "chronic"))),
            Visit("2024-08-05", "2024-08-07", "Emergency", "Endocrinology", "Dr. Shah",
                  (Dx("E11.65", "T2DM with Hyperglycemia", "acute"),),
                  (lab("Fasting Glucose", 380, GLUCOSE), lab("HbA1c", 10.1, A1C))),
            Visit("2024-11-20", "2024-11-21", "Follow-up", "Endocrinology", "Dr. Shah",
                  (Dx("E78.5", "Hyperlipidemia", "chronic"),),
                  (lab("LDL Cholesterol", 142, LDL), lab("HbA1c", 8.4, A1C))),
        ),
        meds=(
            Rx("Metformin", "850mg twice daily", "2022-03-01"),
            Rx("Semaglutide", "1mg weekly injection", "2023-08-01"),
            Rx("Atorvastatin", "40mg at night", "2023-03-12"),
        ),
    ),
    Patient(
        "Barbara Thompson", 69, "F", "B-", "555-0107",
        visits=(
            Visit("2024-02-01", "2024-02-07", "Emergency", "Neurology", "Dr. Chen",
                  (Dx("I63.9", "Cerebral Infarction (Stroke)", "acute"), AFIB),
                  (lab("INR", 1.1, INR), lab("Platelet Count", 98, ("x10^9/L", "150-400")))),
            Visit("2024-05-14", "2024-05-16", "Follow-up", "Cardiology", "Dr. Reeves", (AFIB,)),
            Visit("2024-10-22", "2024-10-24", "Emergency", "Cardiology", "Dr. Reeves",
                  (AFIB, HTN),
                  (lab("INR", 2.4, INR, flagged=False), lab("BNP", 320, BNP))),
        ),
        meds=(
            Rx("Warfarin", "4mg daily", "2024-02-01"),
            Rx("Metoprolol", "50mg twice daily", "2024-02-01"),
            Rx("Lisinopril", "10mg daily", "2024-02-01"),
            Rx("Clopidogrel", "75mg daily", "2024-02-01"),
            Rx("Atorvastatin", "80mg at night", "2024-02-01"),
        ),
    ),
    Patient(
        "Charles Brown", 38, "M", "A+", "555-0108",
        visits=(
            Visit("2024-07-04", "2024-07-05", "Emergency", "General Surgery", "Dr. Adams",
                  (Dx("K35.80", "Acute Appendicitis", "acute"),),
                  (lab("WBC", 14.8, WBC), lab("CRP", 85, ("mg/L", "<10")),
                   lab("Hemoglobin", 14.2, ("g/dL", "13.5-17.5"), flagged=False))),
        ),
        meds=(
            Rx("Amoxicillin", "500mg three times daily", "2024-07-05", "2024-07-12"),
        ),
    ),
    Patient(
        "Patricia Davis", 74, "F", "O+", "555-0109",
        visits=(
            Visit("2024-02-28", "2024-03-02", "Emergency", "Orthopedics", "Dr. Lee",
                  (Dx("M81.0", "Osteoporosis", "chronic"),
                   Dx("S72.001", "Femoral Neck Fracture", "acute")),
                  (lab("Hemoglobin", 9.8, HGB_F), lab("Calcium", 8.1, ("mg/dL", "8.5-10.5")))),
            Visit("2024-06-15", "2024-06-16", "Routine", "Primary Care", "Dr. Pham",
                  (HTN,),
                  (lab("Hemoglobin", 11.2, HGB_F),)),
            Visit("2024-10-08", "2024-10-10", "Follow-up", "Psychiatry", "Dr. Torres",
                  (Dx("F32.1", "Major Depressive Disorder", "chronic"),),
                  (lab("TSH", 3.2, ("mIU/L", "0.4-4.0"), flagged=False),)),
        ),
        meds=(
            Rx("Alendronate", "70mg weekly", "2022-02-28"),
            Rx("Calcium + D3", "1200mg/800IU daily", "2022-02-28"),
            Rx("Amlodipine", "10mg daily", "2023-06-15"),
            Rx("Sertraline", "100mg daily", "2024-10-08"),
        ),
    ),
    Patient(
        "Michael Johnson", 62, "M", "AB-", "555-0110",
        visits=(
            Visit("2024-03-20", "2024-03-24", "Emergency", "Oncology", "Dr. Rivera",
                  (Dx("C34.12", "Lung Cancer (Right Upper Lobe)", "chronic"), T2DM),
                  (lab("CEA", 12.4, CEA), lab("HbA1c", 8.1, A1C))),
            Visit("2024-07-08", "2024-07-09", "Routine", "Oncology", "Dr. Rivera",
                  (Dx("C34.12", "Lung Cancer in Remission", "chronic"),),
                  (lab("CEA", 4.2, CEA, flagged=False),)),
            Visit("2024-11-05", "2024-11-07", "Follow-up", "Endocrinology", "Dr. Shah",
                  (T2DM,),
                  (lab("HbA1c", 7.6, A1C), lab("Fasting Glucose", 148, GLUCOSE))),
        ),
        meds=(
            Rx("Metformin", "500mg twice daily", "2022-01-01"),
            Rx("Pembrolizumab", "200mg IV q3 weeks", "2023-03-20", "2024-09-20"),
            Rx("Ondansetron", "8mg as needed", "2023-03-20", "2024-09-20"),
            Rx("Dexamethasone", "4mg daily", "2023-03-20", "2024-01-01"),
        ),
    ),
)
