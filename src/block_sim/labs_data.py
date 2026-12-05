"""Reference values shown in the Lab Values panel.

Two kinds of rows:

* Exam-table rows (``x`` False): copied from NBME's official *Laboratory Values* sheet
  (revision linked from https://www.nbme.org/laboratory-values, checked against the April 2026 PDF).
  Both columns, including the SI column, are NBME's own printed values, not conversions, so the
  panel shows exactly what is shown on test day. The order follows the sheet.
* Extra rows (``x`` True): common clinical references that are NOT on the exam sheet
  (INR, BNP, lactate, B12, ...). They are badged "extra" in the panel so they are never
  mistaken for exam-provided values. Their SI values are computed with the factors below.

Re-check against the official table whenever NBME revises it: https://www.nbme.org/laboratory-values
"""

from __future__ import annotations

# conventional -> SI multiplication factors (standard values, e.g. from AMA Manual of Style SI tables)
FACTORS = {
    "bili": 17.104,       # mg/dL -> µmol/L
    "ca": 0.2495,         # mg/dL -> mmol/L
    "chol": 0.02586,      # mg/dL -> mmol/L
    "tg": 0.01129,        # mg/dL -> mmol/L
    "cortisol": 27.59,    # µg/dL -> nmol/L
    "creat": 88.42,       # mg/dL -> µmol/L
    "bun": 0.357,         # mg/dL urea nitrogen -> mmol/L urea
    "mg": 0.4114,         # mg/dL -> mmol/L
    "phos": 0.3229,       # mg/dL -> mmol/L
    "glu": 1 / 18.016,    # mg/dL -> mmol/L
    "iron": 0.1791,       # µg/dL -> µmol/L
    "t4": 12.87,          # µg/dL -> nmol/L
    "ft4": 12.87,         # ng/dL -> pmol/L
    "t3": 0.01536,        # ng/dL -> nmol/L
    "urate": 0.05948,     # mg/dL -> mmol/L
    "mmhg_kpa": 0.13332,  # mm Hg -> kPa
    "gdl_gl": 10.0,       # g/dL -> g/L
    "mgdl_gl": 0.01,      # mg/dL -> g/L
    "b12": 0.7378,        # pg/mL -> pmol/L
    "folate": 2.266,      # ng/mL -> nmol/L
    "vitd": 2.496,        # ng/mL -> nmol/L
    "ammonia": 0.5872,    # µg/dL -> µmol/L
    "testo": 0.03467,     # ng/dL -> nmol/L
    "ca_ion": 0.2495,
    "uca_24": 0.02495,    # mg/24 h -> mmol/24 h
}


def _fmt(v: float, d: int) -> str:
    s = f"{v:,.{d}f}" if d > 0 else f"{round(v):,}"
    return s


def rng(lo, hi, unit, f=None, si_unit=None, d=1, si_d=None):
    """Range row helper -> (conventional, SI). ``f`` is a FACTORS key or a number (1 = same)."""
    conv = f"{_fmt(lo, d)}–{_fmt(hi, d)} {unit}".strip()
    if f is None:
        return conv, ""
    k = FACTORS[f] if isinstance(f, str) else f
    sd = d if si_d is None else si_d
    return conv, f"{_fmt(lo * k, sd)}–{_fmt(hi * k, sd)} {si_unit or unit}".strip()


def lim(op, v, unit, f=None, si_unit=None, d=1, si_d=None):
    conv = f"{op}{_fmt(v, d)} {unit}".strip()
    if f is None:
        return conv, ""
    k = FACTORS[f] if isinstance(f, str) else f
    sd = d if si_d is None else si_d
    return conv, f"{op}{_fmt(v * k, sd)} {si_unit or unit}".strip()


def R(test, cs, sub=False, extra=False, note=""):
    c, s = cs if isinstance(cs, tuple) else (cs, "")
    return {"t": test, "c": c, "s": s, "sub": sub, "x": extra, "n": note}


def H(title):
    """Group heading row."""
    return {"h": title}


SHEET_REVISION = "NBME Laboratory Values, April 2026"


def E(test, conv, si="", sub=False, note=""):
    """Exam-sheet row: both columns verbatim from the official sheet."""
    return R(test, (conv, si), sub=sub, note=note)


