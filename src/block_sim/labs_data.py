"""Reference values shown in the Lab Values panel.

Two kinds of rows:

* Exam-table rows (``x`` False): the adult reference ranges conventionally printed on the
  laboratory-values sheet that USMLE-style exams provide. Students are expected to judge
  "normal vs abnormal" against *these* numbers on test day, which is why they are the default.
* Extra rows (``x`` True): common clinical references that are NOT on the exam sheet
  (INR, BNP, lactate, B12, ...). They are badged "extra" in the panel so they are never
  mistaken for exam-provided values.

Every SI value is **computed** from the conventional value with the documented factor in
``FACTORS`` (see tests/test_labs.py), so the two columns can never disagree with each other.

Always confirm against the official table before your exam: https://www.nbme.org/laboratory-values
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


SERUM = [
    H("Chemistry"),
    R("Alanine aminotransferase (ALT)", rng(10, 40, "U/L", 1, d=0)),
    R("Aspartate aminotransferase (AST)", rng(12, 38, "U/L", 1, d=0)),
    R("Alkaline phosphatase", rng(25, 100, "U/L", 1, d=0)),
    R("Amylase", rng(25, 125, "U/L", 1, d=0)),
    R("Bilirubin, total", rng(0.1, 1.0, "mg/dL", "bili", "µmol/L", si_d=0)),
    R("Bilirubin, direct (conjugated)", rng(0.0, 0.3, "mg/dL", "bili", "µmol/L", si_d=0), sub=True),
    R("Calcium, total", rng(8.4, 10.2, "mg/dL", "ca", "mmol/L", si_d=2)),
    R("Calcium, ionized", rng(4.5, 5.3, "mg/dL", "ca_ion", "mmol/L", si_d=2), extra=True),
    R("Cortisol, 0800 h", rng(5, 23, "µg/dL", "cortisol", "nmol/L", d=0)),
    R("Cortisol, 1600 h", rng(3, 15, "µg/dL", "cortisol", "nmol/L", d=0), sub=True),
    R("Cortisol, 2000 h", ("≤ 50% of 0800 h value", "≤ 0.50 × 0800 h value"), sub=True),
    R("Creatine kinase, male", rng(25, 90, "U/L", 1, d=0)),
    R("Creatine kinase, female", rng(10, 70, "U/L", 1, d=0), sub=True),
    R("Creatinine", rng(0.6, 1.2, "mg/dL", "creat", "µmol/L", si_d=0)),
    R("Urea nitrogen (BUN)", rng(7, 18, "mg/dL", "bun", "mmol/L urea", d=0, si_d=1)),
    R("Uric acid", rng(3.0, 8.2, "mg/dL", "urate", "mmol/L", si_d=2)),
    R("Glucose, fasting", rng(70, 100, "mg/dL", "glu", "mmol/L", d=0, si_d=1)),
    R("Glucose, random (non-fasting)", lim("< ", 140, "mg/dL", "glu", "mmol/L", d=0, si_d=1), sub=True),
    R("Lactate dehydrogenase (LDH)", rng(45, 200, "U/L", 1, d=0)),
    R("Lipase", rng(10, 140, "U/L", 1, d=0)),
    R("Osmolality", rng(275, 295, "mOsm/kg H₂O", 1, "mmol/kg H₂O", d=0)),
    R("Ammonia", rng(15, 45, "µg/dL", "ammonia", "µmol/L", d=0), extra=True),
    R("Lactate (venous)", ("0.5–2.2 mmol/L", "0.5–2.2 mmol/L"), extra=True, note="Sepsis: > 2 mmol/L abnormal; ≥ 4 suggests hypoperfusion"),
    H("Electrolytes"),
    R("Sodium (Na⁺)", rng(136, 146, "mEq/L", 1, "mmol/L", d=0)),
    R("Potassium (K⁺)", rng(3.5, 5.0, "mEq/L", 1, "mmol/L")),
    R("Chloride (Cl⁻)", rng(95, 105, "mEq/L", 1, "mmol/L", d=0)),
    R("Bicarbonate (HCO₃⁻)", rng(22, 28, "mEq/L", 1, "mmol/L", d=0)),
    R("Magnesium (Mg²⁺)", rng(1.5, 2.0, "mg/dL", "mg", "mmol/L", si_d=2)),
    R("Phosphorus (inorganic)", rng(3.0, 4.5, "mg/dL", "phos", "mmol/L", si_d=2)),
    R("Anion gap", ("8–12 mEq/L", "8–12 mmol/L"), extra=True, note="Na⁺ − (Cl⁻ + HCO₃⁻); many modern labs report 3–11"),
    H("Proteins"),
    R("Protein, total", rng(6.0, 7.8, "g/dL", "gdl_gl", "g/L", si_d=0)),
    R("Albumin", rng(3.5, 5.5, "g/dL", "gdl_gl", "g/L", si_d=0), sub=True),
    R("Globulin", rng(2.3, 3.5, "g/dL", "gdl_gl", "g/L", si_d=0), sub=True),
    R("Immunoglobulin A (IgA)", rng(76, 390, "mg/dL", "mgdl_gl", "g/L", d=0, si_d=2)),
    R("Immunoglobulin E (IgE)", rng(0, 380, "IU/mL", 1, "kIU/L", d=0)),
    R("Immunoglobulin G (IgG)", rng(650, 1500, "mg/dL", "mgdl_gl", "g/L", d=0, si_d=1)),
    R("Immunoglobulin M (IgM)", rng(50, 300, "mg/dL", "mgdl_gl", "g/L", d=0, si_d=1)),
    R("C-reactive protein", lim("< ", 1.0, "mg/dL", 10, "mg/L", si_d=0), extra=True),
    R("Ceruloplasmin", rng(20, 35, "mg/dL", "mgdl_gl", "g/L", d=0, si_d=2), extra=True),
    R("Haptoglobin", rng(30, 200, "mg/dL", "mgdl_gl", "g/L", d=0, si_d=1), extra=True, note="Low in hemolysis"),
    R("Troponin (high-sensitivity)", ("< assay 99th percentile", "e.g. hs-cTnT < 14 ng/L"), extra=True, note="Assay-specific; a rise/fall pattern defines acute MI"),
    R("BNP", lim("< ", 100, "pg/mL", 1, "ng/L", d=0), extra=True),
    R("NT-proBNP (age < 75)", lim("< ", 125, "pg/mL", 1, "ng/L", d=0), extra=True),
    R("Procalcitonin", lim("< ", 0.1, "ng/mL", 1, "µg/L", d=2), extra=True),
    H("Iron studies"),
    R("Iron, male", rng(65, 175, "µg/dL", "iron", "µmol/L", d=0, si_d=1)),
    R("Iron, female", rng(50, 170, "µg/dL", "iron", "µmol/L", d=0, si_d=1), sub=True),
    R("Total iron-binding capacity (TIBC)", rng(250, 400, "µg/dL", "iron", "µmol/L", d=0, si_d=1)),
    R("Transferrin", rng(200, 360, "mg/dL", "mgdl_gl", "g/L", d=0, si_d=1)),
    R("Ferritin, male", rng(20, 250, "ng/mL", 1, "µg/L", d=0)),
    R("Ferritin, female", rng(10, 120, "ng/mL", 1, "µg/L", d=0), sub=True),
    R("Vitamin B₁₂", rng(200, 900, "pg/mL", "b12", "pmol/L", d=0), extra=True),
    R("Folate (serum)", lim("> ", 4, "ng/mL", "folate", "nmol/L", d=0), extra=True),
    R("Methylmalonic acid", lim("< ", 0.4, "µmol/L", 1, "µmol/L"), extra=True, note="↑ in B₁₂ (not folate) deficiency"),
    R("Homocysteine", rng(5, 15, "µmol/L", 1, d=0), extra=True, note="↑ in both B₁₂ and folate deficiency"),
    H("Lipids"),
    R("Cholesterol, total — normal", lim("< ", 200, "mg/dL", "chol", "mmol/L", d=0, si_d=1)),
    R("Cholesterol, total — high", lim("> ", 240, "mg/dL", "chol", "mmol/L", d=0, si_d=1), sub=True),
    R("HDL cholesterol", rng(40, 60, "mg/dL", "chol", "mmol/L", d=0, si_d=1)),
    R("LDL cholesterol", lim("< ", 160, "mg/dL", "chol", "mmol/L", d=0, si_d=1)),
    R("Triglycerides — normal", lim("< ", 150, "mg/dL", "tg", "mmol/L", d=0, si_d=2)),
    R("Triglycerides — borderline", rng(151, 199, "mg/dL", "tg", "mmol/L", d=0, si_d=2), sub=True),
    H("Endocrine"),
    R("Thyroid-stimulating hormone (TSH)", rng(0.4, 4.0, "µU/mL", 1, "mU/L")),
    R("Thyroxine (T₄), total", rng(5, 12, "µg/dL", "t4", "nmol/L", d=0)),
    R("Free T₄", rng(0.9, 1.7, "ng/dL", "ft4", "pmol/L", si_d=1)),
    R("Triiodothyronine (T₃), total (RIA)", rng(100, 200, "ng/dL", "t3", "nmol/L", d=0, si_d=2)),
    R("T₃ resin uptake", ("25%–35%", "0.25–0.35")),
    R("Radioactive iodine (¹²³I) uptake, 24 h", ("8%–30% of dose", "0.08–0.30")),
    R("Parathyroid hormone (PTH), intact", rng(10, 65, "pg/mL", 1, "ng/L", d=0)),
    R("Prolactin, male", lim("< ", 17, "ng/mL", 1, "µg/L", d=0)),
    R("Prolactin, female", lim("< ", 25, "ng/mL", 1, "µg/L", d=0), sub=True),
    R("Growth hormone, fasting", lim("< ", 5, "ng/mL", 1, "µg/L", d=0)),
    R("Growth hormone, provocative stimuli", lim("> ", 7, "ng/mL", 1, "µg/L", d=0), sub=True),
    R("FSH, male", rng(4, 25, "mIU/mL", 1, "U/L", d=0)),
    R("FSH, female premenopausal", rng(4, 30, "mIU/mL", 1, "U/L", d=0), sub=True),
    R("FSH, female midcycle peak", rng(10, 90, "mIU/mL", 1, "U/L", d=0), sub=True),
    R("FSH, female postmenopausal", rng(40, 250, "mIU/mL", 1, "U/L", d=0), sub=True),
    R("LH, male", rng(6, 23, "mIU/mL", 1, "U/L", d=0)),
    R("LH, female follicular phase", rng(5, 30, "mIU/mL", 1, "U/L", d=0), sub=True),
    R("LH, female midcycle", rng(75, 150, "mIU/mL", 1, "U/L", d=0), sub=True),
    R("LH, female postmenopausal", rng(30, 200, "mIU/mL", 1, "U/L", d=0), sub=True),
    R("ACTH (0800 h)", rng(10, 60, "pg/mL", 0.2202, "pmol/L", d=0, si_d=1), extra=True),
    R("Testosterone, total, adult male", rng(300, 1000, "ng/dL", "testo", "nmol/L", d=0, si_d=1), extra=True),
    R("25-hydroxyvitamin D", rng(20, 50, "ng/mL", "vitd", "nmol/L", d=0, si_d=0), extra=True, note="< 20 ng/mL = deficiency"),
    R("hCG (quantitative)", lim("< ", 5, "mIU/mL", 1, "IU/L", d=0), extra=True, note="Non-pregnant"),
    H("Arterial blood gases (room air)"),
    R("pH", ("7.35–7.45", "[H⁺] 36–44 nmol/L")),
    R("PCO₂", rng(33, 45, "mm Hg", "mmhg_kpa", "kPa", d=0, si_d=1)),
    R("PO₂", rng(75, 105, "mm Hg", "mmhg_kpa", "kPa", d=0, si_d=1)),
]

BLOOD = [
    H("Complete blood count"),
    R("Hemoglobin, male", rng(13.5, 17.5, "g/dL", "gdl_gl", "g/L", si_d=0)),
    R("Hemoglobin, female", rng(12.0, 16.0, "g/dL", "gdl_gl", "g/L", si_d=0), sub=True),
    R("Hematocrit, male", ("41%–53%", "0.41–0.53")),
    R("Hematocrit, female", ("36%–46%", "0.36–0.46"), sub=True),
    R("Erythrocyte count, male", rng(4.3, 5.9, "million/mm³", 1, "× 10¹²/L")),
    R("Erythrocyte count, female", rng(3.5, 5.5, "million/mm³", 1, "× 10¹²/L"), sub=True),
    R("Mean corpuscular volume (MCV)", rng(80, 100, "µm³", 1, "fL", d=0)),
    R("Mean corpuscular hemoglobin (MCH)", rng(25, 35, "pg/cell", 1, "pg/cell", d=0)),
    R("Mean corpuscular Hb concentration (MCHC)", ("31%–36% Hb/cell", "310–360 g/L")),
    R("Red cell distribution width (RDW)", ("11.5%–14.5%", "0.115–0.145"), extra=True),
    R("Reticulocyte count", ("0.5%–1.5%", "0.005–0.015")),
    R("Platelet count", ("150,000–400,000/mm³", "150–400 × 10⁹/L")),
    R("Hemoglobin A1c", ("≤ 6%", "≤ 42 mmol/mol")),
    H("Leukocytes"),
    R("Leukocyte count", ("4,500–11,000/mm³", "4.5–11.0 × 10⁹/L")),
    R("Neutrophils, segmented", ("54%–62%", "0.54–0.62"), sub=True),
    R("Neutrophils, bands", ("3%–5%", "0.03–0.05"), sub=True),
    R("Eosinophils", ("1%–3%", "0.01–0.03"), sub=True),
    R("Basophils", ("0%–0.75%", "0–0.0075"), sub=True),
    R("Lymphocytes", ("25%–33%", "0.25–0.33"), sub=True),
    R("Monocytes", ("3%–7%", "0.03–0.07"), sub=True),
    R("CD4⁺ T-lymphocyte count", ("≥ 500/mm³", "≥ 0.5 × 10⁹/L")),
    H("Coagulation"),
    R("Bleeding time (template)", ("2–7 minutes", "2–7 minutes")),
    R("Prothrombin time (PT)", ("11–15 seconds", "11–15 seconds")),
    R("INR", ("0.8–1.2", "0.8–1.2"), extra=True, note="Warfarin target usually 2–3"),
    R("Partial thromboplastin time (aPTT)", ("25–40 seconds", "25–40 seconds")),
    R("Thrombin time", ("< 2 seconds deviation from control", "< 2 seconds deviation from control")),
    R("Fibrinogen", rng(200, 400, "mg/dL", "mgdl_gl", "g/L", d=0, si_d=1), extra=True),
    R("D-dimer", lim("< ", 0.5, "µg/mL FEU", 1000, "µg/L FEU", si_d=0), extra=True, note="Age-adjusted cutoff > 50 y: age × 10 µg/L"),
    H("Other"),
    R("Erythrocyte sedimentation rate (Westergren), male", rng(0, 15, "mm/h", 1, d=0)),
    R("Erythrocyte sedimentation rate (Westergren), female", rng(0, 20, "mm/h", 1, d=0), sub=True),
    R("Plasma volume, male", rng(25, 43, "mL/kg", 1, d=0)),
    R("Plasma volume, female", rng(28, 45, "mL/kg", 1, d=0), sub=True),
    R("Red cell volume, male", rng(20, 36, "mL/kg", 1, d=0)),
    R("Red cell volume, female", rng(19, 31, "mL/kg", 1, d=0), sub=True),
]

CSF = [
    H("Cerebrospinal fluid"),
    R("Cell count", ("0–5/mm³", "0–5 × 10⁶/L")),
    R("Chloride", rng(118, 132, "mEq/L", 1, "mmol/L", d=0)),
    R("Gamma globulin", ("3%–12% of total proteins", "0.03–0.12")),
    R("Glucose", rng(40, 70, "mg/dL", "glu", "mmol/L", d=0, si_d=1), note="≈ 60% of serum glucose"),
    R("Pressure (opening)", rng(70, 180, "mm H₂O", 1, "mm H₂O", d=0)),
    R("Proteins, total", lim("< ", 40, "mg/dL", 0.01, "g/L", d=0, si_d=2)),
    H("Sweat"),
    R("Chloride", rng(0, 35, "mmol/L", 1, d=0), note="≥ 60 mmol/L consistent with cystic fibrosis"),
]

URINE = [
    H("Urine"),
    R("Calcium", rng(100, 300, "mg/24 h", "uca_24", "mmol/24 h", d=0, si_d=1)),
    R("Creatinine clearance, male", rng(97, 137, "mL/min", 1, d=0)),
    R("Creatinine clearance, female", rng(88, 128, "mL/min", 1, d=0), sub=True),
    R("Osmolality", rng(50, 1200, "mOsm/kg H₂O", 1, "mmol/kg H₂O", d=0)),
    R("Oxalate", rng(8, 40, "µg/mL", 11.36, "µmol/L", d=0, si_d=0)),
    R("Proteins, total", lim("< ", 150, "mg/24 h", 0.001, "g/24 h", d=0, si_d=2)),
    R("17-Hydroxycorticosteroids, male", rng(3.0, 10.0, "mg/24 h", 2.759, "µmol/24 h", si_d=1)),
    R("17-Hydroxycorticosteroids, female", rng(2.0, 8.0, "mg/24 h", 2.759, "µmol/24 h", si_d=1), sub=True),
    R("17-Ketosteroids, total, male", rng(8, 20, "mg/24 h", 3.467, "µmol/24 h", d=0, si_d=0)),
    R("17-Ketosteroids, total, female", rng(6, 15, "mg/24 h", 3.467, "µmol/24 h", d=0, si_d=0), sub=True),
    R("Sodium", ("Varies with diet", "Varies with diet")),
    R("Potassium", ("Varies with diet", "Varies with diet")),
    R("Chloride", ("Varies with intake", "Varies with intake")),
    R("Uric acid", ("Varies with diet", "Varies with diet")),
    R("Fractional excretion of Na⁺ (FENa)", ("< 1% prerenal; > 2% intrinsic (ATN)", ""), extra=True),
    R("Albumin-to-creatinine ratio", lim("< ", 30, "mg/g", 0.113, "mg/mmol", d=0, si_d=1), extra=True),
    H("Body mass index (BMI)"),
    R("Adult", rng(19, 25, "kg/m²", 1, d=0)),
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
    }
