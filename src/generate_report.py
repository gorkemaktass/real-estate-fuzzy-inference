"""
Generate the complete English PDF Report for BIM466 Fuzzy Logic Project #14
and the standalone 1-page Team Contribution Statement PDF.
"""

import json
from pathlib import Path

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = Path(__file__).resolve().parent.parent
RES_PATH = BASE_DIR / "outputs" / "results" / "experiment_results.json"
FIG_DIR = BASE_DIR / "outputs" / "figures"
PDF_OUT = BASE_DIR / "BIM466_Project14_Report_Gorkem_Aktas.pdf"
CONTRIB_PDF_OUT = BASE_DIR / "Team_Contribution_Statement.pdf"

# Register DejaVu Sans (full Turkish + Unicode math support inside sandbox)
MPL_FONT_DIR = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
pdfmetrics.registerFont(TTFont("DejaVu", str(MPL_FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(MPL_FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Italic", str(MPL_FONT_DIR / "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-BoldItalic", str(MPL_FONT_DIR / "DejaVuSans-BoldOblique.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuMono", str(MPL_FONT_DIR / "DejaVuSansMono.ttf")))
pdfmetrics.registerFontFamily(
    "DejaVu",
    normal="DejaVu",
    bold="DejaVu-Bold",
    italic="DejaVu-Italic",
    boldItalic="DejaVu-BoldItalic",
)

# Color palette
NAVY = colors.HexColor("#1B365D")
TEAL = colors.HexColor("#007A7A")
DARK_TEXT = colors.HexColor("#1F2937")
MUTED = colors.HexColor("#52606D")
LIGHT_BG = colors.HexColor("#F1F5F9")
ALT_ROW = colors.HexColor("#F8FAFC")
BORDER_COL = colors.HexColor("#CBD5E1")
ACCENT_BG = colors.HexColor("#E6F4F4")


def build_styles():
    styles = getSampleStyleSheet()
    s = {}
    s["body"] = ParagraphStyle(
        "Body", parent=styles["Normal"], fontName="DejaVu", fontSize=9.4,
        leading=13.4, textColor=DARK_TEXT, alignment=TA_JUSTIFY, spaceAfter=5,
    )
    s["body_left"] = ParagraphStyle(
        "BodyLeft", parent=s["body"], alignment=TA_LEFT,
    )
    s["h1"] = ParagraphStyle(
        "H1", parent=styles["Heading1"], fontName="DejaVu-Bold", fontSize=13.0,
        leading=17, textColor=NAVY, spaceBefore=10, spaceAfter=5, keepWithNext=True,
    )
    s["h2"] = ParagraphStyle(
        "H2", parent=styles["Heading2"], fontName="DejaVu-Bold", fontSize=10.6,
        leading=14, textColor=TEAL, spaceBefore=7, spaceAfter=3.5, keepWithNext=True,
    )
    s["caption"] = ParagraphStyle(
        "Caption", parent=s["body"], fontName="DejaVu-Italic", fontSize=8.3,
        leading=11, textColor=MUTED, alignment=TA_CENTER, spaceBefore=2, spaceAfter=7,
    )
    s["eq"] = ParagraphStyle(
        "Equation", parent=s["body"], fontName="DejaVu-Bold", fontSize=9.2,
        leading=13, textColor=NAVY, alignment=TA_CENTER, spaceBefore=3, spaceAfter=5,
    )
    s["bullet"] = ParagraphStyle(
        "Bullet", parent=s["body"], leftIndent=12, firstLineIndent=-8, spaceAfter=3,
    )
    s["tbl_hdr"] = ParagraphStyle(
        "TblHdr", parent=s["body"], fontName="DejaVu-Bold", fontSize=8.1,
        leading=10.2, textColor=colors.white, alignment=TA_CENTER, spaceAfter=0,
    )
    s["tbl_cell"] = ParagraphStyle(
        "TblCell", parent=s["body"], fontName="DejaVu", fontSize=7.9,
        leading=10.0, textColor=DARK_TEXT, alignment=TA_CENTER, spaceAfter=0,
    )
    s["tbl_cell_left"] = ParagraphStyle(
        "TblCellLeft", parent=s["tbl_cell"], alignment=TA_LEFT,
    )
    s["code"] = ParagraphStyle(
        "CodeBlock", fontName="DejaVuMono", fontSize=7.2, leading=9.2,
        textColor=DARK_TEXT, backColor=LIGHT_BG, leftIndent=6, rightIndent=6,
        spaceBefore=3, spaceAfter=6,
    )
    return s


def make_table(headers, rows, col_widths, s, left_cols=()):
    data = [[Paragraph(str(h), s["tbl_hdr"]) for h in headers]]
    for row in rows:
        data.append([
            Paragraph(str(cell), s["tbl_cell_left"] if j in left_cols else s["tbl_cell"])
            for j, cell in enumerate(row)
        ])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER_COL),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), ALT_ROW))
    t.setStyle(TableStyle(style))
    return t


def add_figure(path, width_cm, caption_text, s):
    img = Image(str(path))
    aspect = img.imageHeight / float(img.imageWidth)
    img.drawWidth = width_cm * cm
    img.drawHeight = width_cm * cm * aspect
    return KeepTogether([img, Paragraph(caption_text, s["caption"])])


def draw_header_footer(canvas, doc):
    page_num = canvas.getPageNumber()
    if page_num == 1:
        return  # Clean cover page
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(BORDER_COL)
    canvas.setLineWidth(0.5)
    canvas.line(2.0 * cm, h - 1.55 * cm, w - 2.0 * cm, h - 1.55 * cm)
    canvas.setFont("DejaVu", 7.8)
    canvas.setFillColor(MUTED)
    canvas.drawString(2.0 * cm, h - 1.38 * cm, "BİM466 Fuzzy Logic — Project #14: Real Estate Price Prediction")
    canvas.drawRightString(w - 2.0 * cm, h - 1.38 * cm, "Görkem Aktaş (13024469234)")
    canvas.line(2.0 * cm, 1.55 * cm, w - 2.0 * cm, 1.55 * cm)
    canvas.drawCentredString(w / 2.0, 1.12 * cm, f"Page {page_num}")
    canvas.restoreState()