SERUM = [
    H("General chemistry: electrolytes"),
    E("Sodium (Na⁺)", "136–146 mEq/L", "136–146 mmol/L"),
    E("Potassium (K⁺)", "3.5–5.0 mEq/L", "3.5–5.0 mmol/L"),
    E("Chloride (Cl⁻)", "95–105 mEq/L", "95–105 mmol/L"),
    E("Bicarbonate (HCO₃⁻)", "22–28 mEq/L", "22–28 mmol/L"),
    R("Anion gap", ("8–12 mEq/L", "8–12 mmol/L"), extra=True, note="Na⁺ − (Cl⁻ + HCO₃⁻); many modern labs report 3–11"),
    H("General chemistry"),
    E("Urea nitrogen (BUN)", "7–18 mg/dL", "2.5–6.4 mmol/L"),
    E("Creatinine", "0.6–1.2 mg/dL", "53–106 µmol/L"),
    E("Glucose, fasting", "70–100 mg/dL", "3.8–5.6 mmol/L"),
    E("Glucose, random (non-fasting)", "< 140 mg/dL", "< 7.77 mmol/L", sub=True),
    E("Calcium", "8.4–10.2 mg/dL", "2.1–2.6 mmol/L"),
    R("Calcium, ionized", rng(4.5, 5.3, "mg/dL", "ca_ion", "mmol/L", si_d=2), extra=True),
    E("Magnesium (Mg²⁺)", "1.5–2.0 mg/dL", "0.75–1.0 mmol/L"),
    E("Phosphorus (inorganic)", "3.0–4.5 mg/dL", "1.0–1.5 mmol/L"),
    H("Hepatic"),
    E("Alanine aminotransferase (ALT)", "10–40 U/L", "10–40 U/L"),
    E("Aspartate aminotransferase (AST)", "12–38 U/L", "12–38 U/L"),
    E("Alkaline phosphatase", "25–100 U/L", "25–100 U/L"),
    E("Bilirubin, total", "0.1–1.0 mg/dL", "2–17 µmol/L"),
    E("Bilirubin, direct", "0.0–0.3 mg/dL", "0–5 µmol/L", sub=True),
    E("Proteins, total", "6.0–7.8 g/dL", "60–78 g/L"),
    E("Albumin", "3.5–5.5 g/dL", "35–55 g/L", sub=True),
    E("Globulin", "2.3–3.5 g/dL", "23–35 g/L", sub=True),
    R("Ammonia", rng(15, 45, "µg/dL", "ammonia", "µmol/L", d=0), extra=True),
    H("Other, serum"),
    E("Amylase", "25–125 U/L", "25–125 U/L"),
    E("Lipase", "13–60 U/L", "13–60 U/L"),
    E("Creatinine clearance, male", "97–137 mL/min", "97–137 mL/min"),
    E("Creatinine clearance, female", "88–128 mL/min", "88–128 mL/min", sub=True),
    E("Creatine kinase, male", "25–90 U/L", "25–90 U/L"),
    E("Creatine kinase, female", "10–70 U/L", "10–70 U/L", sub=True),
    E("Lactate dehydrogenase", "45–200 U/L", "45–200 U/L"),
    E("Osmolality", "275–295 mOsmol/kg H₂O", "275–295 mOsmol/kg H₂O"),
    E("Troponin I", "≤ 0.04 ng/mL", "≤ 0.04 µg/L"),
    E("Uric acid", "3.0–8.2 mg/dL", "0.18–0.48 mmol/L"),
    R("Lactate (venous)", ("0.5–2.2 mmol/L", "0.5–2.2 mmol/L"), extra=True, note="Sepsis: > 2 mmol/L abnormal; ≥ 4 suggests hypoperfusion"),
    R("C-reactive protein", lim("< ", 1.0, "mg/dL", 10, "mg/L", si_d=0), extra=True),
    R("Ceruloplasmin", rng(20, 35, "mg/dL", "mgdl_gl", "g/L", d=0, si_d=2), extra=True),
    R("Haptoglobin", rng(30, 200, "mg/dL", "mgdl_gl", "g/L", d=0, si_d=1), extra=True, note="Low in hemolysis"),
    R("Troponin (high-sensitivity)", ("< assay 99th percentile", "e.g. hs-cTnT < 14 ng/L"), extra=True, note="Assay-specific; a rise/fall pattern defines acute MI"),
    R("BNP", lim("< ", 100, "pg/mL", 1, "ng/L", d=0), extra=True),
    R("NT-proBNP (age < 75)", lim("< ", 125, "pg/mL", 1, "ng/L", d=0), extra=True),
    R("Procalcitonin", lim("< ", 0.1, "ng/mL", 1, "µg/L", d=2), extra=True),
    H("Lipids"),
    E("Cholesterol, total — normal", "< 200 mg/dL", "< 5.2 mmol/L"),
    E("Cholesterol, total — high", "> 240 mg/dL", "> 6.2 mmol/L", sub=True),
    E("HDL cholesterol", "40–60 mg/dL", "1.0–1.6 mmol/L"),
    E("LDL cholesterol", "< 160 mg/dL", "< 4.2 mmol/L"),
    E("Triglycerides — normal", "< 150 mg/dL", "< 1.70 mmol/L"),
    E("Triglycerides — borderline", "151–199 mg/dL", "1.71–2.25 mmol/L", sub=True),
    H("Iron studies"),
    E("Ferritin, male", "20–250 ng/mL", "20–250 µg/L"),
    E("Ferritin, female", "10–120 ng/mL", "10–120 µg/L", sub=True),
    E("Iron, male", "65–175 µg/dL", "11.6–31.3 µmol/L"),
    E("Iron, female", "50–170 µg/dL", "9.0–30.4 µmol/L", sub=True),
    E("Total iron-binding capacity", "250–400 µg/dL", "44.8–71.6 µmol/L"),
    E("Transferrin", "200–360 mg/dL", "2.0–3.6 g/L"),
    R("Vitamin B₁₂", rng(200, 900, "pg/mL", "b12", "pmol/L", d=0), extra=True),
    R("Folate (serum)", lim("> ", 4, "ng/mL", "folate", "nmol/L", d=0), extra=True),
    R("Methylmalonic acid", lim("< ", 0.4, "µmol/L", 1, "µmol/L"), extra=True, note="↑ in B₁₂ (not folate) deficiency"),
    R("Homocysteine", rng(5, 15, "µmol/L", 1, d=0), extra=True, note="↑ in both B₁₂ and folate deficiency"),
    H("Endocrine"),
    E("Follicle-stimulating hormone, male", "4–25 mIU/mL", "4–25 IU/L"),
    E("FSH, female premenopause", "4–30 mIU/mL", "4–30 IU/L", sub=True),
    E("FSH, female midcycle peak", "10–90 mIU/mL", "10–90 IU/L", sub=True),
    E("FSH, female postmenopause", "40–250 mIU/mL", "40–250 IU/L", sub=True),
    E("Luteinizing hormone, male", "6–23 mIU/mL", "6–23 IU/L"),
    E("LH, female follicular phase", "5–30 mIU/mL", "5–30 IU/L", sub=True),
    E("LH, female midcycle", "75–150 mIU/mL", "75–150 IU/L", sub=True),
    E("LH, female postmenopause", "30–200 mIU/mL", "30–200 IU/L", sub=True),
    E("Growth hormone (arginine stimulation), fasting", "< 5 ng/mL", "< 5 µg/L"),
    E("Growth hormone, provocative stimuli", "> 7 ng/mL", "> 7 µg/L", sub=True),
    E("Prolactin (hPRL), male", "< 17 ng/mL", "< 17 µg/L"),
    E("Prolactin (hPRL), female", "< 25 ng/mL", "< 25 µg/L", sub=True),
    E("Cortisol, 0800 h", "5–23 µg/dL", "138–635 nmol/L"),
    E("Cortisol, 1600 h", "3–15 µg/dL", "82–413 nmol/L", sub=True),
    E("Cortisol, 2000 h", "< 50% of 0800 h", "Fraction of 0800 h: < 0.50", sub=True),
    E("TSH", "0.4–4.0 µU/mL", "0.4–4.0 mIU/L"),
    E("Triiodothyronine (T₃) (RIA)", "100–200 ng/dL", "1.5–3.1 nmol/L"),
    E("Triiodothyronine (T₃) resin uptake", "25%–35%", "0.25–0.35"),
    E("Thyroxine (T₄)", "5–12 µg/dL", "64–155 nmol/L"),
    E("Free T₄", "0.9–1.7 ng/dL", "12.0–21.9 pmol/L"),
    E("Thyroidal iodine (¹²³I) uptake", "8%–30% of administered dose/24 h", "0.08–0.30/24 h"),
    E("Intact PTH", "10–60 pg/mL", "10–60 ng/L"),
    E("17-Hydroxycorticosteroids, male", "3.0–10.0 mg/24 h", "8.2–27.6 µmol/24 h"),
    E("17-Hydroxycorticosteroids, female", "2.0–8.0 mg/24 h", "5.5–22.0 µmol/24 h", sub=True),
    E("17-Ketosteroids, total, male", "8–20 mg/24 h", "28–70 µmol/24 h"),
    E("17-Ketosteroids, total, female", "6–15 mg/24 h", "21–52 µmol/24 h", sub=True),
    R("ACTH (0800 h)", rng(10, 60, "pg/mL", 0.2202, "pmol/L", d=0, si_d=1), extra=True),
    R("Testosterone, total, adult male", rng(300, 1000, "ng/dL", "testo", "nmol/L", d=0, si_d=1), extra=True),
    R("25-hydroxyvitamin D", rng(20, 50, "ng/mL", "vitd", "nmol/L", d=0, si_d=0), extra=True, note="< 20 ng/mL = deficiency"),
    R("hCG (quantitative)", lim("< ", 5, "mIU/mL", 1, "IU/L", d=0), extra=True, note="Non-pregnant"),
    H("Immunoglobulins"),
    E("IgA", "76–390 mg/dL", "0.76–3.90 g/L"),
    E("IgE", "0–380 IU/mL", "0–380 kIU/L"),
    E("IgG", "650–1500 mg/dL", "6.5–15.0 g/L"),
    E("IgM", "50–300 mg/dL", "0.5–3.0 g/L"),
]

