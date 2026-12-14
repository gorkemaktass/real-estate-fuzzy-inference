"""
Generate the 9-slide English PowerPoint Presentation (16:9 widescreen, 10-minute timing)
for BIM466 Fuzzy Logic Project #14, complete with timed English speaker notes.
"""

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent.parent
RES_PATH = BASE_DIR / "outputs" / "results" / "experiment_results.json"
FIG_DIR = BASE_DIR / "outputs" / "figures"
PPTX_OUT = BASE_DIR / "BIM466_Project14_Presentation_Gorkem_Aktas.pptx"

# Color palette (clean executive navy + teal + warm coral)
C_NAVY = RGBColor(0x1B, 0x36, 0x5D)
C_TEAL = RGBColor(0x00, 0x7A, 0x7A)
C_CORAL = RGBColor(0xD9, 0x5F, 0x02)
C_DARK = RGBColor(0x1F, 0x29, 0x37)
C_MUTED = RGBColor(0x52, 0x60, 0x6D)
C_LIGHT = RGBColor(0xF1, 0xF5, 0xF9)
C_CARD = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_ACCENT_BG = RGBColor(0xE6, 0xF4, 0xF4)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def add_header(slide, title_text, slide_num, time_str):
    # Top navy banner
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_NAVY
    bar.line.fill.background()

    # Accent teal stripe under banner
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), Inches(13.333), Inches(0.06))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = C_TEAL
    stripe.line.fill.background()

    # Title text
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.16), Inches(10.5), Inches(0.65))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    # Timing badge
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.45), Inches(0.24), Inches(1.45), Inches(0.46))
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_TEAL
    badge.line.fill.background()
    btf = badge.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.text = f"Slide {slide_num}/9  |  {time_str}"
    bp.alignment = PP_ALIGN.CENTER
    bp.font.name = "Calibri"
    bp.font.size = Pt(11)
    bp.font.bold = True
    bp.font.color.rgb = C_WHITE

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "BİM466 Fuzzy Logic  •  Topic #14: Real Estate Price Prediction  •  Görkem Aktaş (13024469234)"
    fp.font.name = "Calibri"
    fp.font.size = Pt(10)
    fp.font.color.rgb = C_MUTED


def add_card(slide, left, top, width, height, title=None, fill=C_CARD, border=C_BORDER):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    box.line.color.rgb = border
    box.line.width = Pt(1.0)
    if title:
        tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.10), Inches(width - 0.36), Inches(0.36))
        p = tb.text_frame.paragraphs[0]
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = C_NAVY
    return box


def add_bullets(slide, left, top, width, height, items, font_size=14, space_after=7):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = "• " + lead + " "
            r1.font.name = "Calibri"
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = C_NAVY
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = "Calibri"
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = C_DARK
        else:
            r = p.add_run()
            r.text = "• " + item
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            r.font.color.rgb = C_DARK
    return tb


def add_table(slide, left, top, width, height, headers, rows, col_widths=None, font_size=12):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    if col_widths:
        for idx, cw in enumerate(col_widths):
            tbl.columns[idx].width = Inches(cw)
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.alignment = PP_ALIGN.CENTER
        p.font.name = "Calibri"
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = C_WHITE
    for i, row in enumerate(rows):
        bg = C_LIGHT if i % 2 == 1 else C_WHITE
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            p.font.name = "Calibri"
            p.font.size = Pt(font_size)
            p.font.color.rgb = C_DARK
    return shape


def set_notes(slide, text):
    notes = slide.notes_slide.notes_text_frame
    notes.text = text