def generate_report():
    with open(RES_PATH, "r", encoding="utf-8") as f:
        res = json.load(f)

    s = build_styles()
    ds = res["data_summary"]
    m_mam = res["metrics"]["Mamdani"]
    m_sug = res["metrics"]["Sugeno"]
    speedup = res["metrics"]["speedup_factor"]
    wk = res["worked_example"]
    env = res["environment"]
    imfs = res["input_mfs"]
    omfs = res["output_mfs"]
    sp_meta = res["sparse_rule_meta"]
    sp_rules = sp_meta["sparse_rules"]
    sp_ids_str = ", ".join(f"R{sr['rule_id']} (Σw = {sr['train_weight_sum']:.2f})" for sr in sp_rules)
    mae_imp_pct = 100.0 * (m_mam["MAE"] - m_sug["MAE"]) / m_mam["MAE"]
    rmse_imp_pct = 100.0 * (m_mam["RMSE"] - m_sug["RMSE"]) / m_mam["RMSE"]
    r2_diff = m_sug["R2"] - m_mam["R2"]

    story = []

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 1.6 * cm))
    story.append(Paragraph("BİM466 FUZZY LOGIC", ParagraphStyle(
        "CovCourse", fontName="DejaVu-Bold", fontSize=14, leading=18, textColor=TEAL, alignment=TA_CENTER
    )))
    story.append(Paragraph("COURSE PROJECT REPORT", ParagraphStyle(
        "CovSub", fontName="DejaVu", fontSize=11, leading=15, textColor=MUTED, alignment=TA_CENTER, spaceAfter=18
    )))
    story.append(HRFlowable(width="70%", thickness=2.0, color=NAVY, hAlign="CENTER", spaceAfter=20))
    story.append(Paragraph(
        "Real Estate Price Prediction:<br/>Dataset-Based Comparison of Mamdani &amp;<br/>Zero-Order Sugeno Fuzzy Inference Systems",
        ParagraphStyle("CovTitle", fontName="DejaVu-Bold", fontSize=18.5, leading=25, textColor=NAVY, alignment=TA_CENTER, spaceAfter=14)
    ))
    story.append(Paragraph(
        "Project Topic No. 14 — UCI Real Estate Valuation Data Set",
        ParagraphStyle("CovTopic", fontName="DejaVu-Italic", fontSize=11, leading=15, textColor=TEAL, alignment=TA_CENTER, spaceAfter=30)
    ))

    cover_rows = [
        ["Course Name & Code", "BİM466 Fuzzy Logic"],
        ["Project Topic", "No. 14 — Real Estate Price Prediction"],
        ["Submission Type", "Individual Project (100% Individual Contribution)"],
        ["Student Name", "Görkem Aktaş"],
        ["Student ID", "13024469234"],
        ["Instructor", "Doç. Dr. Sevcan YILMAZ GÜNDÜZ"],
        ["Dataset Source", "UCI Machine Learning Repository (Dataset ID: 477)"],
        ["Implementation Platform", f"Python {env['python_version']} (NumPy, Pandas, Matplotlib)"],
        ["Submission Date", "13.12.2026"],
    ]
    cov_tbl = Table(
        [[Paragraph(k, s["tbl_hdr"]), Paragraph(v, s["tbl_cell_left"])] for k, v in cover_rows],
        colWidths=[5.6 * cm, 9.6 * cm],
    )
    cov_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), NAVY),
        ("BACKGROUND", (1, 0), (1, -1), ALT_ROW),
        ("GRID", (0, 0), (-1, -1), 0.6, BORDER_COL),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(cov_tbl)
    story.append(Spacer(1, 2.2 * cm))
    story.append(Paragraph(
        "All source code, membership functions, rule bases, experimental figures, and analyses presented in this report were independently developed for BİM466 Fuzzy Logic.",
        ParagraphStyle("CovNote", fontName="DejaVu-Italic", fontSize=8.5, leading=12, textColor=MUTED, alignment=TA_CENTER)
    ))
    story.append(PageBreak())

    # =========================================================================
    # ABSTRACT (Strictly 150-200 words)
    # =========================================================================
    abstract_text = (
        "Real estate valuation is inherently uncertain because property prices depend on nonlinear, "
        "overlapping interactions among structural and locational attributes. This project designs, "
        "implements, and systematically compares a Mamdani Fuzzy Inference System (FIS) and a "
        "Zero-Order Sugeno (TSK) FIS for unit-area house price prediction using the public UCI "
        "Real Estate Valuation dataset (414 residential transactions from Sindian District, New "
        "Taipei City, Taiwan). Three numerical inputs—house age, distance to the nearest MRT "
        "station, and number of nearby convenience stores—predict unit-area house price. To ensure "
        "an unbiased comparison without data leakage, the dataset is partitioned into 70% training "
        "(290 samples) and 30% test (124 samples) sets using fixed random seed 42. Both systems "
        "share identical quantile-justified trapezoidal and triangular antecedent membership "
        "functions and identical antecedent structures across a complete 27-rule base. Mamdani "
        "employs five linguistic output sets with min-max inference and centroid defuzzification, "
        "whereas Zero-Order Sugeno assigns training-derived constant consequents combined via "
        "weighted averaging. Evaluated on the same 124 unseen test homes, Zero-Order Sugeno "
        f"outperforms Mamdani across every quantitative metric (MAE {m_sug['MAE']:.2f} vs. "
        f"{m_mam['MAE']:.2f}, RMSE {m_sug['RMSE']:.2f} vs. {m_mam['RMSE']:.2f}, R² "
        f"{m_sug['R2']:.4f} vs. {m_mam['R2']:.4f}) while running {speedup:.1f} times faster, "
        "whereas Mamdani offers superior linguistic interpretability."
    )
    wc = len(abstract_text.split())
    assert 150 <= wc <= 200, f"Abstract word count {wc} outside 150-200 range!"
    print(f"Abstract word count verified: {wc} words")

    story.append(Paragraph("Abstract", s["h1"]))
    story.append(Paragraph(abstract_text, s["body"]))
    story.append(Paragraph(
        "<b>Keywords:</b> Fuzzy Logic, Mamdani FIS, Zero-Order Sugeno FIS, Real Estate Price Prediction, Centroid Defuzzification, UCI Real Estate Valuation.",
        ParagraphStyle("Kw", parent=s["body"], fontSize=8.6, textColor=NAVY, spaceAfter=8),
    ))

    # =========================================================================
    # 1 INTRODUCTION
    # =========================================================================
    story.append(Paragraph("1 Introduction", s["h1"]))
    story.append(Paragraph(
        "Accurate estimation of residential property prices is a central problem in urban economics, "
        "mortgage underwriting, and municipal taxation. Unlike deterministic physical processes, "
        "housing prices reflect imprecise human perceptions such as whether a building is considered "
        "'relatively new,' 'within walking distance of public transit,' or 'located in a convenient "
        "neighborhood.' Classical crisp rule systems struggle with these gradual boundaries, whereas "
        "Fuzzy Inference Systems (FIS), founded on Zadeh's fuzzy set theory (Zadeh, 1965), represent "
        "continuous numerical variables through overlapping linguistic terms and human-readable "
        "IF–THEN rules.",
        s["body"],
    ))
    story.append(Paragraph(
        "Two principal FIS paradigms dominate engineering and decision-support applications: the "
        "<b>Mamdani</b> model (Mamdani &amp; Assilian, 1975), which uses fuzzy output sets and "
        "area-based defuzzification (typically Centroid), and the <b>Takagi–Sugeno–Kang (Sugeno)</b> "
        "model (Takagi &amp; Sugeno, 1985), which replaces fuzzy output sets with crisp constant "
        "(zero-order) or linear (first-order) consequent functions evaluated by a fast weighted "
        "average. Although both paradigms can share an identical antecedent structure, they exhibit "
        "distinct trade-offs in numerical accuracy, computational efficiency, response-surface "
        "smoothness, and linguistic interpretability.",
        s["body"],
    ))
    story.append(Paragraph("1.1 Project Objectives, Scope, and Limitations", s["h2"]))
    story.append(Paragraph(
        "The primary objective of this study is to design, implement, and rigorously compare a "
        "Mamdani FIS and a Zero-Order Sugeno FIS on the same real-world regression benchmark "
        "(Topic No. 14: Real Estate Price Prediction). Specifically, this project aims to: "
        "(i) perform thorough exploratory analysis and leakage-free preprocessing on the UCI Real "
        "Estate Valuation dataset; (ii) construct shared, training-justified antecedent membership "
        "functions for three numerical predictors and a complete 27-rule base; (iii) demonstrate "
        "every intermediate inference stage step by step on a real test sample; and (iv) evaluate "
        "both models under identical test conditions using MAE, RMSE, R², average execution time, "
        "3D control surfaces, and residual diagnostics.",
        s["body"],
    ))
    story.append(Paragraph(
        "<b>Scope and Limitations:</b> In strict compliance with project guidelines, exactly three "
        "numerical inputs are used (house age, MRT distance, and convenience store count). Other "
        "real-world price drivers—such as floor level, interior renovation quality, transaction "
        "date macroeconomic shifts, and exact spatial coordinates—are outside the three-input "
        "scope and naturally bound the maximum achievable R². Furthermore, the dataset contains "
        "414 transactions from a single Taiwanese district (Sindian), meaning learned rule "
        "consequents reflect local market pricing rather than universal global valuation.",
        s["body"],
    ))

    # =========================================================================
    # 2 DATASET DESCRIPTION
    # =========================================================================
    story.append(Paragraph("2 Dataset Description", s["h1"]))
    story.append(Paragraph(
        "This project utilizes the official <b>Real Estate Valuation Data Set</b> (Dataset ID: 477) "
        "from the UCI Machine Learning Repository, originally collected and published by Yeh and "
        "Hsu (2018; DOI: https://doi.org/10.24432/C5J30W). The dataset is distributed under the "
        "<b>Creative Commons Attribution 4.0 International (CC BY 4.0)</b> license for open academic "
        "and research use. It records <b>414 historical residential real estate transactions</b> in "
        "Sindian District, New Taipei City, Taiwan (August 2012 – July 2013).",
        s["body"],
    ))
    story.append(Paragraph(
        "The raw spreadsheet contains an index column (<i>No</i>), six numerical attributes "
        "(<i>X1 transaction date</i>, <i>X2 house age</i>, <i>X3 distance to the nearest MRT "
        "station</i>, <i>X4 number of convenience stores</i>, <i>X5 latitude</i>, <i>X6 "
        "longitude</i>), and one continuous numerical target (<i>Y house price of unit area</i>, "
        "expressed in 10,000 New Taiwan Dollars per Ping, where 1 Ping ≈ 3.3058 m²). Following the "
        "recommended variables for Topic No. 14, we select <b>X2 (HouseAge)</b>, <b>X3 "
        "(DistanceToMRT)</b>, and <b>X4 (NumStores)</b> as our three inputs and <b>Y (HousePrice)</b> "
        "as the numerical target.",
        s["body"],
    ))

    story.append(Paragraph("2.1 Data Quality, Outlier Analysis, and Descriptive Statistics", s["h2"]))
    story.append(Paragraph(
        "Systematic data quality inspection confirmed <b>zero missing values</b> across all 8 columns, "
        "<b>zero duplicate rows</b>, and purely numeric data types (<font name='DejaVuMono'>float64</font> "
        "and <font name='DejaVuMono'>int64</font>). Outlier screening was performed via the standard "
        "1.5× Interquartile Range (IQR) criterion. <i>HouseAge</i> and <i>NumStores</i> exhibit "
        "zero outliers. <i>DistanceToMRT</i> exhibits 37 upper-tail IQR outliers (&gt; 3,201.7 m, "
        "up to 6,488.0 m), which represent genuine suburban properties far from metro lines and "
        "exhibit strong right skewness (median 492.2 m vs. mean 1,083.9 m). <i>HousePrice</i> "
        "contains 3 upper-tail IQR outliers (&gt; 74.95): two high-value central residences "
        "(78.0 and 78.3) and one extreme transaction (Record #271 at 117.5, nearly 6 standard "
        "deviations above the mean). To maintain complete transparency and avoid biasing test "
        "evaluation, all 414 official records are retained in the dataset partition; Record #271 "
        "falls in the training set, and our quantile-based membership design prevents this single "
        "extreme value from distorting fuzzy partitions.",
        s["body"],
    ))

    dfull = ds["desc_full"]
    dtr = ds["desc_train"]
    dout = ds["outliers"]
    corr = ds["correlations"]
    stat_rows = [
        ["HouseAge (yrs)", "Full (n=414)", f"{dfull['HouseAge']['min']:.1f}", f"{dfull['HouseAge']['q25']:.2f}", f"{dfull['HouseAge']['median']:.2f}", f"{dfull['HouseAge']['mean']:.2f}", f"{dfull['HouseAge']['std']:.2f}", f"{dfull['HouseAge']['q75']:.2f}", f"{dfull['HouseAge']['max']:.1f}", f"{dout['HouseAge']['n_outliers']}", f"{corr['HouseAge']:+.3f}"],
        ["HouseAge (yrs)", "Train (n=290)", f"{dtr['HouseAge']['min']:.1f}", f"{dtr['HouseAge']['q25']:.2f}", f"{dtr['HouseAge']['median']:.2f}", f"{dtr['HouseAge']['mean']:.2f}", f"{dtr['HouseAge']['std']:.2f}", f"{dtr['HouseAge']['q75']:.2f}", f"{dtr['HouseAge']['max']:.1f}", "—", "—"],
        ["DistanceToMRT (m)", "Full (n=414)", f"{dfull['DistanceToMRT']['min']:.1f}", f"{dfull['DistanceToMRT']['q25']:.1f}", f"{dfull['DistanceToMRT']['median']:.1f}", f"{dfull['DistanceToMRT']['mean']:.1f}", f"{dfull['DistanceToMRT']['std']:.1f}", f"{dfull['DistanceToMRT']['q75']:.1f}", f"{dfull['DistanceToMRT']['max']:.1f}", f"{dout['DistanceToMRT']['n_outliers']}", f"{corr['DistanceToMRT']:+.3f}"],
        ["DistanceToMRT (m)", "Train (n=290)", f"{dtr['DistanceToMRT']['min']:.1f}", f"{dtr['DistanceToMRT']['q25']:.1f}", f"{dtr['DistanceToMRT']['median']:.1f}", f"{dtr['DistanceToMRT']['mean']:.1f}", f"{dtr['DistanceToMRT']['std']:.1f}", f"{dtr['DistanceToMRT']['q75']:.1f}", f"{dtr['DistanceToMRT']['max']:.1f}", "—", "—"],
        ["NumStores (count)", "Full (n=414)", f"{dfull['NumStores']['min']:.0f}", f"{dfull['NumStores']['q25']:.1f}", f"{dfull['NumStores']['median']:.1f}", f"{dfull['NumStores']['mean']:.2f}", f"{dfull['NumStores']['std']:.2f}", f"{dfull['NumStores']['q75']:.1f}", f"{dfull['NumStores']['max']:.0f}", f"{dout['NumStores']['n_outliers']}", f"{corr['NumStores']:+.3f}"],
        ["NumStores (count)", "Train (n=290)", f"{dtr['NumStores']['min']:.0f}", f"{dtr['NumStores']['q25']:.1f}", f"{dtr['NumStores']['median']:.1f}", f"{dtr['NumStores']['mean']:.2f}", f"{dtr['NumStores']['std']:.2f}", f"{dtr['NumStores']['q75']:.1f}", f"{dtr['NumStores']['max']:.0f}", "—", "—"],
        ["HousePrice (target)", "Full (n=414)", f"{dfull['HousePrice']['min']:.1f}", f"{dfull['HousePrice']['q25']:.2f}", f"{dfull['HousePrice']['median']:.2f}", f"{dfull['HousePrice']['mean']:.2f}", f"{dfull['HousePrice']['std']:.2f}", f"{dfull['HousePrice']['q75']:.2f}", f"{dfull['HousePrice']['max']:.1f}", f"{dout['HousePrice']['n_outliers']}", "1.000"],
        ["HousePrice (target)", "Train (n=290)", f"{dtr['HousePrice']['min']:.1f}", f"{dtr['HousePrice']['q25']:.2f}", f"{dtr['HousePrice']['median']:.2f}", f"{dtr['HousePrice']['mean']:.2f}", f"{dtr['HousePrice']['std']:.2f}", f"{dtr['HousePrice']['q75']:.2f}", f"{dtr['HousePrice']['max']:.1f}", "—", "—"],
    ]
    story.append(make_table(
        ["Variable", "Split", "Min", "Q25", "Med", "Mean", "SD", "Q75", "Max", "Out.", "r (Y)"],
        stat_rows,
        [2.75*cm, 1.85*cm, 1.15*cm, 1.28*cm, 1.28*cm, 1.45*cm, 1.38*cm, 1.42*cm, 1.45*cm, 1.15*cm, 1.45*cm],
        s, left_cols=(0, 1),
    ))
    story.append(Paragraph("Table 1: Descriptive statistics, IQR outlier counts, and Pearson correlations with HousePrice (full and training sets).", s["caption"]))

    story.append(Paragraph("2.2 Train–Test Partitioning Protocol", s["h2"]))
    story.append(Paragraph(
        "The 414 cleaned records were randomly shuffled using NumPy's deterministic generator "
        "(<font name='DejaVuMono'>default_rng(42)</font>) and divided into <b>70% training data "
        "(290 records)</b> and <b>30% test data (124 records)</b>. Both partitions were saved to "
        "disk prior to model construction. <b>All model parameters</b>—including universes of "
        "discourse, membership-function breakpoints, rule labels, and Zero-Order Sugeno consequent "
        "constants—were computed strictly from the 290 training records without using test data.",
        s["body"],
    ))

    # =========================================================================
    # 3 INPUT SELECTION AND FUZZIFICATION
    # =========================================================================
    story.append(Paragraph("3 Input Selection and Fuzzification", s["h1"]))
    story.append(Paragraph(
        "The three selected inputs capture the primary structural and locational determinants of "
        "urban housing value in Sindian District, supported directly by Pearson correlation "
        "analysis (Table 1):",
        s["body"],
    ))
    story.append(Paragraph(
        "• <b>Distance to Nearest MRT Station (<i>r</i> = −0.674):</b> The strongest predictor. "
        "Transit accessibility heavily commands a price premium in Taipei; increasing walking "
        "distance sharply reduces unit-area price.",
        s["bullet"],
    ))
    story.append(Paragraph(
        "• <b>Number of Convenience Stores (<i>r</i> = +0.571):</b> A direct proxy for neighborhood "
        "commercial density and walkability; more stores nearby strongly correlate with higher prices.",
        s["bullet"],
    ))
    story.append(Paragraph(
        "• <b>House Age (<i>r</i> = −0.211):</b> Captures structural depreciation. Newer buildings "
        "generally achieve higher prices, though older homes near metro hubs retain moderate value, "
        "creating a nonlinear interaction well suited for fuzzy rule modeling.",
        s["bullet"],
    ))

    story.append(Paragraph("3.1 Exact Training-Quantile Membership Functions", s["h2"]))
    q_age = imfs["HouseAge"]["quantiles"]
    q_mrt = imfs["DistanceToMRT"]["quantiles"]
    q_sto = imfs["NumStores"]["quantiles"]
    story.append(Paragraph(
        "Each input is partitioned into three linguistic terms—<b>Low</b>, <b>Medium</b>, and "
        "<b>High</b>—forming a complete <b>Ruspini partition</b> (membership degrees sum to 1.0 "
        "everywhere across the universe of discourse, guaranteeing every valid input fires at least "
        "one rule). <b>Trapezoidal shoulder functions</b> are used for Low and High so extreme "
        f"values (e.g., suburban MRT distances between {q_mrt['q75']:.2f} m and {q_mrt['max']:.2f} m) "
        "maintain full membership (μ = 1.0) without collapsing, while a <b>triangular function</b> "
        "models the intermediate Medium region with a crisp peak.",
        s["body"],
    ))
    story.append(Paragraph(
        "To eliminate arbitrary hand-picked thresholds, every breakpoint is set programmatically to "
        "the <b>exact training-set quartiles (min, Q25, Q50/Median, Q75, max)</b>: "
        "Low = trap(min, min, Q25, Q50), Medium = tri(Q25, Q50, Q75), and High = trap(Q50, Q75, "
        "max, max). Because <i>DistanceToMRT</i> is strongly right-skewed (training median "
        f"{q_mrt['q50']:.2f} m vs. maximum {q_mrt['max']:.2f} m), naive equal-width intervals would "
        "compress over 80% of homes into 'Low' and destroy resolution near subway stations. Exact "
        f"training quartiles ({q_mrt['q25']:.2f} m, {q_mrt['q50']:.2f} m, {q_mrt['q75']:.2f} m) "
        "preserve fine resolution in the dense urban core while cleanly saturating remote suburban "
        "distances. These exact antecedent MFs are shared identically by Mamdani and Sugeno.",
        s["body"],
    ))

    def fmt_p(p):
        return "[" + ", ".join(f"{v:.2f}" if abs(v - round(v)) > 1e-6 else f"{v:.1f}" for v in p) + "]"

    imf_rows = [
        ["HouseAge", f"[{q_age['min']:.1f}, {q_age['max']:.1f}] yrs", "Low (Young)", "Trapezoidal", fmt_p(imfs["HouseAge"]["terms"]["Low"]["params"]), f"Exact train (min, Q25={q_age['q25']:.2f}, Q50={q_age['q50']:.2f})"],
        ["HouseAge", f"[{q_age['min']:.1f}, {q_age['max']:.1f}] yrs", "Medium", "Triangular", fmt_p(imfs["HouseAge"]["terms"]["Medium"]["params"]), f"Exact train (Q25, Q50={q_age['q50']:.2f}, Q75={q_age['q75']:.2f})"],
        ["HouseAge", f"[{q_age['min']:.1f}, {q_age['max']:.1f}] yrs", "High (Old)", "Trapezoidal", fmt_p(imfs["HouseAge"]["terms"]["High"]["params"]), f"Exact train (Q50, Q75={q_age['q75']:.2f}, max)"],
        ["DistanceToMRT", f"[{q_mrt['min']:.2f}, {q_mrt['max']:.2f}] m", "Low (Near)", "Trapezoidal", fmt_p(imfs["DistanceToMRT"]["terms"]["Low"]["params"]), f"Exact train (min, Q25={q_mrt['q25']:.2f}, Q50={q_mrt['q50']:.2f})"],
        ["DistanceToMRT", f"[{q_mrt['min']:.2f}, {q_mrt['max']:.2f}] m", "Medium", "Triangular", fmt_p(imfs["DistanceToMRT"]["terms"]["Medium"]["params"]), f"Exact train (Q25, Q50={q_mrt['q50']:.2f}, Q75={q_mrt['q75']:.2f})"],
        ["DistanceToMRT", f"[{q_mrt['min']:.2f}, {q_mrt['max']:.2f}] m", "High (Far)", "Trapezoidal", fmt_p(imfs["DistanceToMRT"]["terms"]["High"]["params"]), f"Exact train (Q50, Q75={q_mrt['q75']:.2f}, max)"],
        ["NumStores", f"[{q_sto['min']:.1f}, {q_sto['max']:.1f}]", "Low (Few)", "Trapezoidal", fmt_p(imfs["NumStores"]["terms"]["Low"]["params"]), f"Exact train (min, Q25={q_sto['q25']:.1f}, Q50={q_sto['q50']:.1f})"],
        ["NumStores", f"[{q_sto['min']:.1f}, {q_sto['max']:.1f}]", "Medium", "Triangular", fmt_p(imfs["NumStores"]["terms"]["Medium"]["params"]), f"Exact train (Q25, Q50={q_sto['q50']:.1f}, Q75={q_sto['q75']:.1f})"],
        ["NumStores", f"[{q_sto['min']:.1f}, {q_sto['max']:.1f}]", "High (Many)", "Trapezoidal", fmt_p(imfs["NumStores"]["terms"]["High"]["params"]), f"Exact train (Q50, Q75={q_sto['q75']:.1f}, max)"],
    ]
    story.append(make_table(
        ["Input Variable", "Universe (Train)", "Term", "MF Type", "Exact Parameters", "Training Quartile Rule"],
        imf_rows,
        [2.5*cm, 2.75*cm, 1.8*cm, 2.05*cm, 4.1*cm, 3.4*cm],
        s, left_cols=(0, 2, 5),
    ))
    story.append(Paragraph("Table 2: Shared antecedent membership function parameters derived directly from exact training-set quartiles (n = 290).", s["caption"]))
    story.append(add_figure(FIG_DIR / "fig1_input_mfs.png", 16.0, "Figure 1: Shared input membership functions for House Age, Distance to MRT, and Number of Convenience Stores.", s))

    # =========================================================================
    # 4 MAMDANI FUZZY INFERENCE SYSTEM
    # =========================================================================
    op = omfs["percentiles"]
    story.append(Paragraph("4 Mamdani Fuzzy Inference System", s["h1"]))
    story.append(Paragraph(
        "The Mamdani FIS maps fuzzified inputs through 27 linguistic IF–THEN rules onto five "
        "overlapping fuzzy output sets representing <i>Unit-Area House Price</i>: <b>Very Low</b>, "
        "<b>Low</b>, <b>Medium</b>, <b>High</b>, and <b>Very High</b> (exceeding the minimum "
        "three-set requirement to improve numerical resolution). Every output knot is derived "
        f"programmatically from the exact training price percentiles (min = {op['min']:.2f}, "
        f"P10 = {op['p10']:.2f}, Q25 = {op['q25']:.2f}, Q50 = {op['q50']:.2f}, Q75 = {op['q75']:.2f}, "
        f"P90 = {op['p90']:.2f}, P99 = {op['p99']:.2f}). Setting the upper bound at the training "
        f"99th percentile ({op['p99']:.2f}) provides a principled, data-driven cutoff that prevents "
        "the single extreme training anomaly (Record #271 at 117.5) from distorting centroid "
        "integration for normal properties.",
        s["body"],
    ))

    omf_rows = [
        ["Very Low", "Trapezoidal", fmt_p(omfs["terms"]["Very Low"]["params"]), f"{op['p10']:.2f}", "Exact train (min, min, P10, Q25)"],
        ["Low", "Triangular", fmt_p(omfs["terms"]["Low"]["params"]), f"{op['q25']:.2f}", "Exact train (P10, Q25, Q50)"],
        ["Medium", "Triangular", fmt_p(omfs["terms"]["Medium"]["params"]), f"{op['q50']:.2f}", "Exact train (Q25, Q50, Q75)"],
        ["High", "Triangular", fmt_p(omfs["terms"]["High"]["params"]), f"{op['q75']:.2f}", "Exact train (Q50, Q75, P90)"],
        ["Very High", "Trapezoidal", fmt_p(omfs["terms"]["Very High"]["params"]), f"{op['p90']:.2f}", "Exact train (Q75, P90, P99, P99)"],
    ]
    story.append(make_table(
        ["Output Term", "MF Type", "Exact Parameters", "Ref. Center", "Training Percentile Derivation"],
        omf_rows,
        [2.1*cm, 2.1*cm, 4.5*cm, 1.9*cm, 5.4*cm],
        s, left_cols=(0, 4),
    ))
    story.append(Paragraph("Table 3: Mamdani output fuzzy sets derived from exact training-set price percentiles (10,000 NTD/Ping).", s["caption"]))
    story.append(add_figure(FIG_DIR / "fig2_mamdani_output_mfs.png", 12.2, "Figure 2: Mamdani output membership functions across the unit-area house price universe.", s))

    story.append(Paragraph("4.1 Inference Operators, Rule Base, and System Architecture", s["h2"]))
    story.append(Paragraph(
        "The complete <b>27-rule base</b> (3³ combinations of Age × MRT × Stores) was constructed "
        "exclusively from the training data by mapping each rule's training-weighted average price "
        "to its nearest output linguistic center (Appendix A lists all 27 rules). Only two low-support "
        f"combinations—{sp_ids_str}, where remote suburban homes rarely have 6+ convenience stores—"
        f"fall below the Σw = {sp_meta['support_threshold']} support threshold and receive a "
        "training-derived neighbor estimate (Section 5.1). The Mamdani inference operators are "
        "explicitly defined as:",
        s["body"],
    ))
    story.append(Paragraph(
        "• <b>Logical AND (t-norm):</b> Minimum — w<sub>k</sub> = min(μ<sub>Age</sub>, μ<sub>MRT</sub>, μ<sub>Stores</sub>)<br/>"
        "• <b>Implication:</b> Minimum clipping — μ'<sub>k</sub>(y) = min(w<sub>k</sub>, μ<sub>Out,k</sub>(y))<br/>"
        "• <b>Aggregation:</b> Maximum union — μ<sub>agg</sub>(y) = max<sub>k=1..27</sub> μ'<sub>k</sub>(y)<br/>"
        "• <b>Defuzzification:</b> Centroid (Center of Gravity) discretized over 600 uniform points:",
        s["bullet"],
    ))
    story.append(Paragraph("y*<sub>Mamdani</sub> = Σ<sub>j=1..600</sub> [ y<sub>j</sub> · μ<sub>agg</sub>(y<sub>j</sub>) ] / Σ<sub>j=1..600</sub> μ<sub>agg</sub>(y<sub>j</sub>)", s["eq"]))
    story.append(add_figure(FIG_DIR / "fig3_system_diagrams.png", 15.8, "Figure 3: Architectural block diagrams of the Mamdani (top) and Zero-Order Sugeno (bottom) fuzzy inference systems.", s))
    story.append(add_figure(FIG_DIR / "fig4_mamdani_surfaces.png", 16.0, "Figure 4: Mamdani 3D input–output response surfaces: (left) Age vs. MRT (Stores = 4); (right) MRT vs. Stores (Age = 16.2 yrs).", s))

    story.append(Paragraph(f"4.2 Step-by-Step Mamdani Inference Trace (Test Record #{wk['record_id']})", s["h2"]))
    story.append(Paragraph(
        f"To transparently verify every computational stage, we trace an illustrative unseen test "
        f"house (<b>Test Record #{wk['record_id']}</b>) selected from the mid-market test partition "
        f"because all three inputs intersect two membership functions (triggering all 8 rules) and "
        f"it exhibits a clear, low-error illustration (note that its individual error is not "
        f"intended to represent the overall test-set MAE of {m_sug['MAE']:.2f}). Its crisp inputs "
        f"are <b>HouseAge = {wk['HouseAge']:.1f} yrs</b>, <b>DistanceToMRT = {wk['DistanceToMRT']:.2f} m</b>, "
        f"and <b>NumStores = {wk['NumStores']}</b> (actual unit-area price = <b>{wk['ActualPrice']:.2f}</b>):",
        s["body"],
    ))
    mem = wk["memberships"]
    story.append(Paragraph(
        f"<b>Step 1 &amp; 2 — Crisp Inputs &amp; Fuzzification:</b><br/>"
        f"• HouseAge = {wk['HouseAge']:.1f} yrs → μ<sub>Low</sub> = {mem['HouseAge']['Low']:.4f}, "
        f"μ<sub>Medium</sub> = {mem['HouseAge']['Medium']:.4f}, μ<sub>High</sub> = {mem['HouseAge']['High']:.4f}<br/>"
        f"• DistanceToMRT = {wk['DistanceToMRT']:.2f} m → μ<sub>Low</sub> = {mem['DistanceToMRT']['Low']:.4f}, "
        f"μ<sub>Medium</sub> = {mem['DistanceToMRT']['Medium']:.4f}, μ<sub>High</sub> = {mem['DistanceToMRT']['High']:.4f}<br/>"
        f"• NumStores = {wk['NumStores']} → μ<sub>Low</sub> = {mem['NumStores']['Low']:.4f}, "
        f"μ<sub>Medium</sub> = {mem['NumStores']['Medium']:.4f}, μ<sub>High</sub> = {mem['NumStores']['High']:.4f}",
        s["bullet"],
    ))
    story.append(Paragraph(
        f"<b>Step 3, 4 &amp; 5 — Firing Rules, Firing Strengths (min), and Clipped Fuzzy Outputs:</b> "
        f"Because each input intersects two membership functions, exactly 2³ = <b>{len(wk['mamdani_firing_rules'])} rules</b> "
        f"fire (the remaining 19 rules evaluate to zero):",
        s["body"],
    ))
    mam_trace_rows = []
    agg_peaks = {}
    for fr in wk["mamdani_firing_rules"]:
        lbl = fr["mamdani_output"]
        agg_peaks[lbl] = max(agg_peaks.get(lbl, 0.0), fr["firing_strength"])
        mam_trace_rows.append([
            f"R{fr['rule_id']}",
            f"Age={fr['age_term']} ({fr['mu_age']:.3f}) ∧ MRT={fr['mrt_term']} ({fr['mu_mrt']:.3f}) ∧ Sto={fr['stores_term']} ({fr['mu_stores']:.3f})",
            f"{fr['firing_strength']:.4f}",
            f"{fr['mamdani_output']} clipped at {fr['firing_strength']:.4f}",
        ])
    story.append(make_table(
        ["Rule", "Antecedent Evaluation (Inputs & Membership Degrees)", "Firing w_k", "Mamdani Fuzzy Output"],
        mam_trace_rows,
        [1.3*cm, 7.6*cm, 2.0*cm, 4.2*cm],
        s, left_cols=(1, 3),
    ))
    story.append(Paragraph(f"Table 4: Step-by-step Mamdani rule firing and clipping trace for unseen Test Record #{wk['record_id']}.", s["caption"]))
    peaks_str = ", ".join(f"<i>{lbl}</i> (max {val:.4f})" for lbl, val in agg_peaks.items())
    story.append(Paragraph(
        f"<b>Step 6 &amp; 7 — Aggregation (max) &amp; Centroid Defuzzification:</b> Taking the maximum "
        f"envelope across all {len(wk['mamdani_firing_rules'])} clipped curves yields active peaks for "
        f"{peaks_str}, plotted in Figure 8 (left). Evaluating the discrete Centroid formula over the "
        f"600-point output grid gives:",
        s["body"],
    ))
    story.append(Paragraph(
        f"y*<sub>Mamdani</sub> = Σ [ y<sub>j</sub> · μ<sub>agg</sub>(y<sub>j</sub>) ] / Σ μ<sub>agg</sub>(y<sub>j</sub>) "
        f"= {wk['mamdani_centroid_num']:.4f} / {wk['mamdani_centroid_den']:.4f} "
        f"= {wk['mamdani_prediction']:.4f} ≈ <b>{wk['mamdani_prediction']:.2f}</b>",
        s["eq"],
    ))
    story.append(Paragraph(
        f"This yields an absolute error of <b>{abs(wk['ActualPrice'] - wk['mamdani_prediction']):.2f}</b> "
        f"compared with the actual price of {wk['ActualPrice']:.2f} (10k NTD/Ping).",
        s["body"],
    ))

    # =========================================================================
    # 5 SUGENO FUZZY INFERENCE SYSTEM
    # =========================================================================
    story.append(Paragraph("5 Sugeno Fuzzy Inference System", s["h1"]))
    story.append(Paragraph(
        "To guarantee an apples-to-apples comparison, our <b>Zero-Order Sugeno (TSK) FIS</b> "
        "(architectural block diagram in <b>Figure 3, bottom</b>) uses the <b>exact same three "
        "inputs, exact same antecedent membership functions (Table 2), exact same 27 rule "
        "antecedents, and exact same min t-norm</b> as Mamdani. The sole architectural difference "
        "lies in the consequent and defuzzification mechanism: instead of fuzzy output sets, each "
        "rule <i>k</i> produces a crisp constant singleton <b>z<sub>k</sub> = c<sub>k</sub></b>.",
        s["body"],
    ))
    story.append(Paragraph(
        "<b>Why Zero-Order Sugeno?</b> With 290 training observations, a 27-rule First-Order Sugeno "
        "model requires fitting 27 × 4 = 108 regression coefficients, elevating overfitting risk in "
        "low-support cells. By contrast, Zero-Order Sugeno estimates only <b>27 transparent scalar "
        "constants</b>—each directly interpretable as the expected unit-area price of homes matching "
        "rule <i>k</i>—while retaining rapid weighted-average inference.",
        s["body"],
    ))

    story.append(Paragraph("5.1 Training-Only Parameter Determination &amp; Inference", s["h2"]))
    story.append(Paragraph(
        "Each rule consequent constant <i>c<sub>k</sub></i> is calculated strictly from the 290 "
        "training samples as the firing-strength-weighted mean of observed house prices:",
        s["body"],
    ))
    story.append(Paragraph(
        "c<sub>k</sub> = Σ<sub>i=1..290</sub> [ w<sub>i,k</sub> · y<sub>i</sub> ] / Σ<sub>i=1..290</sub> w<sub>i,k</sub>  (if Σ w<sub>i,k</sub> &gt; 0.5)",
        s["eq"],
    ))
    sp_detail = "; ".join(
        f"R{sr['rule_id']} {sr['antecedent']} (Σw = {sr['train_weight_sum']:.2f}): "
        f"c<sub>R{sr['neighbor_rule_id']}</sub> ({sr['neighbor_c']:.2f}) + {sr['empirical_delta']:.3f} = {sr['fallback_c']:.2f}"
        for sr in sp_rules
    )
    story.append(Paragraph(
        f"For the {len(sp_rules)} low-support rules falling below Σw<sub>i,k</sub> ≤ {sp_meta['support_threshold']} "
        f"({sp_ids_str}), a purely data-driven neighbor fallback is applied with zero ad-hoc constants: "
        f"we first compute the empirical average training price increment when <i>NumStores</i> moves "
        f"from <i>Medium</i> to <i>High</i> across all {sp_meta['n_populated_pairs_for_delta']} populated "
        f"(Age, MRT) training pairs, obtaining <b>Δ<sub>Med→High</sub> = +{sp_meta['empirical_med_to_high_stores_delta']:.3f}</b>. "
        f"Each sparse rule then adds this empirical increment to its populated <i>Stores = Medium</i> "
        f"neighbor: {sp_detail}. At inference time, the crisp prediction is computed directly by the "
        f"normalized weighted average:",
        s["body"],
    ))
    story.append(Paragraph(
        "y*<sub>Sugeno</sub> = Σ<sub>k=1..27</sub> [ w<sub>k</sub> · c<sub>k</sub> ] / Σ<sub>k=1..27</sub> w<sub>k</sub>",
        s["eq"],
    ))
    story.append(add_figure(FIG_DIR / "fig5_sugeno_surfaces.png", 16.0, "Figure 5: Zero-Order Sugeno 3D input–output response surfaces: (left) Age vs. MRT (Stores = 4); (right) MRT vs. Stores (Age = 16.2 yrs).", s))

    story.append(Paragraph(f"5.2 Step-by-Step Sugeno Inference Trace (Test Record #{wk['record_id']})", s["h2"]))
    story.append(Paragraph(
        f"Evaluating the identical unseen <b>Test Record #{wk['record_id']}</b> produces the exact "
        f"same {len(wk['sugeno_firing_rules'])} firing rules and firing strengths <i>w<sub>k</sub></i> "
        f"as Section 4.2, but now each rule contributes its training-derived constant <i>c<sub>k</sub></i>:",
        s["body"],
    ))
    sug_trace_rows = []
    for fr in wk["sugeno_firing_rules"]:
        sug_trace_rows.append([
            f"R{fr['rule_id']}",
            f"({fr['age_term']}, {fr['mrt_term']}, {fr['stores_term']})",
            f"{fr['firing_strength']:.4f}",
            f"{fr['sugeno_c']:.2f}",
            f"{fr['weighted_output']:.4f}",
        ])
    sug_trace_rows.append([
        "<b>Total</b>", f"<b>Sum over {len(wk['sugeno_firing_rules'])} firing rules</b>", f"<b>{wk['sugeno_sum_w']:.4f}</b>", "—", f"<b>{wk['sugeno_sum_wc']:.4f}</b>"
    ])
    story.append(make_table(
        ["Rule", "Antecedent (Age, MRT, Stores)", "Firing w_k", "Constant c_k", "w_k × c_k"],
        sug_trace_rows,
        [1.8*cm, 5.2*cm, 2.5*cm, 2.7*cm, 2.9*cm],
        s, left_cols=(1,),
    ))
    story.append(Paragraph(f"Table 5: Step-by-step Zero-Order Sugeno calculation for unseen Test Record #{wk['record_id']} (totals and final ratio computed from full-precision values prior to 4-decimal display rounding).", s["caption"]))
    story.append(Paragraph(
        f"<b>Weighted Average Result:</b> y*<sub>Sugeno</sub> = {wk['sugeno_sum_wc']:.4f} / "
        f"{wk['sugeno_sum_w']:.4f} = {wk['sugeno_prediction']:.4f} ≈ <b>{wk['sugeno_prediction']:.2f}</b> "
        f"(10k NTD/Ping), differing from the actual price ({wk['ActualPrice']:.2f}) by only <b>"
        f"{abs(wk['ActualPrice'] - wk['sugeno_prediction']):.2f}</b>—substantially closer than "
        f"Mamdani's {wk['mamdani_prediction']:.2f}. Figure 8 visualizes both defuzzification "
        f"mechanisms side by side.",
        s["body"],
    ))
    story.append(add_figure(FIG_DIR / "fig8_worked_example_trace.png", 16.0, f"Figure 8: Side-by-side step-by-step defuzzification trace on Test Record #{wk['record_id']} for Mamdani (left) and Zero-Order Sugeno (right).", s))

    # =========================================================================
    # 6 EXPERIMENTAL DESIGN
    # =========================================================================
    story.append(Paragraph("6 Experimental Design", s["h1"]))
    story.append(Paragraph(
        f"All data preprocessing, fuzzy inference engines, benchmarking, and plotting were "
        f"implemented from scratch in <b>Python {env['python_version']}</b> using <b>NumPy "
        f"{env['numpy_version']}</b>, <b>Pandas {env['pandas_version']}</b>, and <b>Matplotlib "
        f"{env['matplotlib_version']}</b> on {env['os']} ({env['processor']}). Writing the engines "
        f"directly in vectorized NumPy guarantees full transparency over every operator, exact "
        f"reproducibility, and fair timing measurements without third-party overhead.",
        s["body"],
    ))
    story.append(Paragraph(
        "Both models were evaluated on the exact same <b>124 unseen test homes</b> (30% split, "
        "random seed 42) using four mandatory quantitative metrics:",
        s["body"],
    ))
    story.append(Paragraph(
        "• <b>Mean Absolute Error (MAE):</b> MAE = (1/N) Σ |y<sub>i</sub> − ŷ<sub>i</sub>| — average prediction error in 10k NTD/Ping.<br/>"
        "• <b>Root Mean Squared Error (RMSE):</b> RMSE = √[ (1/N) Σ (y<sub>i</sub> − ŷ<sub>i</sub>)² ] — penalizes large valuation errors more heavily.<br/>"
        "• <b>Coefficient of Determination (R²):</b> R² = 1 − [ Σ (y<sub>i</sub> − ŷ<sub>i</sub>)² / Σ (y<sub>i</sub> − ȳ)² ] — fraction of price variance explained.<br/>"
        "• <b>Average Execution Time:</b> Mean wall-clock time over 100 repeated runs on all 124 test samples using <font name='DejaVuMono'>time.perf_counter()</font> after warm-up, reported both per-dataset and per-sample.",
        s["bullet"],
    ))

    # =========================================================================
    # 7 EXPERIMENTAL RESULTS
    # =========================================================================
    story.append(Paragraph("7 Experimental Results", s["h1"]))
    story.append(Paragraph(
        f"Table 6 presents the mandatory comparative performance summary on the 124 unseen test "
        f"samples, accompanied by Figure 9. Zero-Order Sugeno outperforms Mamdani on every "
        f"quantitative metric: MAE drops by <b>{mae_imp_pct:.1f}%</b> (from {m_mam['MAE']:.2f} to "
        f"{m_sug['MAE']:.2f}), RMSE drops by <b>{rmse_imp_pct:.1f}%</b> (from {m_mam['RMSE']:.2f} to "
        f"{m_sug['RMSE']:.2f}), R² increases by <b>+{r2_diff:.4f}</b> (from {m_mam['R2']:.4f} to "
        f"{m_sug['R2']:.4f}), and execution speed improves by <b>{speedup:.1f}×</b>.",
        s["body"],
    ))

    # Required Section 4.1 Results Table
    res_rows = [
        ["MAE (10k NTD/Ping)", f"{m_mam['MAE']:.4f}", f"{m_sug['MAE']:.4f}"],
        ["RMSE (10k NTD/Ping)", f"{m_mam['RMSE']:.4f}", f"{m_sug['RMSE']:.4f}"],
        ["R squared (R²)", f"{m_mam['R2']:.4f}", f"{m_sug['R2']:.4f}"],
        ["Average Execution Time (124 test samples / per sample)",
         f"{m_mam['total_test_ms']:.4f} ms ({m_mam['per_sample_ms']:.5f} ms/sample)",
         f"{m_sug['total_test_ms']:.4f} ms ({m_sug['per_sample_ms']:.5f} ms/sample)"],
    ]
    story.append(make_table(
        ["Evaluation Metric", "Mamdani", "Sugeno"],
        res_rows,
        [6.3*cm, 4.4*cm, 4.4*cm],
        s, left_cols=(0,),
    ))
    story.append(Paragraph("Table 6: Quantitative performance comparison of Mamdani and Zero-Order Sugeno FIS on the 124 unseen test samples.", s["caption"]))
    story.append(add_figure(FIG_DIR / "fig9_metric_comparison.png", 15.0, "Figure 9: Side-by-side comparison of MAE, RMSE, R², and average test-set execution time.", s))

    story.append(Paragraph("7.1 Actual vs. Predicted and Residual Diagnostics", s["h2"]))
    r3_max = max(r["sugeno_c"] for r in res["rules"])
    story.append(Paragraph(
        "Figure 6 illustrates predicted versus actual unit-area prices across all 124 test homes. "
        "Both models track the diagonal reference line closely throughout the bulk of the housing "
        "market (15–55 units). In the main market segment (25–55), Zero-Order Sugeno predictions "
        "stay noticeably tighter around the ideal diagonal, whereas Mamdani shows slightly wider "
        "vertical dispersion and discrete shelf-like grouping around its five output centers (e.g., "
        "near ~47). For the few very expensive test homes above 60, both systems reach their "
        f"respective upper output ceilings (Mamdani near ~59 and Zero-Order Sugeno near its highest "
        f"rule constant of {r3_max:.2f}). Both models also exhibit their largest individual residuals "
        "on two atypical test points: an anomalously low-priced central listing (actual 7.6 despite "
        "central attributes) and an ultra-premium property (actual 78.3)—reflecting unmodeled "
        "attributes such as interior condition or floor height.",
        s["body"],
    ))
    story.append(add_figure(FIG_DIR / "fig6_actual_vs_predicted.png", 15.0, "Figure 6: Actual versus predicted unit-area house prices on the 124 test samples for Mamdani (left) and Zero-Order Sugeno (right).", s))
    story.append(add_figure(FIG_DIR / "fig7_residuals.png", 15.2, "Figure 7: Residual scatter plots (left) and error distribution histograms (right) on the 124 test samples.", s))

    story.append(Paragraph("7.2 Representative Test Sample Comparison", s["h2"]))
    n_sug_wins = sum(1 for r in res["representative_10_samples"] if r["SugenoAbsErr"] <= r["MamdaniAbsErr"])
    story.append(Paragraph(
        f"Table 7 details 10 representative unseen test houses sampled evenly across the low, "
        f"middle, and high price ranges. Zero-Order Sugeno achieves lower absolute error than "
        f"Mamdani on {n_sug_wins} of the 10 representative samples—exhibiting particularly strong "
        f"precision across the dense mid-market urban segment where Mamdani's five discrete output "
        f"labels introduce quantization error. On extreme low/high tail points, Mamdani's wide outer "
        f"trapezoids reach slightly further toward the universe boundaries, though across all 124 "
        f"test houses Sugeno delivers clearly lower overall MAE ({m_sug['MAE']:.2f} vs. {m_mam['MAE']:.2f}) "
        f"and RMSE ({m_sug['RMSE']:.2f} vs. {m_mam['RMSE']:.2f}).",
        s["body"],
    ))
    rep_rows = []
    for r in res["representative_10_samples"]:
        rep_rows.append([
            f"#{int(r['RecordID'])}",
            f"{r['HouseAge']:.1f}",
            f"{r['DistanceToMRT']:.1f}",
            f"{int(r['NumStores'])}",
            f"{r['HousePrice']:.2f}",
            f"{r['MamdaniPred']:.2f}",
            f"{r['MamdaniAbsErr']:.2f}",
            f"{r['SugenoPred']:.2f}",
            f"{r['SugenoAbsErr']:.2f}",
        ])
    story.append(make_table(
        ["ID", "Age", "MRT (m)", "Stores", "Actual", "Mamdani", "|Err_M|", "Sugeno", "|Err_S|"],
        rep_rows,
        [1.3*cm, 1.4*cm, 2.0*cm, 1.4*cm, 1.75*cm, 1.85*cm, 1.75*cm, 1.85*cm, 1.8*cm],
        s,
    ))
    story.append(Paragraph("Table 7: Side-by-side comparison on 10 representative test samples spanning low to high actual house prices.", s["caption"]))

    # =========================================================================
    # 8 DISCUSSION
    # =========================================================================
    story.append(Paragraph("8 Discussion", s["h1"]))
    r5 = res["rules"][4]
    r6 = res["rules"][5]
    r3 = res["rules"][2]
    story.append(Paragraph(
        "<b>Accuracy and Quantization Effects:</b> Because both systems share identical antecedents, "
        "the performance gap stems purely from consequent representation and defuzzification. "
        "Mamdani must compress 27 distinct market segments into five discrete fuzzy labels (Very "
        f"Low to Very High). For example, Rule 5 (training mean {r5['sugeno_c']:.2f}) and Rule 6 "
        f"(training mean {r6['sugeno_c']:.2f}) map into coarse linguistic centers rather than "
        "retaining exact rule-level valuations, introducing quantization loss. Furthermore, "
        "Mamdani's max aggregation discards multiplicity when multiple rules predict the same label "
        f"at lower firing strengths, whereas Zero-Order Sugeno uses weighted training means for "
        f"{27 - len(sp_rules)} rules and neighbor-based estimates for "
        f"{' and '.join('R' + str(sr['rule_id']) for sr in sp_rules)}, accumulating every firing "
        f"rule's weight in the weighted average. Consequently, Sugeno achieves tighter residuals "
        f"(SD {m_sug['StdResidual']:.2f} vs. {m_mam['StdResidual']:.2f}) and lower MAE "
        f"({m_sug['MAE']:.2f} vs. {m_mam['MAE']:.2f}).",
        s["body"],
    ))
    story.append(Paragraph(
        "<b>Computational Cost:</b> Mamdani requires evaluating, clipping, aggregating, and "
        "integrating 27 output curves over 600 discretization points for every sample "
        f"({m_mam['total_test_ms']:.3f} ms for 124 homes). Zero-Order Sugeno collapses this into a "
        f"single matrix–vector inner product ({m_sug['total_test_ms']:.3f} ms), running "
        f"<b>{speedup:.1f}× faster</b>. For large-scale online valuation portals processing "
        "thousands of listings per second, Sugeno's computational advantage is decisive.",
        s["body"],
    ))
    story.append(Paragraph(
        "<b>Surface Smoothness and Membership Function Effects:</b> Comparing Figures 4 and 5 "
        "confirms that both systems capture physically sound market behavior—prices climb steeply "
        f"as MRT distance drops below the training median ({q_mrt['q50']:.1f} m) and convenience "
        "stores exceed 4, while aging gradually lowers valuations. However, Mamdani's surfaces "
        "display noticeable stair-step plateaus produced by min-clipping and max-union across five "
        "fixed shapes, whereas Zero-Order Sugeno yields smoother, continuously varying transitions "
        "between neighboring rules. Deriving all breakpoints directly from exact training-set "
        "quartiles eliminated subjective manual tuning, preserved fine resolution in dense transit "
        "zones, and gracefully saturated the 37 suburban IQR outliers.",
        s["body"],
    ))
    story.append(Paragraph(
        "<b>Interpretability, Advantages, and Limitations:</b> Mamdani remains the clear winner in "
        "human interpretability—domain experts and homebuyers immediately grasp linguistic rules "
        "such as <i>'IF Age is Low AND MRT is Low AND Stores is High THEN Price is Very High.'</i> "
        "Zero-Order Sugeno sits in an attractive middle ground: its 27 scalar constants (e.g., "
        f"<i>{r3['sugeno_c']:.2f}</i> for Rule 3) are far easier to interpret than 108 first-order "
        "regression coefficients, yet still slightly less intuitive than pure linguistic labels. "
        "Main limitations of both models include the three-input constraint (excluding latitude, "
        f"longitude, and transaction date, which limits R² around ~{m_sug['R2']:.2f}) and data "
        "sparsity in unreachable feature corners (high MRT distance combined with high store density).",
        s["body"],
    ))

    # =========================================================================
    # 9 TEAM MEMBER CONTRIBUTIONS
    # =========================================================================
    story.append(Paragraph("9 Team Member Contributions", s["h1"]))
    story.append(Paragraph(
        "This project was completed individually by Görkem Aktaş (Student ID: 13024469234). "
        "All technical, analytical, coding, documentation, and presentation tasks were executed "
        "independently, totaling 100% contribution as documented in Table 8.",
        s["body"],
    ))
    contrib_rows = [
        [
            "Görkem Aktaş\n(ID: 13024469234)",
            "Dataset acquisition & exploratory analysis; preprocessing & 70/30 train–test partitioning; "
            "quantile-based fuzzification design; complete Python implementation of Mamdani & Zero-Order "
            "Sugeno FIS; step-by-step worked trace; 3D surface & residual visualizations; comparative "
            "evaluation; full English report writing; 9-slide presentation & oral delivery.",
            "100%",
        ]
    ]
    story.append(make_table(
        ["Team Member", "Responsibilities", "Contribution"],
        contrib_rows,
        [3.3*cm, 10.6*cm, 2.6*cm],
        s, left_cols=(0, 1),
    ))
    story.append(Paragraph("Table 8: Contribution statement (individual project submission, total = 100%).", s["caption"]))

    # =========================================================================
    # 10 CONCLUSION
    # =========================================================================
    story.append(Paragraph("10 Conclusion", s["h1"]))
    story.append(Paragraph(
        "This study presented a controlled, leakage-free comparison of Mamdani and Zero-Order "
        "Sugeno Fuzzy Inference Systems for real estate unit-area price prediction on the UCI Real "
        "Estate Valuation dataset. Using identical quantile-justified input membership functions "
        "and identical 27-rule antecedents evaluated on 124 unseen test homes, <b>Zero-Order Sugeno "
        "outperformed Mamdani across every numerical and efficiency criterion</b>, lowering MAE "
        f"from {m_mam['MAE']:.2f} to {m_sug['MAE']:.2f}, lowering RMSE from {m_mam['RMSE']:.2f} to "
        f"{m_sug['RMSE']:.2f}, raising R² from {m_mam['R2']:.4f} to {m_sug['R2']:.4f}, producing "
        f"smoother response surfaces, and executing {speedup:.1f}× faster.",
        s["body"],
    ))
    story.append(Paragraph(
        "<b>Suitability Recommendation:</b> For <b>real estate price prediction</b>—where numerical "
        "valuation accuracy, smooth interpolation across continuous features, and rapid batch "
        "computation are paramount—the <b>Zero-Order Sugeno FIS is the more suitable architecture</b>. "
        "Moreover, because Zero-Order Sugeno uses only 27 direct price constants rather than 108 "
        "abstract linear coefficients, it can reduce overfitting risk on moderate-sized datasets "
        "while remaining highly transparent. Mamdani remains best suited for decision-support "
        "scenarios requiring pure linguistic explanations to non-technical stakeholders. Future "
        "work could incorporate spatial coordinates (latitude and longitude) or benchmark adaptive "
        "neuro-fuzzy optimization (ANFIS) against these manually designed baselines.",
        s["body"],
    ))

    # =========================================================================
    # REFERENCES (New page so main body page count is cleanly measurable!)
    # =========================================================================
    story.append(PageBreak())
    story.append(Paragraph("References", s["h1"]))
    refs = [
        "Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., ... & Oliphant, T. E. (2020). Array programming with NumPy. <i>Nature</i>, 585(7825), 357–362. https://doi.org/10.1038/s41586-020-2649-2",
        "Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. <i>Computing in Science & Engineering</i>, 9(3), 90–95. https://doi.org/10.1109/MCSE.2007.55",
        "Mamdani, E. H., & Assilian, S. (1975). An experiment in linguistic synthesis with a fuzzy logic controller. <i>International Journal of Man-Machine Studies</i>, 7(1), 1–13. https://doi.org/10.1016/S0020-7373(75)80002-2",
        "McKinney, W. (2010). Data structures for statistical computing in Python. In <i>Proceedings of the 9th Python in Science Conference (SciPy 2010)</i> (pp. 56–61).",
        "Ross, T. J. (2010). <i>Fuzzy Logic with Engineering Applications</i> (3rd ed.). John Wiley & Sons.",
        "Takagi, T., & Sugeno, M. (1985). Fuzzy identification of systems and its applications to modeling and control. <i>IEEE Transactions on Systems, Man, and Cybernetics</i>, SMC-15(1), 116–132. https://doi.org/10.1109/TSMC.1985.6313399",
        "Yeh, I.-C. (2018). <i>Real Estate Valuation</i> [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5J30W",
        "Yeh, I.-C., & Hsu, T.-K. (2018). Building real estate valuation models with comparative approach through case-based reasoning. <i>Applied Soft Computing</i>, 65, 260–271. https://doi.org/10.1016/j.asoc.2018.01.029",
        "Zadeh, L. A. (1965). Fuzzy sets. <i>Information and Control</i>, 8(3), 338–353. https://doi.org/10.1016/S0019-9958(65)90241-X",
    ]
    for r in refs:
        story.append(Paragraph(r, ParagraphStyle("Ref", parent=s["body_left"], leftIndent=16, firstLineIndent=-16, spaceAfter=5)))

    # =========================================================================
    # APPENDICES
    # =========================================================================
    story.append(PageBreak())
    story.append(Paragraph("Appendices", s["h1"]))
    story.append(Paragraph("Appendix A: Complete 27-Rule Base (Shared Antecedents, Mamdani &amp; Sugeno Consequents)", s["h2"]))
    story.append(Paragraph(
        f"Table A1 presents all 27 rules constructed strictly from the 290 training records. "
        f"Only {len(sp_rules)} low-support rules fall below the Σw ≤ {sp_meta['support_threshold']} "
        f"threshold ({sp_ids_str}); both use the empirical training-set neighbor increment "
        f"(+{sp_meta['empirical_med_to_high_stores_delta']:.3f} across "
        f"{sp_meta['n_populated_pairs_for_delta']} populated pairs) documented in Section 5.1.",
        s["body"],
    ))
    rule_rows = []
    for r in res["rules"]:
        src_short = "Train W-Mean" if "training" in r["consequent_source"] else "Neighbor Fallback"
        rule_rows.append([
            f"R{r['id']}", r["age"], r["mrt"], r["stores"],
            f"{r['train_weight_sum']:.2f} ({r['train_active_count']})",
            r["mamdani_output"], f"{r['sugeno_c']:.2f}", src_short,
        ])
    story.append(make_table(
        ["Rule", "Age", "MRT", "Stores", "Train Σw (n)", "Mamdani Out", "Sugeno c_k", "Source"],
        rule_rows,
        [1.1*cm, 1.5*cm, 1.5*cm, 1.5*cm, 2.3*cm, 2.2*cm, 2.0*cm, 3.0*cm],
        s, left_cols=(7,),
    ))
    story.append(Paragraph("Table A1: Complete 27-rule base with training support, Mamdani output labels, and Zero-Order Sugeno constants.", s["caption"]))

    story.append(PageBreak())
    story.append(Paragraph("Appendix B: Key Python Implementation Excerpts", s["h2"]))
    story.append(Paragraph(
        "The full runnable implementation is provided in <font name='DejaVuMono'>src/fuzzy_systems.py</font>. "
        "Below are the core inference classes implementing Mamdani (min–max–Centroid) and "
        "Zero-Order Sugeno (min–Weighted Average) using identical antecedent evaluations.",
        s["body"],
    ))
    code_excerpt = '''def trapmf(x, a, b, c, d):
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x, dtype=float)
    if b > a:
        mask = (x > a) & (x < b)
        y[mask] = (x[mask] - a) / (b - a)
    y[(x >= b) & (x <= c)] = 1.0
    if d > c:
        mask = (x > c) & (x < d)
        y[mask] = (d - x[mask]) / (d - c)
    if a == b:
        y[x <= b] = np.where(x[x <= b] >= a, 1.0, 0.0)
    if c == d:
        y[x >= c] = np.where(x[x >= c] <= d, 1.0, 0.0)
    return np.clip(y, 0.0, 1.0)

class MamdaniFIS:
    """AND=min, Implication=min (clipping), Aggregation=max, Defuzz=Centroid."""
    def __init__(self, input_mfs, output_mfs, rules, n_grid=600):
        self.input_mfs, self.rules = input_mfs, rules
        lo, hi = output_mfs["universe"]
        self.y_grid = np.linspace(lo, hi, n_grid)
        self.out_vecs = {t: eval_mf(self.y_grid, sp) for t, sp in output_mfs["terms"].items()}
        self.rule_out_matrix = np.array([self.out_vecs[r["mamdani_output"]] for r in rules])

    def predict(self, ages, mrts, stores):
        W = compute_firing_matrix(ages, mrts, stores, self.input_mfs, self.rules)
        preds = np.empty(len(W), dtype=float)
        for i in range(len(W)):
            clipped = np.minimum(W[i, :, None], self.rule_out_matrix)
            agg = clipped.max(axis=0)
            preds[i] = float((self.y_grid * agg).sum() / agg.sum())
        return preds

class ZeroOrderSugenoFIS:
    """Identical antecedents (AND=min), constant consequents c_k, Weighted Average."""
    def __init__(self, input_mfs, rules):
        self.input_mfs, self.rules = input_mfs, rules
        self.c_vec = np.array([r["sugeno_c"] for r in rules], dtype=float)

    def predict(self, ages, mrts, stores):
        W = compute_firing_matrix(ages, mrts, stores, self.input_mfs, self.rules)
        return (W @ self.c_vec) / np.maximum(W.sum(axis=1), 1e-12)'''
    story.append(Preformatted(code_excerpt, s["code"]))

    # Build main PDF and capture exact page numbers for section tracking
    doc = SimpleDocTemplate(
        str(PDF_OUT),
        pagesize=A4,
        leftMargin=2.0 * cm,
        rightMargin=2.0 * cm,
        topMargin=2.0 * cm,
        bottomMargin=2.0 * cm,
        title="BIM466 Fuzzy Logic Project 14 Report - Gorkem Aktas",
        author="Gorkem Aktas (13024469234)",
    )
    doc.build(story, onFirstPage=draw_header_footer, onLaterPages=draw_header_footer)
    print(f"Report PDF written to: {PDF_OUT} (total pages: {doc.page})")

    # Also build standalone 1-page Team Contribution Statement PDF
    c_story = [
        Spacer(1, 0.8 * cm),
        Paragraph("BİM466 FUZZY LOGIC — TEAM CONTRIBUTION STATEMENT", ParagraphStyle(
            "CTitle", fontName="DejaVu-Bold", fontSize=14, leading=18, textColor=NAVY, alignment=TA_CENTER, spaceAfter=6
        )),
        Paragraph("Project Topic No. 14: Real Estate Price Prediction (Mamdani vs. Zero-Order Sugeno FIS)", ParagraphStyle(
            "CSub", fontName="DejaVu-Italic", fontSize=10, leading=14, textColor=TEAL, alignment=TA_CENTER, spaceAfter=14
        )),
        HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=14),
        Paragraph(
            "<b>Course:</b> BİM466 Fuzzy Logic<br/>"
            "<b>Instructor:</b> Doç. Dr. Sevcan YILMAZ GÜNDÜZ<br/>"
            "<b>Submission Type:</b> Individual Project Submission<br/>"
            "<b>Submission Date:</b> 13.12.2026",
            s["body_left"],
        ),
        Spacer(1, 0.4 * cm),
        make_table(
            ["Team Member", "Student ID", "Detailed Responsibilities", "Contribution"],
            [[
                "Görkem Aktaş",
                "13024469234",
                "• Acquisition, inspection, and preprocessing of the UCI Real Estate Valuation dataset<br/>"
                "• Fixed-seed (42) 70/30 train–test partitioning and outlier/correlation analysis<br/>"
                "• Quantile-justified antecedent membership function design (trapezoidal &amp; triangular)<br/>"
                "• Complete Python implementation of Mamdani FIS (Centroid) and Zero-Order Sugeno FIS<br/>"
                "• Step-by-step worked numerical trace, 3D surfaces, and residual diagnostics<br/>"
                "• Quantitative evaluation (MAE, RMSE, R², execution time) and comparative analysis<br/>"
                "• Written English technical report (PDF), 9-slide presentation (PPTX), README, and oral defense",
                "100%",
            ]],
            [2.7 * cm, 2.4 * cm, 8.8 * cm, 2.5 * cm],
            s, left_cols=(0, 2),
        ),
        Spacer(1, 0.8 * cm),
        Paragraph(
            "<b>Academic Integrity Declaration:</b> I declare that this project—including all source code, "
            "membership-function parameters, fuzzy rule bases, experimental figures, written report, "
            "and presentation slides—was independently developed by me, and all external datasets, "
            "literature, and software libraries have been properly cited.",
            s["body"],
        ),
        Spacer(1, 1.4 * cm),
        Paragraph("<b>Student Name &amp; Signature:</b> Görkem Aktaş (13024469234) &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; <b>Date:</b> 13.12.2026", s["body_left"]),
    ]
    c_doc = SimpleDocTemplate(
        str(CONTRIB_PDF_OUT), pagesize=A4,
        leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2.2 * cm, bottomMargin=2.2 * cm,
        title="BIM466 Team Contribution Statement - Gorkem Aktas",
    )
    c_doc.build(c_story)
    print(f"Contribution Statement PDF written to: {CONTRIB_PDF_OUT}")


if __name__ == "__main__":
    generate_report()