BLOOD = [
    H("Gases, arterial blood (room air)"),
    E("PO₂", "75–105 mm Hg", "10.0–14.0 kPa"),
    E("PCO₂", "33–45 mm Hg", "4.4–5.9 kPa"),
    E("pH", "7.35–7.45", "[H⁺] 36–44 nmol/L"),
    H("Complete blood count"),
    E("Hematocrit, male", "41%–53%", "0.41–0.53"),
    E("Hematocrit, female", "36%–46%", "0.36–0.46", sub=True),
    E("Hemoglobin, male", "13.5–17.5 g/dL", "135–175 g/L"),
    E("Hemoglobin, female", "12.0–16.0 g/dL", "120–160 g/L", sub=True),
    E("Mean corpuscular hemoglobin (MCH)", "25–35 pg/cell", "0.39–0.54 fmol/cell"),
    E("Mean corpuscular hemoglobin concentration (MCHC)", "31%–36% Hb/cell", "4.8–5.6 mmol Hb/L"),
    E("Mean corpuscular volume (MCV)", "80–100 µm³", "80–100 fL"),
    R("Red cell distribution width (RDW)", ("11.5%–14.5%", "0.115–0.145"), extra=True),
    E("Plasma volume, male", "25–43 mL/kg", "0.025–0.043 L/kg"),
    E("Plasma volume, female", "28–45 mL/kg", "0.028–0.045 L/kg", sub=True),
    E("Red cell volume, male", "20–36 mL/kg", "0.020–0.036 L/kg"),
    E("Red cell volume, female", "19–31 mL/kg", "0.019–0.031 L/kg", sub=True),
    E("Leukocyte count (WBC)", "4,500–11,000/mm³", "4.5–11.0 × 10⁹/L"),
    E("Neutrophils, segmented", "54%–62%", "0.54–0.62", sub=True),
    E("Neutrophils, bands", "3%–5%", "0.03–0.05", sub=True),
    E("Lymphocytes", "25%–33%", "0.25–0.33", sub=True),
    E("Monocytes", "3%–7%", "0.03–0.07", sub=True),
    E("Eosinophils", "1%–3%", "0.01–0.03", sub=True),
    E("Basophils", "0%–0.75%", "0.00–0.0075", sub=True),
    E("Platelet count", "150,000–400,000/mm³", "150–400 × 10⁹/L"),
    H("Coagulation"),
    E("Partial thromboplastin time (PTT/aPTT) (activated)", "25–40 seconds", "25–40 seconds"),
    E("Prothrombin time (PT)", "11–15 seconds", "11–15 seconds"),
    E("D-dimer", "≤ 250 ng/mL", "≤ 1.4 nmol/L"),
    R("INR", ("0.8–1.2", "0.8–1.2"), extra=True, note="Warfarin target usually 2–3"),
    R("Fibrinogen", rng(200, 400, "mg/dL", "mgdl_gl", "g/L", d=0, si_d=1), extra=True),
    R("Bleeding time (template)", ("2–7 minutes", "2–7 minutes"), extra=True, note="Removed from the current NBME sheet"),
    R("Thrombin time", ("< 2 seconds deviation from control", "< 2 seconds deviation from control"), extra=True,
      note="Removed from the current NBME sheet"),
    H("Other, hematologic"),
    E("Reticulocyte count", "0.5%–1.5%", "0.005–0.015"),
    E("Erythrocyte count (RBC), male", "4.3–5.9 million/mm³", "4.3–5.9 × 10¹²/L"),
    E("Erythrocyte count (RBC), female", "3.5–5.5 million/mm³", "3.5–5.5 × 10¹²/L", sub=True),
    E("Erythrocyte sedimentation rate (Westergren), male", "0–15 mm/h", "0–15 mm/h"),
    E("Erythrocyte sedimentation rate (Westergren), female", "0–20 mm/h", "0–20 mm/h", sub=True),
    E("CD4⁺ T-lymphocyte count", "≥ 500/mm³", "≥ 0.5 × 10⁹/L"),
    H("Endocrine"),
    E("Hemoglobin A1c", "≤ 6%", "≤ 42 mmol/mol"),
]