def generate_presentation():
    with open(RES_PATH, "r", encoding="utf-8") as f:
        res = json.load(f)

    m_mam = res["metrics"]["Mamdani"]
    m_sug = res["metrics"]["Sugeno"]
    speedup = res["metrics"]["speedup_factor"]
    wk = res["worked_example"]
    ds = res["data_summary"]
    omfs = res["output_mfs"]
    op = omfs["percentiles"]
    sp_meta = res["sparse_rule_meta"]
    sp_rules = sp_meta["sparse_rules"]
    sp_short = ", ".join(f"R{sr['rule_id']} (Σw={sr['train_weight_sum']:.2f})" for sr in sp_rules)
    mae_imp = 100.0 * (m_mam["MAE"] - m_sug["MAE"]) / m_mam["MAE"]
    rmse_imp = 100.0 * (m_mam["RMSE"] - m_sug["RMSE"]) / m_mam["RMSE"]
    r2_diff = m_sug["R2"] - m_mam["R2"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Title and Team Members (0:30)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_NAVY
    bg.line.fill.background()

    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(5.35), Inches(13.333), Inches(0.10))
    accent.fill.solid()
    accent.fill.fore_color.rgb = C_TEAL
    accent.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.85), Inches(0.75), Inches(11.6), Inches(0.6))
    p = tb.text_frame.paragraphs[0]
    p.text = "BİM466 FUZZY LOGIC  •  COURSE PROJECT PRESENTATION"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x7F, 0xDB, 0xDA)

    tb2 = s1.shapes.add_textbox(Inches(0.85), Inches(1.55), Inches(11.6), Inches(2.2))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    p2.text = "Real Estate Price Prediction:\nMamdani vs. Zero-Order Sugeno FIS"
    p2.font.name = "Calibri"
    p2.font.size = Pt(42)
    p2.font.bold = True
    p2.font.color.rgb = C_WHITE

    p3 = tf2.add_paragraph()
    p3.space_before = Pt(14)
    p3.text = "Topic No. 14 — Dataset-Based Evaluation on UCI Real Estate Valuation Data Set (ID: 477)"
    p3.font.name = "Calibri"
    p3.font.size = Pt(18)
    p3.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # Bottom info cards
    info_items = [
        ("Student (Individual Project)", "Görkem Aktaş\nStudent ID: 13024469234"),
        ("Instructor", "Doç. Dr. Sevcan YILMAZ GÜNDÜZ"),
        ("Dataset & Date", "UCI Real Estate (n = 414)\n13.12.2026  |  Duration: 10 min"),
    ]
    for idx, (lbl, val) in enumerate(info_items):
        x0 = 0.85 + idx * 3.95
        card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x0), Inches(5.72), Inches(3.65), Inches(1.25))
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(0x24, 0x45, 0x73)
        card.line.color.rgb = C_TEAL
        card.line.width = Pt(1.2)
        ctb = s1.shapes.add_textbox(Inches(x0 + 0.18), Inches(5.82), Inches(3.3), Inches(1.05))
        ctf = ctb.text_frame
        ctf.word_wrap = True
        cp1 = ctf.paragraphs[0]
        cp1.text = lbl
        cp1.font.name = "Calibri"
        cp1.font.size = Pt(12)
        cp1.font.bold = True
        cp1.font.color.rgb = RGBColor(0x7F, 0xDB, 0xDA)
        cp2 = ctf.add_paragraph()
        cp2.space_before = Pt(4)
        cp2.text = val
        cp2.font.name = "Calibri"
        cp2.font.size = Pt(14)
        cp2.font.color.rgb = C_WHITE

    set_notes(s1, (
        "[0:00 - 0:30] Hello everyone, and thank you Professor Sevcan Yılmaz Gündüz. "
        "My name is Görkem Aktaş, student ID 13024469234. Today I will present my individual BIM466 Fuzzy Logic project "
        "on Topic 14: Real Estate Price Prediction, where I compare a Mamdani and a Zero-Order Sugeno Fuzzy Inference System "
        "on the official UCI Real Estate Valuation dataset."
    ))

    # =========================================================================
    # SLIDE 2: Problem and Objectives (0:45)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Problem Definition and Project Objectives", 2, "0:45")

    add_card(s2, 0.55, 1.25, 5.95, 5.55, "Why Fuzzy Logic for Real Estate Valuation?")
    add_bullets(s2, 0.78, 1.82, 5.45, 4.75, [
        ("Real-World Challenge:", "Property prices depend on gradual, overlapping factors—buyers think in terms like 'young building,' 'walking distance to metro,' and 'many nearby shops.'"),
        ("Limitation of Crisp Rules:", "Hard thresholds (e.g., 500 m = near, 501 m = far) cause unnatural price jumps."),
        ("Fuzzy Inference Advantage:", "Maps numerical features into overlapping linguistic terms (0–1) and produces smooth, transparent price estimates."),
        ("Core Research Question:", "Under identical inputs and rules, how do Mamdani and Zero-Order Sugeno trade off accuracy, speed, smoothness, and interpretability?"),
    ], font_size=14.5, space_after=11)

    add_card(s2, 6.82, 1.25, 5.95, 5.55, "Project Objectives & Fair Comparison Rules", fill=C_ACCENT_BG, border=C_TEAL)
    add_bullets(s2, 7.05, 1.82, 5.45, 4.75, [
        ("1. Rigorous Data Pipeline:", "Inspect missing values, outliers, correlations, and partition 70% Train (290) / 30% Test (124) with fixed seed 42 (zero leakage)."),
        ("2. Identical Antecedent Design:", "Build shared quantile-based input MFs and a complete 27-rule structure for both systems."),
        ("3. Dual FIS Implementation:", "Implement Mamdani (5 output sets, Centroid) and Zero-Order Sugeno (training-weighted constants) from scratch in Python."),
        ("4. Transparent Verification:", "Show every intermediate inference step on a real unseen test house and evaluate MAE, RMSE, R², execution time, and 3D surfaces."),
    ], font_size=14.5, space_after=11)

    set_notes(s2, (
        "[0:30 - 1:15] I chose this topic because house pricing is a real-world problem where people naturally think "
        "in fuzzy terms like 'close to the metro' or 'old building', and the dataset is clean and easy to interpret. "
        "Unlike crisp rules, fuzzy logic models these gradual changes smoothly. "
        "My main objective is to build Mamdani and Zero-Order Sugeno systems in Python with the same data split, "
        "input membership functions, and 27 rules, and compare their accuracy, speed, smoothness, and interpretability on unseen test homes."
    ))

    # =========================================================================
    # SLIDE 3: Dataset and Variables (1:00)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Dataset and Selected Variables", 3, "1:00")

    add_card(s3, 0.55, 1.25, 12.23, 1.35, "Official Dataset Source — UCI Real Estate Valuation (ID: 477)", fill=C_ACCENT_BG, border=C_TEAL)
    add_bullets(s3, 0.78, 1.72, 11.8, 0.85, [
        ("Source & License:", "Yeh & Hsu (2018), UCI ML Repository (DOI: 10.24432/C5J30W), CC BY 4.0  |  414 real residential sales in Sindian District, New Taipei City, Taiwan."),
        ("Data Quality:", "0 missing values, 0 duplicate rows, all numeric types. 37 upper-tail IQR outliers in DistanceToMRT (genuine suburbs) and 3 in HousePrice (1 extreme at 117.5)."),
    ], font_size=13.5, space_after=5)

    dfull = ds["desc_full"]
    corr = ds["correlations"]
    add_table(
        s3, 0.55, 2.82, 12.23, 2.65,
        ["Role", "Variable", "Unit", "Min", "Median", "Mean ± SD", "Max", "Pearson r (Y)"],
        [
            ["Input 1 (X2)", "House Age", "Years", f"{dfull['HouseAge']['min']:.1f}", f"{dfull['HouseAge']['median']:.1f}", f"{dfull['HouseAge']['mean']:.1f} ± {dfull['HouseAge']['std']:.1f}", f"{dfull['HouseAge']['max']:.1f}", f"{corr['HouseAge']:+.3f}"],
            ["Input 2 (X3)", "Distance to Nearest MRT", "Meters", f"{dfull['DistanceToMRT']['min']:.1f}", f"{dfull['DistanceToMRT']['median']:.1f}", f"{dfull['DistanceToMRT']['mean']:.1f} ± {dfull['DistanceToMRT']['std']:.1f}", f"{dfull['DistanceToMRT']['max']:.1f}", f"{corr['DistanceToMRT']:+.3f} (Strongest)"],
            ["Input 3 (X4)", "Number of Convenience Stores", "Count", f"{dfull['NumStores']['min']:.0f}", f"{dfull['NumStores']['median']:.0f}", f"{dfull['NumStores']['mean']:.2f} ± {dfull['NumStores']['std']:.2f}", f"{dfull['NumStores']['max']:.0f}", f"{corr['NumStores']:+.3f}"],
            ["Target (Y)", "Unit-Area House Price", "10k NTD/Ping", f"{dfull['HousePrice']['min']:.1f}", f"{dfull['HousePrice']['median']:.2f}", f"{dfull['HousePrice']['mean']:.2f} ± {dfull['HousePrice']['std']:.2f}", f"{dfull['HousePrice']['max']:.1f}", "1.000"],
        ],
        col_widths=[1.45, 2.85, 1.45, 0.9, 1.05, 1.75, 0.95, 1.83],
        font_size=12.5,
    )

    add_card(s3, 0.55, 5.68, 12.23, 1.25, "Key Domain Insights From Correlation Analysis")
    add_bullets(s3, 0.78, 6.12, 11.8, 0.75, [
        ("Transit Drives Value:", "Distance to MRT (r = -0.674) is the strongest driver; proximity to subway stations commands a sharp price premium."),
        ("Amenities & Depreciation:", "More convenience stores raise prices (r = +0.571), while older buildings gently depreciate (r = -0.211)."),
    ], font_size=13, space_after=4)

    set_notes(s3, (
        "[1:15 - 2:15] For this project, I used the official UCI Real Estate Valuation dataset by Yeh and Hsu, "
        "which includes 414 real housing sales from New Taipei City, Taiwan. The data is clean, with zero missing values "
        "and zero duplicate rows, though there are some suburban distance outliers and one extreme price record. "
        "Following the Topic 14 guidelines, I selected three numerical inputs—House Age, Distance to the Nearest MRT Station, "
        "and Number of Convenience Stores—to predict the unit-area house price. As the correlations show, distance to the MRT "
        "is the strongest factor at minus 0.67, convenience stores have a strong positive effect at plus 0.57, and older houses "
        "tend to be slightly cheaper at minus 0.21."
    ))

    # =========================================================================
    # SLIDE 4: Preprocessing and Fuzzification (1:15)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Preprocessing and Shared Fuzzification", 4, "1:15")

    add_card(s4, 0.55, 1.18, 12.23, 1.75, "Leakage-Free Partitioning & Exact Training-Quartile Membership Functions")
    add_bullets(s4, 0.78, 1.62, 11.8, 1.25, [
        ("Train / Test Split:", "70% Training (290 homes) / 30% Test (124 homes) using fixed random seed = 42. Test data was strictly isolated."),
        ("Zero Hand-Picked Knots:", "Every input breakpoint equals exact training quartiles (min, Q25, Q50, Q75, max)—e.g., MRT: 289.3 / 492.2 / 1455.8 m, avoiding >80% urban collapse under equal-width splits."),
        ("Ruspini Partition:", "Trapezoidal shoulders (Low, High) + central triangle (Medium) ensure membership degrees sum to 1.0 everywhere and naturally saturate suburban outliers."),
    ], font_size=12.8, space_after=4)

    s4.shapes.add_picture(str(FIG_DIR / "fig1_input_mfs.png"), Inches(0.55), Inches(3.05), width=Inches(12.23))

    set_notes(s4, (
        "[2:15 - 3:30] Next, I split the dataset into 70% training and 30% test data using a fixed random seed of 42. "
        "All model parameters were computed strictly from the training set without touching the test data. "
        "Instead of choosing thresholds by hand, I set every membership function breakpoint directly from the training "
        "quartiles—Q25, median, and Q75. This is crucial for MRT distance, which is heavily right-skewed; equal-width "
        "intervals would push most homes into the Low category. Using trapezoids at the edges and a triangle in the middle "
        "gives a complete Ruspini partition whose degrees always sum to 1, shared identically by both systems."
    ))

    # =========================================================================
    # SLIDE 5: Mamdani System (1:30)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "Mamdani Fuzzy Inference System", 5, "1:30")

    add_card(s5, 0.55, 1.18, 5.25, 5.75, f"Design, Operators & Worked Trace (#{wk['record_id']})")
    add_bullets(s5, 0.75, 1.66, 4.85, 5.15, [
        ("5 Percentile Output Sets:", f"Exact training percentiles (min={op['min']:.1f}, P10={op['p10']:.2f}, Q25={op['q25']:.2f}, Q50={op['q50']:.1f}, Q75={op['q75']:.2f}, P90={op['p90']:.1f}, P99={op['p99']:.2f})."),
        ("Complete 27-Rule Base:", f"Mapped to nearest output center via training weighted means ({27 - len(sp_rules)} rules) + training neighbor estimates (R9, R18)."),
        ("Explicit Operators:", "AND = min  |  Implication = min (clipping)  |  Aggregation = max  |  Defuzzification = Centroid (600-point grid)."),
        (f"Worked Trace (Test #{wk['record_id']}):", f"Inputs: Age={wk['HouseAge']:.1f} yrs, MRT={wk['DistanceToMRT']:.1f} m, Stores={wk['NumStores']} (Actual={wk['ActualPrice']:.2f})."),
        ("Step-by-Step Result:", f"{len(wk['mamdani_firing_rules'])} rules fire → max envelope → Centroid = {wk['mamdani_centroid_num']:.2f} / {wk['mamdani_centroid_den']:.2f} = {wk['mamdani_prediction']:.2f} (|Err|={abs(wk['ActualPrice']-wk['mamdani_prediction']):.2f})."),
    ], font_size=12.3, space_after=7)

    s5.shapes.add_picture(str(FIG_DIR / "fig4_mamdani_surfaces.png"), Inches(5.95), Inches(1.22), width=Inches(6.95))
    s5.shapes.add_picture(str(FIG_DIR / "fig2_mamdani_output_mfs.png"), Inches(6.65), Inches(4.22), width=Inches(5.55))

    set_notes(s5, (
        f"[3:30 - 5:00] In the Mamdani system, the output price is represented by five fuzzy sets—from Very Low to Very High—"
        f"derived directly from the training percentiles up to the 99th percentile, so the single extreme outlier does not skew the centroid. "
        f"Using all 27 rules, the system applies minimum for AND and clipping, maximum for aggregation, and Centroid defuzzification. "
        f"On our illustrative test example, Record {wk['record_id']}, eight rules fire and the centroid gives {wk['mamdani_prediction']:.2f} "
        f"compared to the actual price of {wk['ActualPrice']:.2f}. On the right, the 3D surfaces show realistic pricing trends, "
        f"along with a few flat stair-step plateaus from the five discrete output sets."
    ))

    # =========================================================================
    # SLIDE 6: Sugeno System (1:30)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Zero-Order Sugeno Fuzzy Inference System", 6, "1:30")

    add_card(s6, 0.55, 1.18, 5.25, 5.75, f"Consequents, Training Fit & Worked Trace (#{wk['record_id']})")
    add_bullets(s6, 0.75, 1.66, 4.85, 5.15, [
        ("Identical Antecedents:", "Exact same 3 inputs, quartile MFs, 27 IF-parts, and min firing strengths (w_k) as Mamdani."),
        ("Zero-Order Consequents:", "Each rule outputs one scalar price z_k = c_k (27 parameters vs. 108 in first-order → can reduce overfitting risk on n=290)."),
        ("Training-Only Fit:", f"c_k = Σ(w_ik·y_i)/Σ(w_ik) from 290 training homes. For {len(sp_rules)} low-support cells ({sp_short}), empirical Med→High store delta (+{sp_meta['empirical_med_to_high_stores_delta']:.2f}) is added to the populated neighbor."),
        ("Weighted Average Output:", "y* = Σ(w_k · c_k) / Σ(w_k) — no clipping, no area integration!"),
        (f"Worked Trace (Test #{wk['record_id']}):", f"Same {len(wk['sugeno_firing_rules'])} rules: Σw_k={wk['sugeno_sum_w']:.4f}, Σ(w_k·c_k)={wk['sugeno_sum_wc']:.4f} → y*={wk['sugeno_prediction']:.2f} vs. Actual {wk['ActualPrice']:.2f} (|Err|={abs(wk['ActualPrice']-wk['sugeno_prediction']):.2f}!)."),
    ], font_size=12.2, space_after=7)

    s6.shapes.add_picture(str(FIG_DIR / "fig5_sugeno_surfaces.png"), Inches(5.95), Inches(1.22), width=Inches(6.95))
    s6.shapes.add_picture(str(FIG_DIR / "fig8_worked_example_trace.png"), Inches(5.95), Inches(4.32), width=Inches(6.95))

    set_notes(s6, (
        f"[5:00 - 6:30] Our Zero-Order Sugeno system uses the exact same input membership functions and 27 rule antecedents as Mamdani. "
        f"The only difference is on the output side: each rule produces a single constant price instead of a fuzzy set. "
        f"Using only 27 parameters rather than 108 in a first-order model can reduce overfitting risk on our training set. "
        f"Twenty-five rules take their weighted training average directly, while the two low-support rules, R9 and R18, "
        f"use a training-based neighbor estimate. Defuzzification is simply a fast weighted average. "
        f"On the same illustrative test home, Record {wk['record_id']}, Sugeno predicts {wk['sugeno_prediction']:.2f} against "
        f"the actual {wk['ActualPrice']:.2f}, and as you can see on the right, its 3D surfaces are noticeably smoother."
    ))

    # =========================================================================
    # SLIDE 7: Experimental Results (2:00)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Experimental Results on Unseen Test Set (n = 124)", 7, "2:00")

    add_table(
        s7, 0.55, 1.18, 6.25, 2.05,
        ["Evaluation Metric", "Mamdani", "Zero-Order Sugeno"],
        [
            ["MAE (10k NTD/Ping)", f"{m_mam['MAE']:.4f}", f"{m_sug['MAE']:.4f}  (-{mae_imp:.1f}%)"],
            ["RMSE (10k NTD/Ping)", f"{m_mam['RMSE']:.4f}", f"{m_sug['RMSE']:.4f}  (-{rmse_imp:.1f}%)"],
            ["R squared (R²)", f"{m_mam['R2']:.4f}", f"{m_sug['R2']:.4f}  (+{r2_diff:.4f})"],
            ["Avg Execution Time (124 / 1)", f"{m_mam['total_test_ms']:.3f} / {m_mam['per_sample_ms']:.4f} ms", f"{m_sug['total_test_ms']:.3f} / {m_sug['per_sample_ms']:.4f} ms ({speedup:.1f}×)"],
        ],
        col_widths=[2.35, 1.85, 2.05],
        font_size=11.5,
    )

    # Highlighted sample table (5 representative samples from Table 7)
    rep = res["representative_10_samples"]
    pick = [rep[2], rep[4], rep[5], rep[6], rep[8]]
    pick_ids = ", ".join(f"#{int(r['RecordID'])}" for r in pick)
    add_table(
        s7, 7.00, 1.18, 5.78, 2.05,
        ["Test ID", "Actual", "Mamdani", "Sugeno", "Closer"],
        [
            [f"#{int(r['RecordID'])}", f"{r['HousePrice']:.1f}", f"{r['MamdaniPred']:.1f}", f"{r['SugenoPred']:.1f}",
             "Sugeno" if r["SugenoAbsErr"] <= r["MamdaniAbsErr"] else "Mamdani"]
            for r in pick
        ],
        col_widths=[1.05, 1.10, 1.25, 1.20, 1.18],
        font_size=11.5,
    )

    s7.shapes.add_picture(str(FIG_DIR / "fig6_actual_vs_predicted.png"), Inches(0.55), Inches(3.40), width=Inches(6.05))
    s7.shapes.add_picture(str(FIG_DIR / "fig7_residuals.png"), Inches(6.75), Inches(3.40), width=Inches(6.05))

    set_notes(s7, (
        f"[6:30 - 8:30] Here are the experimental results on all 124 unseen test homes. Zero-Order Sugeno beats Mamdani "
        f"on every single metric: MAE drops from {m_mam['MAE']:.2f} to {m_sug['MAE']:.2f}, RMSE is slightly lower, "
        f"R-squared rises to about {m_sug['R2']:.2f}, and execution time is more than ten times faster. "
        f"Looking at the Actual versus Predicted plots on the bottom left, both models follow the ideal diagonal well "
        f"in the main market range, with Sugeno staying noticeably tighter around the red line—while both systems cap out "
        f"on the few very expensive homes above 60. On the bottom right, the residual histogram includes all 124 test homes, "
        f"even the single extreme outlier. While Mamdani's average residual is slightly closer to zero, Sugeno has a tighter "
        f"error spread and clearly lower MAE and RMSE. Finally, the top-right table highlights several representative test homes "
        f"where Sugeno gets much closer to the actual price."
    ))

    # =========================================================================
    # SLIDE 8: Mamdani and Sugeno Comparison (1:00)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Comparative Analysis: Mamdani vs. Zero-Order Sugeno", 8, "1:00")

    add_table(
        s8, 0.55, 1.20, 12.23, 2.75,
        ["Dimension", "Mamdani FIS", "Zero-Order Sugeno FIS", "Advantage"],
        [
            ["Numerical Accuracy", f"MAE {m_mam['MAE']:.2f}, RMSE {m_mam['RMSE']:.2f}, R² {m_mam['R2']:.4f}; quantization loss from 5 output labels", f"MAE {m_sug['MAE']:.2f}, RMSE {m_sug['RMSE']:.2f}, R² {m_sug['R2']:.4f}; weighted training means for {27 - len(sp_rules)} rules + neighbor estimates for {' & '.join('R' + str(sr['rule_id']) for sr in sp_rules)}", "Sugeno"],
            ["Execution Time", f"{m_mam['total_test_ms']:.3f} ms (600-point clipping + max + centroid integral)", f"{m_sug['total_test_ms']:.3f} ms (direct weighted average inner product)", f"Sugeno ({speedup:.1f}×)"],
            ["Surface Smoothness", "Visible stair-step plateaus from discrete fuzzy sets & max aggregation", "Smooth, continuous transitions across all feature regions", "Sugeno"],
            ["Interpretability", "Highest — pure linguistic consequents ('Very High', 'Low')", "High — 27 clear scalar price constants (easier than 108 linear weights)", "Mamdani"],
        ],
        col_widths=[2.1, 4.35, 4.35, 1.43],
        font_size=12,
    )

    s8.shapes.add_picture(str(FIG_DIR / "fig9_metric_comparison.png"), Inches(1.15), Inches(4.15), width=Inches(11.0))

    set_notes(s8, (
        "[8:30 - 9:30] To summarize our comparison across four key dimensions: Zero-Order Sugeno leads in accuracy, "
        "speed, and surface smoothness, while Mamdani leads in linguistic interpretability. "
        "Sugeno is more accurate because Mamdani rounds 27 different market segments into just five linguistic labels, "
        "whereas Sugeno uses weighted training means for 25 rules and neighbor-based estimates for R9 and R18. "
        "It also runs over ten times faster since it skips centroid integration, and gives smoother surfaces. "
        "However, Mamdani remains easier for non-technical users to read because its rules use plain words like Low and Very High."
    ))

    # =========================================================================
    # SLIDE 9: Conclusion and Contributions (0:30)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Conclusion and Individual Contribution", 9, "0:30")

    add_card(s9, 0.55, 1.25, 12.23, 2.75, "Main Conclusions & System Suitability Recommendation", fill=C_ACCENT_BG, border=C_TEAL)
    add_bullets(s9, 0.78, 1.75, 11.8, 2.1, [
        ("Best System for Real Estate Valuation:", f"Zero-Order Sugeno FIS is more suitable — it achieves higher accuracy (MAE {m_sug['MAE']:.2f}, R² {m_sug['R2']:.4f}), smoother surfaces, and {speedup:.1f}× faster execution with only 27 intuitive parameters."),
        ("Role of Mamdani FIS:", "Provides an excellent transparent linguistic baseline when explaining pricing rules in plain language to buyers or agents."),
        ("Key Methodological Lesson:", "Deriving every MF knot and sparse-rule increment directly from training quantiles/pairs eliminated subjective manual tuning without test-data leakage."),
    ], font_size=14, space_after=8)

    add_table(
        s9, 0.55, 4.30, 12.23, 1.65,
        ["Student", "Student ID", "Completed Responsibilities", "Contribution"],
        [
            [
                "Görkem Aktaş\n(Individual Project)",
                "13024469234",
                "Dataset preprocessing & 70/30 split; quantile fuzzification; full Python Mamdani & Zero-Order Sugeno implementation; step-by-step worked trace; 3D surfaces & metrics; English PDF report & 9-slide presentation.",
                "100%",
            ]
        ],
        col_widths=[2.45, 1.85, 6.53, 1.40],
        font_size=12.5,
    )

    tb_end = s9.shapes.add_textbox(Inches(0.55), Inches(6.25), Inches(12.23), Inches(0.6))
    pe = tb_end.text_frame.paragraphs[0]
    pe.text = "Thank you for listening!  I am happy to answer any questions about the design, rules, or results."
    pe.alignment = PP_ALIGN.CENTER
    pe.font.name = "Calibri"
    pe.font.size = Pt(18)
    pe.font.bold = True
    pe.font.color.rgb = C_NAVY

    set_notes(s9, (
        "[9:30 - 10:00] In conclusion, for real estate price prediction where numerical accuracy, smooth surfaces, "
        "and fast execution matter most, Zero-Order Sugeno is the better choice. Mamdani still offers a clear, human-readable "
        "baseline when explaining rules in plain words. Using exact training quartiles also avoided arbitrary manual tuning "
        "without any test-data leakage. I completed all parts of this project individually—100% contribution. "
        "Thank you for listening, and I am happy to answer any questions."
    ))

    prs.save(str(PPTX_OUT))
    print(f"Presentation PPTX written to: {PPTX_OUT} (9 slides)")


if __name__ == "__main__":
    generate_presentation()
