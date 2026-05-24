"""
Curated pharmaceutical / South African regulatory / LASA knowledge chunks for RAG retrieval.

Each chunk is a dict with id, title, content, and tags.
"""

from typing import Any

KNOWLEDGE_CHUNKS: list[dict[str, Any]] = [
    {
        "id": "sa_regulatory_lasa_policy",
        "title": "South African Medicines Regulatory LASA Policy Overview",
        "content": (
            "South Africa's medicines regulatory authority requires all new medicine applications "
            "to include a Look-Alike Sound-Alike (LASA) risk assessment. Applicants must demonstrate "
            "that the proposed product name does not create unacceptable confusion risk with existing "
            "registered medicines. The regulatory authority follows the WHO guidelines on LASA drug "
            "safety and requires phonetic, orthographic, and semantic similarity analysis before "
            "granting marketing authorisation. Submissions without a LASA assessment may be rejected "
            "at screening."
        ),
        "tags": ["lasa", "policy", "submission", "registration", "south-africa", "regulatory"],
    },
    {
        "id": "sa_submission_requirements",
        "title": "CTD Submission Requirements for LASA in South Africa",
        "content": (
            "South Africa uses the Common Technical Document (CTD) format for medicine registration. "
            "The proposed brand name must be screened against the South African medicine register "
            "and WHO's INN (International Nonproprietary Name) list. The regulatory authority's "
            "Name Evaluation Committee reviews names for: (1) phonetic similarity — names that "
            "sound alike when spoken; (2) orthographic similarity — names that look alike in "
            "writing; (3) semantic similarity — names with overlapping meaning or abbreviation "
            "confusion. Applicants should submit evidence of LASA screening with results from "
            "at least two independent methods."
        ),
        "tags": ["submission", "ctd", "name-evaluation", "inn", "south-africa"],
    },
    {
        "id": "who_lasa_framework",
        "title": "WHO Look-Alike Sound-Alike Drug Safety Framework",
        "content": (
            "The World Health Organization (WHO) identifies Look-Alike Sound-Alike (LASA) "
            "medication errors as a leading cause of patient harm globally. WHO recommends: "
            "(1) Tall Man (mixed case) lettering to highlight differences — e.g., DOPamine vs "
            "DOBUTamine; (2) colour-coded packaging differentiation; (3) storage separation in "
            "pharmacies; (4) barcode scanning at dispensing. WHO maintains a list of high-alert "
            "LASA drug pairs updated periodically. Regulatory agencies are urged to reject names "
            "with >80% phonetic similarity to existing names in the same therapeutic class."
        ),
        "tags": ["who", "lasa", "safety", "tall-man", "medication-error"],
    },
    {
        "id": "lasa_south_africa_pairs",
        "title": "Common LASA Drug Pairs in South Africa",
        "content": (
            "Well-known LASA pairs in the South African market include: "
            "Panadol vs Panado (both paracetamol brands — phonetically near-identical, same active "
            "ingredient); Losec (omeprazole) vs Lasix (furosemide) — different classes but very "
            "similar names; Tegretol (carbamazepine) vs Toradol (ketorolac); Zyprexa (olanzapine) "
            "vs Zyrtec (cetirizine); Lamictal (lamotrigine) vs Lamisil (terbinafine). These pairs "
            "are flagged in dispensing training and are frequently implicated in near-miss events. "
            "Any new product name resembling these pairs faces heightened regulatory scrutiny."
        ),
        "tags": ["lasa", "south-africa", "drug-pairs", "panadol", "panado", "examples"],
    },
    {
        "id": "panadol_panado_risk",
        "title": "Panadol vs Panado — LASA Risk Analysis",
        "content": (
            "Panadol and Panado are both paracetamol (acetaminophen) 500 mg tablets sold OTC in "
            "South Africa. They share: identical active ingredient, identical dosage form, similar "
            "dosage strength, and near-identical brand names (Soundex code P534 for both). The "
            "phonetic similarity is extremely high (Jaro-Winkler ≈ 0.93). Regulators consider "
            "this pair an established LASA pair — any third entrant with a name beginning with "
            "'Pan' and ending in a similar vowel-consonant pattern will be flagged as high-risk. "
            "Packaging differentiation (distinctive colour, font, shape) is mandatory for such pairs."
        ),
        "tags": ["panadol", "panado", "paracetamol", "lasa", "high-risk", "case-study"],
    },
    {
        "id": "phonetic_similarity_methods",
        "title": "Phonetic Similarity Methods Used in LASA Screening",
        "content": (
            "Standard phonetic algorithms used in LASA screening: "
            "(1) Soundex — encodes names to a 4-character code; identical codes indicate high "
            "phonetic risk. (2) Metaphone / Double Metaphone — more nuanced than Soundex, better "
            "for English pharmaceutical names. (3) Jaro-Winkler distance — measures string edit "
            "distance with prefix weighting; scores above 0.88 indicate high similarity. "
            "(4) Levenshtein edit distance — counts minimum character insertions/deletions/replacements. "
            "South African regulatory guidelines recommend using at least two phonetic methods "
            "together. PharmaGuard combines Soundex, Jaro-Winkler, and fuzzy matching to compute "
            "a combined similarity score."
        ),
        "tags": ["phonetic", "similarity", "soundex", "jaro-winkler", "levenshtein", "method"],
    },
    {
        "id": "orthographic_similarity",
        "title": "Orthographic (Visual) Similarity in LASA Assessment",
        "content": (
            "Orthographic similarity refers to how alike two drug names look in written form. "
            "Assessment includes: character overlap ratio, prefix similarity (first 4 characters), "
            "suffix similarity, overall string length difference. Names differing by only 1-2 "
            "characters are considered orthographically similar (e.g., Zantac vs Xanax, "
            "Celebrex vs Celexa). South African regulations require that new names differ by at "
            "least 3 characters from existing registered names in the same therapeutic category. "
            "Packaging fonts, capitalisation, and layout also contribute to visual confusion risk."
        ),
        "tags": ["orthographic", "visual", "similarity", "naming", "packaging"],
    },
    {
        "id": "packaging_differentiation",
        "title": "Packaging Differentiation Requirements",
        "content": (
            "When LASA risk is identified, South African regulations require packaging "
            "differentiation strategies: "
            "(1) Colour differentiation — distinct primary colours for each strength/formulation; "
            "(2) Tall Man lettering on labels — highlight unique characters in uppercase; "
            "(3) Shape differentiation — different tablet shapes or bottle profiles; "
            "(4) Size differentiation — different pack sizes for each dosage strength; "
            "(5) Warning stickers for high-alert LASA pairs. The local medicines labelling guideline "
            "also requires the INN (generic name) to appear prominently alongside the brand name "
            "to aid identification. Colour alone is not considered sufficient differentiation."
        ),
        "tags": ["packaging", "differentiation", "tall-man", "label", "colour", "south-africa"],
    },
    {
        "id": "label_compliance_requirements",
        "title": "South African Medicine Label Compliance — Required Elements",
        "content": (
            "South African labelling requirements for registered medicines include: "
            "(1) Brand name and INN (international nonproprietary name); "
            "(2) Active ingredient(s) and strength per dosage unit; "
            "(3) Dosage form (tablet, capsule, syrup, injection, etc.); "
            "(4) Route of administration; "
            "(5) Indications or therapeutic class; "
            "(6) Contraindications and warnings; "
            "(7) Dosing instructions for adults and paediatric patients where applicable; "
            "(8) Storage conditions (temperature, light, humidity); "
            "(9) Manufacturer name and physical address; "
            "(10) Batch number and expiry date; "
            "(11) Registration number (Reg. No. XXXXX); "
            "(12) Schedule (Schedule 0–6 in South Africa). "
            "Missing any mandatory element is a critical labelling deficiency."
        ),
        "tags": ["label", "compliance", "mandatory", "elements", "packaging", "south-africa"],
    },
    {
        "id": "paracetamol_safety_warnings",
        "title": "Paracetamol Safety Warnings — South African Regulatory Requirements",
        "content": (
            "South African regulations require specific paracetamol safety warnings on all "
            "paracetamol-containing products: (1) Do not exceed the stated dose; (2) Immediate "
            "medical advice must be sought in case of overdose, even if the patient feels well, "
            "because of the risk of delayed liver damage; (3) Do not take with other paracetamol-"
            "containing medicines; (4) Ask a doctor or pharmacist before use if you regularly "
            "drink alcohol. Paracetamol overdose is the leading cause of acute liver failure in "
            "South Africa. Regulations mandate maximum pack sizes of 24 tablets for OTC sale "
            "without a pharmacist consultation."
        ),
        "tags": ["paracetamol", "safety", "warning", "overdose", "liver", "otc", "south-africa"],
    },
    {
        "id": "schedule_classification_sa",
        "title": "Medicine Schedule Classification in South Africa",
        "content": (
            "South African medicines are classified into schedules under the Medicines and Related "
            "Substances Act: Schedule 0 — OTC, no pharmacist required; Schedule 1 — OTC, "
            "pharmacist consultation recommended; Schedule 2 — OTC, must be sold under pharmacist "
            "supervision; Schedule 3 — pharmacist dispensing required; Schedule 4 — prescription "
            "only (most antibiotics, antihypertensives); Schedule 5 — monitored prescription "
            "(controlled analgesics); Schedule 6 — strict control (opioids, high-abuse potential); "
            "Schedule 7 — prohibited substances. LASA risk is higher between products in the same "
            "schedule (e.g., two S4 antihypertensives) due to prescribing context."
        ),
        "tags": ["schedule", "classification", "south-africa", "otc", "prescription"],
    },
    {
        "id": "inn_vs_brand_name_risk",
        "title": "INN vs Brand Name LASA Risk",
        "content": (
            "International Nonproprietary Names (INNs) are the official generic names assigned by "
            "WHO. Brand names must not resemble INNs of different drug substances — this is a key "
            "regulatory rejection criterion. For example, a brand named 'Amlodine' would be "
            "rejected because it too closely resembles the INN 'amlodipine'. Regulators also "
            "check new brand names against the INN stems (e.g., '-olol' for beta-blockers, "
            "'-pril' for ACE inhibitors, '-statin' for statins) to prevent names that imply a "
            "wrong drug class. New brand names should avoid INN stems unless the product actually "
            "belongs to that class."
        ),
        "tags": ["inn", "brand-name", "generic", "who", "lasa", "stems"],
    },
    {
        "id": "risk_score_interpretation",
        "title": "Interpreting PharmaGuard Risk Scores",
        "content": (
            "PharmaGuard computes a weighted LASA risk score combining three signals: "
            "(1) Name similarity (phonetic + fuzzy + semantic, weighted 30%); "
            "(2) Packaging visual similarity from image comparison (weighted 40%); "
            "(3) Regulatory flags — same active ingredient, same dosage, same manufacturer, "
            "same indication (weighted 30%, 20 pts per flag). "
            "Score interpretation: 0–44 = Low risk (standard regulatory review sufficient); "
            "45–74 = Medium risk (human expert review and label differentiation recommended); "
            "75–100 = High risk (rename or major packaging redesign before regulatory submission). "
            "When no packaging image is provided, the packaging weight is redistributed to name similarity."
        ),
        "tags": ["risk-score", "pharma-guard", "interpretation", "weights", "lasa"],
    },
    {
        "id": "visual_similarity_analysis",
        "title": "Packaging Visual Similarity Analysis",
        "content": (
            "PharmaGuard's packaging comparison uses a progressive image analysis pipeline: "
            "(1) CLIP (Contrastive Language-Image Pretraining) — state-of-the-art visual embedding "
            "comparison; (2) ResNet50 feature extraction — deep CNN embeddings from ImageNet; "
            "(3) Histogram + SSIM (Structural Similarity Index) — colour distribution and structural "
            "pattern comparison as a lightweight fallback. Each method returns a similarity score "
            "0-100. High packaging visual similarity (>75) is a regulatory concern even when names "
            "differ, particularly for OTC medicines displayed side by side on pharmacy shelves."
        ),
        "tags": ["visual", "packaging", "clip", "resnet", "ssim", "image", "analysis"],
    },
    {
        "id": "ocr_packaging_extraction",
        "title": "OCR Text Extraction from Packaging Images",
        "content": (
            "PharmaGuard extracts text from uploaded packaging images using OCR (Optical Character "
            "Recognition). The system uses PaddleOCR (primary, best accuracy) with Tesseract as "
            "fallback. Extracted text is used for: label compliance checking (verifying mandatory "
            "elements are present), text-based product comparison, and cross-referencing with "
            "the South African medicine register. For best OCR results, upload clear, well-lit "
            "images with text in focus. Images should be at least 1500px wide. JPEG and PNG "
            "formats are supported up to 10 MB."
        ),
        "tags": ["ocr", "packaging", "image", "text-extraction", "paddleocr", "tesseract"],
    },
    {
        "id": "essential_medicines_sa",
        "title": "South African Essential Medicines List (EML)",
        "content": (
            "South Africa's Essential Medicines List (EML) is maintained by the National "
            "Department of Health and identifies medicines considered essential for addressing "
            "priority health conditions. EML medicines receive priority regulatory review and are "
            "subject to price regulation under the National Health Insurance framework. LASA "
            "risks involving EML medicines (e.g., amoxicillin, metformin, atenolol, cotrimoxazole) "
            "are treated with higher urgency because of their widespread use in public-sector "
            "facilities where pharmacist oversight may be limited. Any new product competing with "
            "an EML medicine should demonstrate clear visual and phonetic differentiation."
        ),
        "tags": ["essential-medicines", "eml", "south-africa", "nhi", "public-sector"],
    },
    {
        "id": "high_alert_medications",
        "title": "High-Alert Medications and LASA Risk",
        "content": (
            "High-alert medications are drugs with a high risk of causing significant patient harm "
            "if used in error. ISMP (Institute for Safe Medication Practices) and WHO classify these "
            "as requiring additional safeguards. Examples: anticoagulants (warfarin, heparin), "
            "concentrated electrolytes (KCl), insulin, neuromuscular blocking agents, opioids, "
            "cytotoxic agents, and methotrexate. Regulators apply stricter LASA scrutiny to "
            "applications for high-alert drug classes. Names for insulin products, for example, "
            "must clearly differentiate the analogue type (e.g., glargine vs detemir vs aspart). "
            "Packaging must use auxiliary labels for high-alert status."
        ),
        "tags": ["high-alert", "medication", "ismp", "insulin", "anticoagulant", "safety"],
    },
    {
        "id": "name_analysis_feature",
        "title": "Using PharmaGuard Name Analysis Feature",
        "content": (
            "The Name Analysis feature in PharmaGuard detects look-alike and sound-alike similarity "
            "between a proposed product name and a list of existing products. To use it: "
            "(1) Enter the proposed product name and description; "
            "(2) Add existing product names to compare against (click 'Add Product'); "
            "(3) Click 'Detect Similarity'. "
            "PharmaGuard computes phonetic similarity (Soundex, Jaro-Winkler), fuzzy string "
            "similarity (Levenshtein), and optional semantic similarity (sentence embeddings). "
            "Results show a risk level (low/medium/high) per product pair, a combined similarity "
            "score 0-100, and regulatory flags such as same active ingredient or same indication."
        ),
        "tags": ["pharma-guard", "name-analysis", "feature", "how-to", "user-guide"],
    },
    {
        "id": "packaging_analysis_feature",
        "title": "Using PharmaGuard Packaging Analysis Feature",
        "content": (
            "The Packaging Analysis feature compares two product packaging images side by side. "
            "To use it: (1) Upload images of both products (JPEG or PNG, max 10 MB each); "
            "(2) Optionally enter product names and descriptions to supplement OCR; "
            "(3) Click 'Compare Packaging'. "
            "PharmaGuard runs: OCR text extraction (identifying product name, ingredients, warnings), "
            "label compliance check (verifying all mandatory elements are present), visual similarity "
            "scoring (CLIP / ResNet50 / SSIM), and a comprehensive text comparison via AI. "
            "Results include compliance status for each product, visual similarity score, and "
            "an overall LASA risk assessment."
        ),
        "tags": ["pharma-guard", "packaging-analysis", "feature", "how-to", "user-guide"],
    },
    {
        "id": "product_classification_feature",
        "title": "Using PharmaGuard Product Classification Feature",
        "content": (
            "The Product Classification feature uses AI to classify a pharmaceutical product "
            "into a therapeutic category. Enter the product name and description; PharmaGuard "
            "returns: the therapeutic category (e.g., analgesic, antibiotic, antihypertensive), "
            "the regulatory class (OTC or prescription), and a confidence score. This helps "
            "identify which South African regulatory category guidelines apply to the product "
            "and which competing products in the same class should be included in LASA screening."
        ),
        "tags": ["pharma-guard", "classification", "feature", "how-to", "therapeutic-category"],
    },
    {
        "id": "surveillance_feature",
        "title": "PharmaGuard Surveillance Module",
        "content": (
            "The Surveillance module in PharmaGuard enables ongoing monitoring of the medicine "
            "register for new products that may create LASA conflicts with your existing portfolio. "
            "Set up watchlists for your registered products and receive alerts when new products "
            "with similar names or packaging enter the register. This is useful for post-marketing "
            "pharmacovigilance and supports regulatory requirements for manufacturers to monitor "
            "and report LASA-related medication errors in post-market surveillance (PMS) reports."
        ),
        "tags": ["pharma-guard", "surveillance", "monitoring", "pharmacovigilance", "post-market"],
    },
    {
        "id": "medication_error_reporting",
        "title": "Medication Error Reporting in South Africa",
        "content": (
            "In South Africa, medication errors including LASA-related incidents must be reported "
            "to the national medicines regulatory authority via the MedErr reporting system and to "
            "the Southern African Society of Clinical Pharmacology & Therapeutics (SASCPT). "
            "Manufacturers are required under GMP regulations to investigate LASA-related errors, "
            "implement corrective actions, and report through their Pharmacovigilance system. "
            "Healthcare facilities should report near-misses and actual errors to the regulatory "
            "authority's pharmacovigilance unit, which can require label or packaging changes "
            "if a pattern of LASA errors is identified post-approval."
        ),
        "tags": [
            "medication-error",
            "reporting",
            "mederr",
            "pharmacovigilance",
            "south-africa",
            "gmp",
        ],
    },
    {
        "id": "generic_substitution_sa",
        "title": "Generic Substitution and LASA Risk in South Africa",
        "content": (
            "South Africa's Medicines Act allows pharmacists to substitute a prescribed originator "
            "medicine with a generic equivalent (interchangeable multisource medicine, IMM). "
            "Generic names must be INN-based and cannot be confused with the originator brand. "
            "The regulatory authority maintains the IMM register. LASA risk is compounded in "
            "generic substitution when multiple generics of the same active ingredient have "
            "similar brand names — for example, multiple generics of amlodipine with names like "
            "'Amlo', 'Amloc', 'Amlosig', 'Amlodis'. Regulations require each new generic brand "
            "name to be clearly distinguishable from all other registered generics of the same molecule."
        ),
        "tags": ["generic", "substitution", "imm", "south-africa", "amlodipine"],
    },
    {
        "id": "dosage_form_similarity",
        "title": "Dosage Form Similarity as a LASA Risk Factor",
        "content": (
            "LASA risk is amplified when two products share similar names AND the same dosage "
            "form. South African regulations consider the following dosage form pairs as "
            "high-confusion contexts: tablets vs capsules (similar appearance when not labelled); "
            "oral solution vs syrup; immediate-release vs extended-release tablets (e.g., "
            "metformin 500 mg vs metformin XR 500 mg). Differentiation strategies include: "
            "different tablet colours per strength, shape coding (round vs oval vs oblong), "
            "distinct packaging colour per release type, and auxiliary 'XR', 'SR', 'LA' labels "
            "displayed prominently. Regulations require unambiguous differentiation between IR "
            "and modified-release versions."
        ),
        "tags": ["dosage-form", "tablet", "capsule", "extended-release", "lasa", "differentiation"],
    },
    {
        "id": "pharmacist_role_lasa",
        "title": "Pharmacist's Role in Preventing LASA Errors",
        "content": (
            "Pharmacists are the last line of defence against LASA medication errors at dispensing. "
            "Best practices recommended by the SA Pharmacy Council (SAPC): "
            "(1) Store LASA pairs in physically separate locations (not alphabetically adjacent); "
            "(2) Apply auxiliary 'LASA' alert stickers to high-risk pairs; "
            "(3) Use barcode scanning (not visual name reading) for all dispensing; "
            "(4) Conduct independent double-checks for high-alert LASA pairs; "
            "(5) Counsel patients verbally on the product identity at point of dispensing; "
            "(6) Use Tall Man lettering on pharmacy labels and shelf labels. "
            "PharmaGuard's reports can be used in pharmacy LASA training programs."
        ),
        "tags": ["pharmacist", "dispensing", "lasa", "sapc", "best-practices", "storage"],
    },
    {
        "id": "biosimilar_naming",
        "title": "Biosimilar Naming and LASA Risk",
        "content": (
            "Biologics and biosimilars present unique LASA challenges because INN-based naming "
            "with manufacturer suffixes (WHO's recommended 4-letter suffix system, e.g., "
            "adalimumab-atto) can itself create confusion. South Africa aligns with the WHO "
            "recommended framework for biosimilar naming. Brand names for biologics must not "
            "resemble the originator biologic brand (e.g., a biosimilar brand similar to "
            "'Humira' for adalimumab would be rejected). Biosimilar LASA screening must compare "
            "both the INN+suffix and the proposed brand name against all registered biologics."
        ),
        "tags": ["biosimilar", "biologic", "naming", "who", "suffix", "adalimumab"],
    },
    {
        "id": "clinical_risk_lasa",
        "title": "Clinical Consequences of LASA Errors",
        "content": (
            "LASA medication errors cause clinically significant patient harm. Common clinical "
            "consequences: (1) Paracetamol/acetaminophen overdose from doubling up on Panadol "
            "and Panado simultaneously; (2) Hypoglycaemia from insulin type confusion (e.g., "
            "Humalog vs Humulin); (3) Anticoagulant overdose from warfarin vs warfarin strength "
            "confusion; (4) Methotrexate weekly vs daily dosing errors due to LASA confusion "
            "with other DMARDs. The South African Medical Journal documents that LASA errors "
            "account for approximately 15% of all medication errors reported in South African "
            "hospitals. South Africa's regulatory LASA assessment framework aims to reduce these "
            "events at the registration stage."
        ),
        "tags": ["clinical", "harm", "error", "paracetamol", "insulin", "warfarin", "south-africa"],
    },
]
