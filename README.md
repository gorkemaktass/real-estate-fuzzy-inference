# Real Estate Price Prediction: Mamdani vs. Zero-Order Sugeno Fuzzy Inference Systems

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-From%20Scratch-013243?logo=numpy&logoColor=white)
![License](https://img.shields.io/badge/Dataset-UCI%20CC%20BY%204.0-008080)

A controlled, leakage-free experimental comparison of **Mamdani (Min–Max–Centroid)** and **Zero-Order Takagi–Sugeno–Kang (TSK)** Fuzzy Inference Systems implemented **from scratch in vectorized NumPy** (no black-box fuzzy toolboxes) on the official **UCI Real Estate Valuation** dataset (`414` residential property transactions in New Taipei City, Taiwan).

---

## Key Highlights

- **Built From Scratch in Vectorized NumPy:** Full custom implementation of trapezoidal/triangular membership functions, 27-rule Mamdani inference (600-point Centroid defuzzification), and Zero-Order Sugeno weighted-average inference.
- **Zero Data Leakage & Zero Hand-Picked Thresholds:** All model parameters—input quartiles (`Q25, Q50, Q75`), Mamdani output percentiles (`P10–P99`), 27-rule consequents, and low-support neighbor estimates—are derived strictly from the 70% training split (`n = 290`, `seed = 42`).
- **Clear Performance & Speed Advantage:** Evaluated on the exact same `124` unseen test homes, **Zero-Order Sugeno** beats Mamdani across every quantitative metric while running **11.1× faster**.

---

## Benchmark Results (Unseen Test Set, `n = 124`)

| Evaluation Metric | Mamdani FIS | Zero-Order Sugeno FIS | Improvement |
| :--- | :---: | :---: | :---: |
| **MAE** *(10k NTD/Ping)* | `5.4026` | **`5.0912`** | **-5.8%** *(lower is better)* |
| **RMSE** *(10k NTD/Ping)* | `7.6257` | **`7.5585`** | **-0.9%** *(lower is better)* |
| **$R^2$** *(Coefficient of Determination)* | `0.6424` | **`0.6487`** | **+0.0063** *(higher is better)* |
| **Average Execution Time** *(124 samples / per sample)* | `1.8147 ms` (`0.01463 ms`) | **`0.1630 ms`** (`0.00131 ms`) | **11.1× faster** |

![Metric Comparison](outputs/figures/fig9_metric_comparison.png)

---

## System Architecture

Both systems share **identical inputs**, **identical quantile-based antecedent membership functions** (Ruspini partition), and **identical 27 rule antecedents (`AND = min`)**. Only the consequent and defuzzification mechanisms differ:

![Mamdani vs Zero-Order Sugeno Architecture](outputs/figures/fig3_system_diagrams.png)

### Input Membership Functions (Exact Training Quartiles)
Because `DistanceToMRT` is strongly right-skewed (training median `492.2 m` vs. max `6,488.0 m`), naive equal-width intervals collapse over 80% of homes into `Low`. Using exact training-set quartiles (`Q25, Q50, Q75`) with trapezoidal shoulders and a central triangle preserves urban transit resolution while gracefully saturating distant suburban properties:

![Shared Input Membership Functions](outputs/figures/fig1_input_mfs.png)

---

## Visual Diagnostics

### 1. 3D Input–Output Response Surfaces
Both systems capture realistic real-estate pricing dynamics (higher valuations near MRT stations and commercial hubs, gradual depreciation with building age). Inside the active transition slope (`0–1,500 m`), Zero-Order Sugeno produces smoother transitions than Mamdani's clipped output sets:

| Mamdani 3D Surfaces | Zero-Order Sugeno 3D Surfaces |
| :---: | :---: |
| ![Mamdani Surfaces](outputs/figures/fig4_mamdani_surfaces.png) | ![Sugeno Surfaces](outputs/figures/fig5_sugeno_surfaces.png) |

### 2. Actual vs. Predicted & Residual Analysis
Across the main market segment (`25–55`), Zero-Order Sugeno predictions cluster tighter around the ideal `y = x` diagonal, while the residual histogram covers all `124` unseen test homes (including the single extreme listing):

![Actual vs Predicted](outputs/figures/fig6_actual_vs_predicted.png)
![Residual Analysis](outputs/figures/fig7_residuals.png)

### 3. Transparent Step-by-Step Worked Trace (Unseen Test Record `#143`)
For an illustrative mid-market test property (`HouseAge = 19.8 yrs`, `DistanceToMRT = 640.61 m`, `NumStores = 5`, `Actual = 37.50`), all `8` intersecting rules fire:
- **Mamdani Centroid:** `3247.9591 / 90.3634 = 35.94` (`|Error| = 1.56`)
- **Zero-Order Sugeno Weighted Average:** `87.0542 / 2.3309 = 37.35` (`|Error| = 0.15`)

![Worked Example Trace](outputs/figures/fig8_worked_example_trace.png)

---

## Repository Structure

```text
.
├── src/
│   ├── fuzzy_systems.py            # Core Mamdani & Zero-Order Sugeno engines, benchmarking, plots
│   ├── generate_report.py          # Automated publication-style PDF report generator (ReportLab)
│   └── generate_presentation.py    # Automated 9-slide PowerPoint deck generator (python-pptx)
├── data/
│   ├── raw/                        # Official UCI dataset (.xlsx) & metadata
│   └── processed/                  # Reproducible 70/30 train–test CSV splits (seed = 42)
├── outputs/
│   ├── figures/                    # 9 high-resolution (300 DPI) analytical figures
│   └── results/                    # JSON metrics, complete 27-rule base CSV, 10-sample table CSV
└── README.md
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install numpy pandas openpyxl matplotlib reportlab python-pptx

# 2. Run preprocessing, Mamdani & Zero-Order Sugeno evaluation, and figure generation
python src/fuzzy_systems.py

# 3. (Optional) Regenerate the technical PDF report and slide deck
python src/generate_report.py
python src/generate_presentation.py
```

---

## Dataset & Attribution

- **Dataset:** Yeh, I.-C. (2018). *Real Estate Valuation* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5J30W (CC BY 4.0)
- **Paper:** Yeh, I.-C., & Hsu, T.-K. (2018). Building real estate valuation models with comparative approach through case-based reasoning. *Applied Soft Computing*, 65, 260–271.

---

**Author:** Görkem Aktaş