CSF = [
    H("Cerebrospinal fluid"),
    E("Cell count", "0–5/mm³", "0–5 × 10⁶/L"),
    E("Chloride", "118–132 mEq/L", "118–132 mmol/L"),
    E("Gamma globulin", "3%–12% total proteins", "0.03–0.12"),
    E("Glucose", "40–70 mg/dL", "2.2–3.9 mmol/L"),
    E("Pressure", "70–180 mm H₂O", "70–180 mm H₂O"),
    E("Proteins, total", "< 40 mg/dL", "< 0.40 g/L"),
    H("Sweat"),
    R("Chloride", rng(0, 35, "mmol/L", 1, d=0), extra=True, note="≥ 60 mmol/L consistent with cystic fibrosis"),
]

URINE = [
    H("Urine"),
    E("Calcium", "100–300 mg/24 h", "2.5–7.5 mmol/24 h"),
    E("Osmolality", "50–1200 mOsmol/kg H₂O", "50–1200 mOsmol/kg H₂O"),
    E("Oxalate", "8–40 µg/mL", "90–445 µmol/L"),
    E("Proteins, total", "< 150 mg/24 h", "< 0.15 g/24 h"),
    R("Fractional excretion of Na⁺ (FENa)", ("< 1% prerenal; > 2% intrinsic (ATN)", ""), extra=True),
    R("Albumin-to-creatinine ratio", lim("< ", 30, "mg/g", 0.113, "mg/mmol", d=0, si_d=1), extra=True),
    H("Body mass index (BMI)"),
    E("Adult", "19–25 kg/m²"),
    R("Overweight / obese", ("25–29.9 / ≥ 30 kg/m²", "25–29.9 / ≥ 30 kg/m²"), sub=True, extra=True),
]

