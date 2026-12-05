"""Original starter vignettes (written for this add-on) so Test mode works out of the box.

Each item: q (stem), c (choices), a (letter), e (explanation), o (objective), tags.
Content follows standard teaching for USMLE Step 1 / Step 2 CK; it is study material, not
clinical guidance.
"""

Q = [
    {
        "q": "A 62-year-old man is admitted with an acute inferior ST-elevation myocardial infarction and undergoes "
             "successful revascularization. On hospital day 4 he develops sudden severe dyspnea. Blood pressure is "
             "86/50 mm Hg and pulse is 118/min. There is a new holosystolic murmur at the apex radiating to the left "
             "axilla, and crackles are heard over both lung fields. Occlusion of which of the following arteries most "
             "likely caused this complication?",
        "c": ["Left anterior descending artery", "Left circumflex artery", "Left main coronary artery",
              "Right coronary artery", "First diagonal branch"],
        "a": "D",
        "e": "Acute mitral regurgitation 2–7 days after MI with flash pulmonary edema and hypotension indicates "
             "<b>papillary muscle rupture</b>. The <b>posteromedial papillary muscle</b> is most often affected because it "
             "has a single blood supply, the posterior descending artery, which arises from the <b>right coronary "
             "artery</b> in right-dominant circulation. The anterolateral muscle has a dual supply (LAD diagonals and "
             "left circumflex) and rarely ruptures. Inferior ST elevation also localizes to the RCA.",
        "o": "Papillary muscle rupture (day 2–7) most often involves the posteromedial muscle, supplied solely by the "
             "PDA (usually from the RCA).",
        "tags": "Cardiovascular Pathology",
    },
    {
        "q": "A 34-year-old man is brought to the emergency department because of confusion and vomiting several hours "
             "after drinking an unknown liquid from his garage. Serum sodium is 140 mEq/L, chloride 102 mEq/L and "
             "bicarbonate 8 mEq/L. Measured serum osmolality is 330 mOsm/kg H<sub>2</sub>O and calculated osmolality is "
             "290 mOsm/kg H<sub>2</sub>O. Urinalysis shows envelope-shaped crystals. The most appropriate antidote acts by "
             "which of the following mechanisms?",
        "c": ["Chelation of divalent cations", "Competitive inhibition of alcohol dehydrogenase",
              "Inhibition of aldehyde dehydrogenase", "Regeneration of hepatic glutathione",
              "Reactivation of acetylcholinesterase"],
        "a": "B",
        "e": "Anion gap = 140 − (102 + 8) = 30 with an osmolal gap of 40 and calcium oxalate (envelope) crystals indicates "
             "<b>ethylene glycol</b> poisoning. <b>Fomepizole</b> competitively inhibits alcohol dehydrogenase, preventing "
             "conversion to toxic glycolic and oxalic acids (ethanol works the same way). Disulfiram inhibits aldehyde "
             "dehydrogenase; N-acetylcysteine regenerates glutathione (acetaminophen); pralidoxime reactivates "
             "acetylcholinesterase (organophosphates).",
        "o": "High anion gap + high osmolal gap + oxalate crystals = ethylene glycol; treat with fomepizole "
             "(alcohol dehydrogenase inhibitor) ± hemodialysis.",
        "tags": "Renal Pharmacology",
    },
    {
        "q": "A 26-year-old woman has had fatigue and an urge to chew ice for 3 months. Her menstrual periods are heavy. "
             "Hemoglobin is 9.4 g/dL and mean corpuscular volume is 71 µm<sup>3</sup>. Which of the following sets of "
             "laboratory findings is most likely?",
        "c": ["Ferritin ↓, TIBC ↑, transferrin saturation ↓", "Ferritin ↑, TIBC ↓, transferrin saturation ↓",
              "Ferritin normal, TIBC normal, transferrin saturation normal", "Ferritin ↑, TIBC ↓, transferrin saturation ↑",
              "Ferritin ↓, TIBC ↓, transferrin saturation ↑"],
        "a": "A",
        "e": "Menorrhagia, pica (pagophagia) and microcytic anemia indicate <b>iron deficiency</b>: iron stores (ferritin) "
             "fall, the liver makes more transferrin (↑ TIBC), and transferrin saturation falls. Anemia of chronic "
             "disease shows ↑ ferritin with ↓ TIBC; hemochromatosis shows ↑ ferritin and ↑ saturation; thalassemia "
             "trait usually has normal iron studies.",
        "o": "Iron deficiency: ↓ ferritin, ↑ TIBC, ↓ % saturation; ferritin is the single most useful test.",
        "tags": "Hematology Pathology",
    },
    {
        "q": "An 18-year-old college freshman living in a dormitory has fever, headache and neck stiffness for 12 hours. "
             "Blood pressure is 84/46 mm Hg. A petechial and purpuric rash is present over the trunk and legs. Gram stain "
             "of cerebrospinal fluid shows gram-negative diplococci. Which of the following bacterial components is most "
             "responsible for his hypotension and rash?",
        "c": ["IgA protease", "Lipooligosaccharide", "Polysaccharide capsule", "Type IV pili", "Peptidoglycan teichoic acid"],
        "a": "B",
        "e": "<i>Neisseria meningitidis</i> sheds large amounts of <b>lipooligosaccharide (LOS)</b>, an endotoxin that "
             "triggers cytokine release, DIC and shock (Waterhouse–Friderichsen syndrome can follow). The capsule mediates "
             "evasion of phagocytosis and is the vaccine target; pili mediate attachment; IgA protease aids mucosal "
             "colonization. Teichoic acid is found only in gram-positive organisms.",
        "o": "Meningococcal sepsis and purpura are driven by LOS endotoxin; the capsule is the vaccine target.",
        "tags": "Microbiology Immunology",
    },
    {
        "q": "A 51-year-old woman has had two episodes of kidney stones in the past year. She also reports constipation and "
             "fatigue. Serum calcium is 11.6 mg/dL, phosphorus 2.2 mg/dL and intact parathyroid hormone 140 pg/mL. "
             "Which of the following is the most likely cause?",
        "c": ["Chronic kidney disease", "Parathyroid carcinoma", "Single parathyroid adenoma",
              "Squamous cell carcinoma of the lung", "Vitamin D intoxication"],
        "a": "C",
        "e": "Hypercalcemia with hypophosphatemia and an elevated (non-suppressed) PTH defines <b>primary "
             "hyperparathyroidism</b>, about 85% of which is due to a <b>single parathyroid adenoma</b>. CKD causes "
             "secondary hyperparathyroidism with low or normal calcium and high phosphate. Malignancy (PTHrP) and vitamin "
             "D excess cause hypercalcemia with a suppressed PTH. Carcinoma is rare and usually causes very high calcium.",
        "o": "↑ Ca²⁺, ↓ phosphate, ↑ PTH → primary hyperparathyroidism, most often a single adenoma.",
        "tags": "Endocrine Pathology",
    },
    {
        "q": "A 45-year-old woman with bipolar I disorder has been stable on lithium for 4 years. Two weeks after a new "
             "medication is started for hypertension, she develops coarse tremor, diarrhea, ataxia and confusion. "
             "Which of the following drugs was most likely started?",
        "c": ["Amlodipine", "Hydralazine", "Hydrochlorothiazide", "Metoprolol", "Spironolactone"],
        "a": "C",
        "e": "Her findings are consistent with <b>lithium toxicity</b>. <b>Thiazide diuretics</b> cause volume contraction, "
             "which increases proximal tubular reabsorption of sodium and lithium and raises lithium levels. ACE "
             "inhibitors, ARBs and NSAIDs do the same. Calcium-channel blockers, hydralazine and β-blockers do not "
             "meaningfully raise lithium levels.",
        "o": "Thiazides, ACE inhibitors/ARBs and NSAIDs reduce lithium clearance and can precipitate toxicity.",
        "tags": "Psychiatry Pharmacology",
    },
    {
        "q": "A 68-year-old right-handed man suddenly develops weakness of the right face and right arm. He understands "
             "speech and follows commands but speaks slowly in short, effortful phrases and cannot repeat a sentence. "
             "Sensation in the legs is normal and leg strength is preserved. Occlusion of which of the following "
             "arteries is most likely?",
        "c": ["Left anterior cerebral artery", "Left middle cerebral artery", "Left posterior cerebral artery",
              "Right middle cerebral artery", "Basilar artery"],
        "a": "B",
        "e": "Contralateral face and arm weakness (legs spared) with a nonfluent <b>Broca (expressive) aphasia</b> localizes "
             "to the dominant (left) frontal lobe, supplied by the superior division of the <b>left middle cerebral "
             "artery</b>. Anterior cerebral artery infarcts affect the contralateral leg more than the arm. Posterior "
             "cerebral artery infarcts cause contralateral homonymous hemianopia with macular sparing.",
        "o": "MCA stroke: contralateral face/arm > leg deficits; aphasia if the dominant hemisphere is involved.",
        "tags": "Neurology Anatomy",
    },
    {
        "q": "A 29-year-old woman who takes a combined oral contraceptive has sudden pleuritic chest pain and dyspnea. "
             "Pulse is 112/min and respirations are 24/min. Arterial blood gas on room air shows pH 7.48, PCO<sub>2</sub> "
             "31 mm Hg and PO<sub>2</sub> 68 mm Hg. Blood pressure is normal. She has no renal disease or contrast "
             "allergy. Which of the following is the most appropriate next step to establish the diagnosis?",
        "c": ["Chest radiograph only", "CT pulmonary angiography", "D-dimer measurement", "Pulmonary angiography by catheter",
              "Transthoracic echocardiography"],
        "a": "B",
        "e": "Estrogen use, tachycardia, pleuritic pain and hypoxemia with acute respiratory alkalosis (and an increased "
             "A–a gradient) make <b>pulmonary embolism</b> likely. With a high pretest probability, a negative "
             "D-dimer cannot safely exclude PE, so the test of choice in a stable patient is <b>CT pulmonary "
             "angiography</b>. D-dimer is useful only when pretest probability is low. Catheter angiography is "
             "invasive; echocardiography is reserved for unstable patients.",
        "o": "Likely PE + hemodynamically stable + no contraindication → CT pulmonary angiography.",
        "tags": "Pulmonary Medicine",
    },
    {
        "q": "In a study of a new screening test, 200 people are tested. Of the 100 people with the disease, 80 test "
             "positive. Of the 100 people without the disease, 10 test positive. What is the positive predictive value "
             "of the test in this study?",
        "c": ["80%", "82%", "89%", "90%", "92%"],
        "a": "C",
        "e": "Build the 2×2 table: TP = 80, FN = 20, FP = 10, TN = 90. <b>PPV = TP ÷ (TP + FP) = 80 ÷ 90 ≈ 89%</b>. "
             "Sensitivity = 80 ÷ 100 = 80%; specificity = 90 ÷ 100 = 90%; NPV = 90 ÷ 110 ≈ 82%. Note the distractors "
             "are the other cells of the same table.",
        "o": "PPV = TP ÷ all positive results; it rises with disease prevalence.",
        "tags": "Biostatistics",
    },
    {
        "q": "A 7-year-old boy has intellectual disability and hyperactivity. Examination shows a long, narrow face, "
             "prominent ears and joint hypermobility. His maternal uncle has similar features. Which of the following "
             "is the most likely underlying genetic mechanism?",
        "c": ["Deletion on chromosome 15 of paternal origin", "Expansion of a CAG repeat", "Expansion of a CGG repeat",
              "Microdeletion of 22q11", "Nondisjunction of chromosome 21"],
        "a": "C",
        "e": "<b>Fragile X syndrome</b>: expansion of a <b>CGG trinucleotide repeat</b> (> 200) in the 5′ untranslated "
             "region of <i>FMR1</i> leads to hypermethylation and silencing. It is X-linked, shows anticipation through "
             "maternal transmission, and causes intellectual disability, long face, large ears and macroorchidism "
             "(after puberty). CAG repeats cause Huntington disease; paternal 15q deletion causes Prader–Willi syndrome.",
        "o": "Fragile X = CGG repeat expansion in FMR1 (X-linked); most common inherited cause of intellectual disability.",
        "tags": "Genetics",
    },
    {
        "q": "A 3-year-old boy has had recurrent skin abscesses caused by <i>Staphylococcus aureus</i>, an episode of "
             "<i>Serratia</i> osteomyelitis and invasive pulmonary aspergillosis. A dihydrorhodamine flow cytometry test "
             "shows no increase in fluorescence after neutrophil stimulation. A defect in which of the following is the "
             "most likely cause?",
        "c": ["CD18 (β2 integrin)", "LYST lysosomal trafficking regulator", "Myeloperoxidase", "NADPH oxidase",
              "Terminal complement components C5–C9"],
        "a": "D",
        "e": "<b>Chronic granulomatous disease</b>: absent <b>NADPH oxidase</b> activity prevents the respiratory burst, so "
             "neutrophils cannot kill <b>catalase-positive</b> organisms (S. aureus, Serratia, Burkholderia, Nocardia, "
             "Aspergillus). The abnormal dihydrorhodamine (DHR) test is diagnostic. CD18 deficiency (LAD type 1) causes "
             "delayed umbilical cord separation without pus. LYST mutation causes Chédiak–Higashi syndrome. "
             "Myeloperoxidase deficiency is usually mild (Candida). C5–C9 deficiency predisposes to Neisseria.",
        "o": "CGD = NADPH oxidase defect → infections with catalase-positive organisms; abnormal DHR test.",
        "tags": "Immunology",
    },
    {
        "q": "A 4-month-old girl has a seizure in the early morning. Fingerstick glucose is 32 mg/dL. Examination shows "
             "doll-like facies and marked hepatomegaly. Laboratory studies show lactic acidosis, hyperuricemia and "
             "hypertriglyceridemia. Glucagon administration does not raise blood glucose. Deficiency of which of the "
             "following enzymes is most likely?",
        "c": ["Glucose-6-phosphatase", "Glycogen debranching enzyme", "Lysosomal acid α-glucosidase",
              "Muscle glycogen phosphorylase", "Hepatic glycogen phosphorylase"],
        "a": "A",
        "e": "<b>Von Gierke disease (glycogen storage disease type I)</b>: loss of <b>glucose-6-phosphatase</b> blocks the "
             "final step of both glycogenolysis and gluconeogenesis, causing severe fasting hypoglycemia that does not "
             "respond to glucagon, with lactic acidosis, hyperuricemia, hyperlipidemia and hepatomegaly. Cori disease "
             "(debranching enzyme) is milder with normal lactate. Pompe disease (acid α-glucosidase) causes "
             "cardiomegaly. McArdle disease (muscle phosphorylase) causes exercise intolerance.",
        "o": "Von Gierke: G6Pase deficiency → severe fasting hypoglycemia + ↑ lactate, urate and lipids; hepatomegaly.",
        "tags": "Biochemistry",
    },
    {
        "q": "A 30-year-old man with schizophrenia is given intramuscular haloperidol for acute agitation. Two days later "
             "he is confused, with temperature 40.1°C (104.2°F), blood pressure fluctuating between 100/60 and 170/100 "
             "mm Hg, diaphoresis and generalized 'lead-pipe' rigidity. Serum creatine kinase is 9,800 U/L. Haloperidol "
             "has been stopped and cooling and IV fluids begun. Which of the following is the most appropriate "
             "additional pharmacotherapy?",
        "c": ["Cyproheptadine", "Dantrolene", "Fluphenazine", "Physostigmine", "Propranolol"],
        "a": "B",
        "e": "Fever, rigidity, autonomic instability, altered mental status and very high CK after a dopamine antagonist "
             "indicate <b>neuroleptic malignant syndrome</b>. After stopping the drug and giving supportive care, "
             "<b>dantrolene</b> (blocks ryanodine-receptor Ca²⁺ release in skeletal muscle) and/or bromocriptine are used. "
             "Cyproheptadine treats serotonin syndrome (hyperreflexia, clonus, diarrhea). Physostigmine treats "
             "anticholinergic toxicity. Another antipsychotic would worsen NMS.",
        "o": "NMS: rigidity + fever + autonomic instability + ↑ CK after an antipsychotic → stop the drug, supportive care, "
             "dantrolene or bromocriptine.",
        "tags": "Psychiatry Pharmacology",
    },
    {
        "q": "A 27-year-old primigravid woman at 35 weeks' gestation has severe headache. Blood pressure is 168/112 mm Hg "
             "and urine dipstick shows 3+ protein. Magnesium sulfate infusion is started. Which of the following is the "
             "earliest clinical sign of magnesium toxicity?",
        "c": ["Cardiac arrest", "Loss of deep tendon reflexes", "Oliguria", "Respiratory depression", "Visual scotomata"],
        "a": "B",
        "e": "Magnesium sulfate prevents eclamptic seizures in <b>preeclampsia with severe features</b>. As serum magnesium "
             "rises, <b>loss of patellar (deep tendon) reflexes</b> appears first, followed by respiratory depression and "
             "then cardiac arrest at very high levels. Monitoring is by reflexes, respiratory rate and urine output "
             "(magnesium is renally cleared); calcium gluconate reverses toxicity. Oliguria increases the risk of "
             "toxicity rather than being a sign of it.",
        "o": "Magnesium toxicity: loss of DTRs → respiratory depression → cardiac arrest; antidote calcium gluconate.",
        "tags": "Obstetrics Pharmacology",
    },
    {
        "q": "A 79-year-old man has had exertional chest pain and two episodes of near-syncope while climbing stairs. A "
             "harsh crescendo–decrescendo systolic murmur is heard at the right upper sternal border, radiating to both "
             "carotid arteries. The second heart sound is soft. Which of the following is the most likely cause of this "
             "valvular lesion?",
        "c": ["Bicuspid aortic valve", "Infective endocarditis", "Myxomatous degeneration",
              "Age-related calcification of a trileaflet valve", "Rheumatic heart disease"],
        "a": "D",
        "e": "<b>Aortic stenosis</b> (angina, syncope, heart failure; murmur radiating to the carotids; soft S2) in a patient "
             "older than about 70 years is most often due to <b>age-related (degenerative) calcification</b> of a "
             "normal trileaflet valve. A bicuspid valve causes earlier presentation (often age 50s–60s). Rheumatic "
             "disease almost always involves the mitral valve too. Myxomatous degeneration causes mitral valve prolapse.",
        "o": "Aortic stenosis in older adults = degenerative calcification; in younger patients consider a bicuspid valve.",
        "tags": "Cardiovascular Pathology",
    },
    {
        "q": "A 36-year-old man with HIV infection has a CD4<sup>+</sup> T-lymphocyte count of 150/mm<sup>3</sup>. He has no "
             "symptoms and no drug allergies. In addition to antiretroviral therapy, which of the following is the most "
             "appropriate prophylactic medication?",
        "c": ["Azithromycin", "Fluconazole", "Isoniazid", "Trimethoprim–sulfamethoxazole", "Valganciclovir"],
        "a": "D",
        "e": "A CD4 count below 200/mm³ is the threshold for <b><i>Pneumocystis jirovecii</i> pneumonia</b> prophylaxis "
             "with <b>trimethoprim–sulfamethoxazole</b> (which also protects against toxoplasmosis when the CD4 count is "
             "below 100 and Toxoplasma IgG is positive). Azithromycin was used for MAC prophylaxis below 50 (no longer "
             "needed if ART is started promptly). Fluconazole and valganciclovir are not used for routine primary "
             "prophylaxis; isoniazid is given only for latent TB infection.",
        "o": "HIV with CD4 < 200 → TMP-SMX for Pneumocystis prophylaxis.",
        "tags": "Microbiology Pharmacology",
    },
    {
        "q": "A 4-year-old boy has periorbital and leg edema for 1 week. Blood pressure is normal. Urinalysis shows 4+ "
             "protein and no blood. Serum albumin is 1.9 g/dL and cholesterol is 380 mg/dL. Complement levels are "
             "normal. Which of the following is most likely to be seen on electron microscopy of a kidney biopsy "
             "specimen?",
        "c": ["Effacement of podocyte foot processes", "Subendothelial immune complex deposits",
              "Subepithelial 'humps'", "Splitting and lamination of the glomerular basement membrane",
              "Mesangial IgA deposits"],
        "a": "A",
        "e": "Nephrotic syndrome in a young child with normal blood pressure, no hematuria and normal complement is most "
             "often <b>minimal change disease</b>. Light microscopy is normal and electron microscopy shows only "
             "<b>effacement (fusion) of podocyte foot processes</b>. It responds well to corticosteroids (so biopsy is "
             "usually not needed). Subepithelial humps occur in post-streptococcal GN; GBM splitting in Alport syndrome; "
             "subendothelial deposits in lupus and MPGN; mesangial IgA in IgA nephropathy.",
        "o": "Minimal change disease: most common nephrotic syndrome in children; EM shows foot-process effacement.",
        "tags": "Renal Pathology",
    },
    {
        "q": "A 58-year-old woman with type 2 diabetes is started on a first-line oral medication that lowers glucose mainly "
             "by decreasing hepatic gluconeogenesis and does not cause weight gain or hypoglycemia when used alone. "
             "Which of the following is the most serious adverse effect of this drug, particularly in patients with "
             "severely reduced kidney function?",
        "c": ["Bladder cancer", "Euglycemic ketoacidosis", "Lactic acidosis", "Pancreatitis", "Fluid retention"],
        "a": "C",
        "e": "<b>Metformin</b> (a biguanide) decreases hepatic gluconeogenesis, in part through AMP-kinase activation. "
             "Its rare but serious adverse effect is <b>lactic acidosis</b>, which is why it is contraindicated with an "
             "eGFR below 30 mL/min/1.73 m². Common effects are GI upset and vitamin B₁₂ deficiency. Euglycemic "
             "ketoacidosis is linked to SGLT2 inhibitors; fluid retention and bladder cancer to pioglitazone; "
             "pancreatitis to GLP-1 agonists.",
        "o": "Metformin: ↓ hepatic gluconeogenesis; risk of lactic acidosis; avoid if eGFR < 30.",
        "tags": "Endocrine Pharmacology",
    },
    {
        "q": "A 54-year-old man wakes at night with severe pain, redness and swelling of the right first "
             "metatarsophalangeal joint. He drank heavily the evening before. Arthrocentesis is performed. Which of the "
             "following findings on polarized light microscopy of the synovial fluid is most likely?",
        "c": ["Needle-shaped, negatively birefringent crystals", "Rhomboid-shaped, positively birefringent crystals",
              "Gram-positive cocci in clusters", "Cholesterol crystals with notched corners", "Calcium oxalate envelopes"],
        "a": "A",
        "e": "Acute <b>gout</b> (podagra, often after alcohol) is caused by monosodium urate crystals, which are "
             "<b>needle-shaped and negatively birefringent</b> (yellow when parallel to the compensator axis). "
             "Calcium pyrophosphate (pseudogout) crystals are rhomboid and weakly positively birefringent (blue when "
             "parallel). Septic arthritis would show bacteria and very high WBC counts.",
        "o": "Gout = needle-shaped, negatively birefringent urate crystals; pseudogout = rhomboid, positively birefringent.",
        "tags": "Musculoskeletal Pathology",
    },
    {
        "q": "A 66-year-old man has had low back pain and fatigue for 3 months. Hemoglobin is 9.1 g/dL, serum calcium "
             "12.1 mg/dL, creatinine 2.4 mg/dL and total protein 9.6 g/dL with albumin 3.4 g/dL. A peripheral blood "
             "smear shows red cells stacked like coins. Which of the following is the most likely additional finding?",
        "c": ["Auer rods in circulating blasts", "Monoclonal spike on serum protein electrophoresis",
              "Philadelphia chromosome t(9;22)", "Smudge cells", "Tartrate-resistant acid phosphatase–positive cells"],
        "a": "B",
        "e": "Hypercalcemia, renal insufficiency, anemia and bone pain (<b>CRAB</b>) with a high globulin gap and "
             "<b>rouleaux</b> indicate <b>multiple myeloma</b>, a plasma-cell neoplasm producing a monoclonal "
             "immunoglobulin seen as an <b>M spike</b> on electrophoresis; free light chains (Bence Jones protein) may "
             "appear in urine. Auer rods occur in AML; t(9;22) in CML; smudge cells in CLL; TRAP-positive cells in "
             "hairy cell leukemia.",
        "o": "Myeloma: CRAB features, rouleaux, M spike on SPEP, Bence Jones proteinuria.",
        "tags": "Hematology Oncology",
    },
    {
        "q": "A 35-year-old man sustains a midshaft fracture of the left humerus in a motorcycle crash. After the injury "
             "he cannot extend his wrist or fingers, and sensation is decreased over the dorsum of the hand between the "
             "thumb and index finger. Elbow extension is preserved. Which nerve was most likely injured?",
        "c": ["Axillary nerve", "Median nerve", "Musculocutaneous nerve", "Radial nerve", "Ulnar nerve"],
        "a": "D",
        "e": "The <b>radial nerve</b> runs in the radial (spiral) groove of the humerus and is injured by midshaft "
             "fractures, causing <b>wrist drop</b> and sensory loss over the dorsal first web space. Triceps function is "
             "usually spared because its branches arise proximal to the groove. The axillary nerve is injured with "
             "surgical-neck fractures, the median nerve with supracondylar fractures, and the ulnar nerve with "
             "medial epicondyle fractures.",
        "o": "Midshaft humeral fracture → radial nerve injury → wrist drop with triceps spared.",
        "tags": "Musculoskeletal Anatomy",
    },
    {
        "q": "An 80-year-old woman with heart failure and atrial fibrillation takes digoxin and furosemide. She reports "
             "nausea, anorexia and seeing yellow halos around lights. ECG shows frequent premature ventricular "
             "contractions. Which of the following electrolyte abnormalities most increases her risk of this toxicity?",
        "c": ["Hyperkalemia", "Hypermagnesemia", "Hypocalcemia", "Hypokalemia", "Hyponatremia"],
        "a": "D",
        "e": "Digoxin inhibits the Na⁺/K⁺-ATPase by binding at the K⁺ site. <b>Hypokalemia</b> (here from the loop "
             "diuretic) leaves more sites available for digoxin binding, enhancing its effect and toxicity. "
             "Hypomagnesemia and hypercalcemia also predispose to toxicity; renal failure reduces clearance. In acute "
             "overdose, hyperkalemia is a marker of severity. Antidote: digoxin-specific antibody fragments.",
        "o": "Hypokalemia (often from diuretics) potentiates digoxin toxicity.",
        "tags": "Cardiovascular Pharmacology",
    },
    {
        "q": "A 24-year-old woman has chronic bloating, loose stools and weight loss. She also has intensely pruritic "
             "vesicles on the extensor surfaces of the elbows and knees. Hemoglobin is 10.5 g/dL with a low ferritin. "
             "Which of the following is the most appropriate initial test, assuming a normal total IgA level?",
        "c": ["Anti-Saccharomyces cerevisiae antibodies", "Fecal calprotectin", "Hydrogen breath test",
              "Serum IgA anti-tissue transglutaminase antibodies", "Stool ova and parasites"],
        "a": "D",
        "e": "Malabsorption, iron deficiency and <b>dermatitis herpetiformis</b> point to <b>celiac disease</b>. The best "
             "initial test is <b>IgA anti-tissue transglutaminase</b> while the patient is still eating gluten (with "
             "total IgA, because IgA deficiency causes false negatives). Duodenal biopsy (villous atrophy, crypt "
             "hyperplasia, intraepithelial lymphocytes) confirms. ASCA is associated with Crohn disease; hydrogen breath "
             "testing evaluates lactose intolerance and bacterial overgrowth.",
        "o": "Celiac disease: screen with IgA anti-tTG (+ total IgA), confirm with duodenal biopsy.",
        "tags": "Gastroenterology",
    },
    {
        "q": "A 19-year-old woman with type 1 diabetes has vomiting and abdominal pain. Glucose is 520 mg/dL, sodium "
             "131 mEq/L, potassium 3.0 mEq/L, bicarbonate 9 mEq/L and serum β-hydroxybutyrate is markedly elevated. "
             "IV 0.9% saline is started. Which of the following is the most appropriate next step?",
        "c": ["Begin IV insulin infusion immediately", "Give IV potassium chloride before starting insulin",
              "Give IV sodium bicarbonate", "Give subcutaneous long-acting insulin", "Restrict fluids to prevent cerebral edema"],
        "a": "B",
        "e": "In <b>diabetic ketoacidosis</b>, total-body potassium is depleted even when the serum level looks normal. "
             "Insulin drives K⁺ into cells, so if <b>serum K⁺ is below 3.3 mEq/L, insulin is held and potassium is "
             "replaced first</b> to avoid life-threatening hypokalemia and arrhythmia. Bicarbonate is reserved for "
             "very severe acidemia (pH < 6.9). IV regular insulin, not subcutaneous long-acting insulin, is used to close "
             "the anion gap.",
        "o": "DKA: fluids first; if K⁺ < 3.3, replace potassium before insulin.",
        "tags": "Endocrine Medicine",
    },
    {
        "q": "A 71-year-old woman develops watery diarrhea 6 days after starting clindamycin for a dental infection. She "
             "has 5 loose stools daily. Temperature is 37.9°C (100.2°F), leukocyte count is 11,200/mm<sup>3</sup> and "
             "creatinine is at her baseline. Stool testing is positive for <i>Clostridioides difficile</i> toxin. "
             "Clindamycin is stopped. Which of the following is the most appropriate treatment?",
        "c": ["IV metronidazole alone", "Loperamide", "Oral vancomycin", "IV vancomycin", "Fecal microbiota transplantation"],
        "a": "C",
        "e": "Initial non-severe <b><i>C. difficile</i> infection</b> (WBC < 15,000/mm³ and creatinine < 1.5 mg/dL) is "
             "treated with <b>oral vancomycin</b> or oral fidaxomicin; metronidazole is now only an alternative when "
             "these are unavailable. <b>IV vancomycin does not reach the colon lumen.</b> Antimotility agents can "
             "precipitate toxic megacolon. Fecal microbiota transplantation is used for multiple recurrences.",
        "o": "C. difficile: stop the culprit antibiotic; treat with oral vancomycin or fidaxomicin (never IV vancomycin).",
        "tags": "Microbiology Medicine",
    },
    {
        "q": "A 40-year-old woman who is a Jehovah's Witness is admitted with heavy uterine bleeding and a hemoglobin of "
             "6.2 g/dL. She is alert, understands that she may die without a transfusion, and repeatedly and "
             "consistently refuses blood products. Which of the following is the most appropriate action?",
        "c": ["Obtain a court order to transfuse", "Ask her husband to consent on her behalf",
              "Respect her refusal and offer acceptable alternatives", "Request a psychiatric evaluation before honoring her decision",
              "Transfuse because this is a life-threatening emergency"],
        "a": "C",
        "e": "An adult with <b>decision-making capacity</b> may refuse any treatment, including life-saving transfusion. "
             "Her refusal is informed and consistent, so it must be <b>respected</b>, while offering acceptable "
             "alternatives (iron, erythropoiesis-stimulating agents, tranexamic acid, cell salvage if accepted, "
             "definitive control of bleeding). Surrogates decide only when the patient lacks capacity. Emergency "
             "transfusion over objection applies to minors, not to capacitated adults.",
        "o": "A competent adult's informed refusal of treatment must be respected, even if death may result.",
        "tags": "Ethics",
    },
    {
        "q": "A 3-year-old boy has had fever for 6 days. He has bilateral nonexudative conjunctival injection, cracked red "
             "lips, a strawberry tongue, a polymorphous truncal rash, swelling of the hands and feet and a 2-cm "
             "unilateral cervical lymph node. Which of the following is the most appropriate treatment to reduce his "
             "risk of the most serious complication?",
        "c": ["Intravenous immune globulin", "Oral amoxicillin", "Oral prednisone alone", "Penicillin G benzathine",
              "Supportive care only"],
        "a": "A",
        "e": "Fever ≥ 5 days with conjunctivitis, mucositis, rash, extremity changes and cervical lymphadenopathy is "
             "<b>Kawasaki disease</b>, a medium-vessel vasculitis. Its most serious complication is <b>coronary artery "
             "aneurysm</b>; <b>IV immune globulin</b> (given with aspirin) given within 10 days of fever onset greatly "
             "lowers this risk. Echocardiography is obtained at diagnosis and in follow-up. Antibiotics do not help; "
             "steroids alone are not first-line.",
        "o": "Kawasaki disease: IVIG + aspirin to prevent coronary artery aneurysms; get an echocardiogram.",
        "tags": "Pediatrics",
    },
    {
        "q": "A 47-year-old woman has a pigmented lesion removed from her back. Pathology shows malignant melanoma. "
             "Which of the following features of the primary tumor is the most important determinant of prognosis?",
        "c": ["Degree of pigmentation", "Depth of invasion (Breslow thickness)", "Diameter of the lesion",
              "Irregularity of the border", "Number of colors present"],
        "a": "B",
        "e": "The ABCDE features (asymmetry, border, color, diameter, evolution) help <b>recognize</b> melanoma, but the "
             "most important <b>prognostic</b> factor for a localized primary melanoma is the <b>depth of invasion "
             "(Breslow thickness)</b>, reflecting the vertical growth phase and risk of metastasis. Ulceration and "
             "sentinel lymph node status are also important.",
        "o": "Melanoma prognosis is driven by Breslow depth (vertical growth).",
        "tags": "Dermatology Pathology",
    },
    {
        "q": "A 63-year-old man who smokes has confusion and a cough. He has no edema, and his mucous membranes are moist. "
             "Serum sodium is 121 mEq/L, serum osmolality 254 mOsm/kg H<sub>2</sub>O, urine osmolality 520 "
             "mOsm/kg H<sub>2</sub>O and urine sodium 54 mEq/L. Thyroid and adrenal function are normal. A chest CT "
             "shows a central hilar mass. Which of the following is the most likely type of tumor?",
        "c": ["Adenocarcinoma", "Bronchial carcinoid tumor", "Large cell carcinoma", "Small cell carcinoma",
              "Squamous cell carcinoma"],
        "a": "D",
        "e": "Euvolemic hypotonic hyponatremia with inappropriately concentrated urine (urine osmolality > 100) and urine "
             "Na⁺ > 40 mEq/L, with normal thyroid and adrenal function, is <b>SIADH</b>. In a smoker with a central "
             "mass, the classic cause is <b>small cell lung carcinoma</b> producing ectopic ADH (it can also make ACTH "
             "and cause Lambert–Eaton syndrome). Squamous cell carcinoma is associated with PTHrP-mediated "
             "hypercalcemia.",
        "o": "SIADH (euvolemic hyponatremia, concentrated urine) in a smoker with a central mass → small cell carcinoma.",
        "tags": "Pulmonary Pathology",
    },
    {
        "q": "A 72-year-old man taking warfarin for atrial fibrillation falls and develops a large intracranial hemorrhage. "
             "INR is 3.8. Which of the following is the most appropriate immediate management of his anticoagulation?",
        "c": ["Idarucizumab", "Four-factor prothrombin complex concentrate plus IV vitamin K", "Oral vitamin K alone",
              "Protamine sulfate", "Withhold the next warfarin dose only"],
        "a": "B",
        "e": "Life-threatening bleeding on <b>warfarin</b> requires immediate reversal with <b>four-factor prothrombin "
             "complex concentrate</b> (rapidly replaces factors II, VII, IX and X; fresh frozen plasma if PCC is "
             "unavailable) <b>plus IV vitamin K</b> to sustain the effect. Oral vitamin K alone is too slow. "
             "Protamine reverses heparin; idarucizumab reverses dabigatran. Holding a dose is appropriate only for a "
             "high INR without bleeding.",
        "o": "Warfarin + major bleeding → 4-factor PCC + IV vitamin K.",
        "tags": "Hematology Pharmacology",
    },
    {
        "q": "A 9-year-old boy has an acute asthma exacerbation and is treated with an inhaled bronchodilator. Within "
             "minutes his wheezing improves, but he develops tremor and his pulse increases from 104/min to 128/min. "
             "Which of the following intracellular changes in bronchial smooth muscle mediated the therapeutic effect?",
        "c": ["Decreased cAMP", "Increased cAMP", "Increased cGMP", "Increased inositol trisphosphate",
              "Inhibition of leukotriene synthesis"],
        "a": "B",
        "e": "<b>Albuterol</b> is a short-acting β₂-adrenergic agonist. β₂ receptors are G<sub>s</sub>-coupled: they activate "
             "adenylyl cyclase and <b>increase cAMP</b>, activating protein kinase A, which relaxes bronchial smooth "
             "muscle. Tremor and tachycardia are common adverse effects. Muscarinic antagonists (ipratropium) block "
             "G<sub>q</sub>/IP₃-mediated bronchoconstriction; zileuton inhibits leukotriene synthesis.",
        "o": "β₂ agonists → G<sub>s</sub> → ↑ cAMP → bronchial smooth-muscle relaxation.",
        "tags": "Pulmonary Pharmacology",
    },
    {
        "q": "A 44-year-old woman has 2 days of fever, right upper quadrant pain and vomiting. Temperature is 38.4°C "
             "(101.1°F). Palpation under the right costal margin causes her to stop inspiring. Leukocyte count is "
             "14,500/mm<sup>3</sup>; bilirubin and alkaline phosphatase are normal. Which of the following is the most "
             "appropriate initial imaging study?",
        "c": ["CT of the abdomen with contrast", "Endoscopic retrograde cholangiopancreatography",
              "Hepatobiliary iminodiacetic acid (HIDA) scan", "Plain abdominal radiograph", "Right upper quadrant ultrasonography"],
        "a": "E",
        "e": "Fever, RUQ pain, leukocytosis and a positive <b>Murphy sign</b> with normal bilirubin suggest <b>acute "
             "cholecystitis</b>. <b>Ultrasonography</b> is the best initial test (gallstones, wall thickening, "
             "pericholecystic fluid, sonographic Murphy sign). A HIDA scan is used when the ultrasound is "
             "equivocal (nonfilling gallbladder). ERCP is for choledocholithiasis or cholangitis.",
        "o": "Suspected acute cholecystitis → RUQ ultrasound first; HIDA if equivocal.",
        "tags": "Gastroenterology Surgery",
    },
]