# Quick formulas: clearly separate from lab values (never on the exam sheet).
FORMULAS = [
    H("Acid–base"),
    ("Anion gap", "Na⁺ − (Cl⁻ + HCO₃⁻)", "Normal ≈ 8–12 (lab-dependent; ↓ albumin lowers it ≈ 2.5 per 1 g/dL)"),
    ("Winter formula (metabolic acidosis)", "Expected PCO₂ = 1.5 × HCO₃⁻ + 8 ± 2", "Higher PCO₂ → concomitant respiratory acidosis"),
    ("Metabolic alkalosis compensation", "Expected PCO₂ ≈ 0.7 × HCO₃⁻ + 21 ± 2", ""),
    ("Respiratory acidosis", "HCO₃⁻ ↑ 1 (acute) or ↑ 3.5 (chronic) per 10 mm Hg ↑ PCO₂", ""),
    ("Respiratory alkalosis", "HCO₃⁻ ↓ 2 (acute) or ↓ 4–5 (chronic) per 10 mm Hg ↓ PCO₂", ""),
    ("Delta–delta", "ΔAG ÷ ΔHCO₃⁻ = (AG − 12) ÷ (24 − HCO₃⁻)", "< 1 add'l non-AG acidosis; > 2 add'l metabolic alkalosis"),
    ("Serum osmolality (calculated)", "2 × Na⁺ + glucose/18 + BUN/2.8", "Osmolal gap (measured − calculated) > 10 → toxic alcohol etc."),
    H("Electrolytes & renal"),
    ("Corrected calcium", "Ca + 0.8 × (4.0 − albumin)", "mg/dL; albumin in g/dL"),
    ("Corrected sodium (hyperglycemia)", "Na⁺ + 1.6 × (glucose − 100)/100", "Some use 2.4 per 100 mg/dL"),
    ("Free water deficit", "TBW × (Na⁺/140 − 1)", "TBW = 0.6 × kg (men), 0.5 × kg (women); less in elderly"),
    ("FENa", "(U_Na × P_Cr) ÷ (P_Na × U_Cr) × 100", "< 1% prerenal, > 2% ATN; FEurea < 35% prerenal if on diuretics"),
    ("Clearance", "C = (U × V) ÷ P", ""),
    ("Filtration fraction", "GFR ÷ RPF", "Normal ≈ 20%"),
    ("Renal blood flow", "RPF ÷ (1 − Hct)", "Effective RPF ≈ PAH clearance"),
    ("Cockcroft–Gault", "CrCl = (140 − age) × kg ÷ (72 × S_Cr)", "× 0.85 for women"),
    H("Cardiopulmonary"),
    ("Mean arterial pressure", "DBP + (SBP − DBP) ÷ 3", "MAP = CO × TPR"),
    ("Cardiac output (Fick)", "VO₂ ÷ (CaO₂ − CvO₂)", "CO = SV × HR"),
    ("Ejection fraction", "SV ÷ EDV = (EDV − ESV) ÷ EDV", "Normal ≥ 55%"),
    ("O₂ content", "CaO₂ = 1.34 × Hb × SaO₂ + 0.003 × PaO₂", "mL O₂/dL"),
    ("Alveolar gas equation", "PAO₂ = FiO₂ × (760 − 47) − PaCO₂ ÷ 0.8", "Room air ≈ 150 − PaCO₂/0.8"),
    ("A–a gradient", "PAO₂ − PaO₂", "Normal ≈ age/4 + 4 (≤ 10–15 in young adults)"),
    ("Physiologic dead space", "V_D = V_T × (PaCO₂ − PECO₂) ÷ PaCO₂", ""),
    ("Poiseuille / resistance", "R = 8ηl ÷ πr⁴", "Halving radius ↑ resistance 16×"),
    H("Pharmacology"),
    ("Volume of distribution", "Vd = amount of drug ÷ plasma concentration", ""),
    ("Half-life", "t½ = 0.7 × Vd ÷ CL", "Steady state ≈ 4–5 half-lives"),
    ("Loading dose", "Cp × Vd ÷ F", ""),
    ("Maintenance dose", "Cp × CL × τ ÷ F", "τ = dosing interval"),
    ("Therapeutic index", "TD₅₀ ÷ ED₅₀", "LD₅₀ ÷ ED₅₀ in animals"),
    H("Biostatistics"),
    ("Sensitivity", "TP ÷ (TP + FN)", "SN-N-OUT"),
    ("Specificity", "TN ÷ (TN + FP)", "SP-P-IN"),
    ("PPV / NPV", "TP ÷ (TP + FP)  /  TN ÷ (TN + FN)", "↑ prevalence → ↑ PPV, ↓ NPV"),
    ("Likelihood ratios", "LR⁺ = sens ÷ (1 − spec);  LR⁻ = (1 − sens) ÷ spec", ""),
    ("Relative risk", "[a/(a+b)] ÷ [c/(c+d)]", "Cohort studies"),
    ("Odds ratio", "(a × d) ÷ (b × c)", "Case–control studies"),
    ("Attributable risk / ARR", "Risk(exposed) − Risk(unexposed)", "RRR = ARR ÷ control risk"),
    ("NNT / NNH", "1 ÷ ARR   /   1 ÷ AR", "Round NNT up"),
    ("Incidence / prevalence", "New cases ÷ at-risk pop. / All cases ÷ total pop.", "Prevalence ≈ incidence × duration"),
    ("BMI", "kg ÷ m²", ""),
]

SECTIONS = [
    {"id": "serum", "name": "Serum", "rows": SERUM},
    {"id": "csf", "name": "Cerebrospinal", "rows": CSF},
    {"id": "blood", "name": "Blood", "rows": BLOOD},
    {"id": "urine", "name": "Urine & BMI", "rows": URINE},
]


def dataset() -> dict:
    formulas = []
    for f in FORMULAS:
        formulas.append(f if isinstance(f, dict) else {"t": f[0], "f": f[1], "n": f[2]})
    return {
        "sections": SECTIONS,
        "formulas": formulas,
        "official_url": "https://www.nbme.org/laboratory-values",
        "revision": SHEET_REVISION,
    }
