"""
BIM466 Fuzzy Logic - Course Project (Topic 14: Real Estate Price Prediction)
Dataset-Based Comparison of Mamdani and Zero-Order Sugeno Fuzzy Inference Systems

Author      : Gorkem Aktas (13024469234)
Instructor  : Assoc. Prof. Dr. Sevcan YILMAZ GUNDUZ
Dataset     : UCI Real Estate Valuation Data Set (ID 477, Yeh & Hsu, 2018)
"""

import json
import os
import platform
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Paths & Global Configuration
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_XLSX = BASE_DIR / "data" / "raw" / "Real estate valuation data set.xlsx"
PROC_DIR = BASE_DIR / "data" / "processed"
FIG_DIR = BASE_DIR / "outputs" / "figures"
RES_DIR = BASE_DIR / "outputs" / "results"

for d in (PROC_DIR, FIG_DIR, RES_DIR):
    d.mkdir(parents=True, exist_ok=True)

RANDOM_SEED = 42
TRAIN_RATIO = 0.70

# High-resolution matplotlib defaults
plt.rcParams.update({
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "legend.frameon": True,
    "legend.framealpha": 0.92,
})

# Palette
C_NAVY = "#1B365D"
C_TEAL = "#008080"
C_CORAL = "#D95F02"
C_AMBER = "#E69F00"
C_SLATE = "#4A5568"
C_GREEN = "#2E7D32"
C_RED = "#C62828"
C_PURPLE = "#6A1B9A"


# ---------------------------------------------------------------------------
# 1. Membership Function Primitives
# ---------------------------------------------------------------------------
def trapmf(x, a, b, c, d):
    """Trapezoidal membership function with parameters (a <= b <= c <= d)."""
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x, dtype=float)
    # Rising edge
    if b > a:
        mask = (x > a) & (x < b)
        y[mask] = (x[mask] - a) / (b - a)
    # Plateau
    y[(x >= b) & (x <= c)] = 1.0
    # Falling edge
    if d > c:
        mask = (x > c) & (x < d)
        y[mask] = (d - x[mask]) / (d - c)
    # Handle exact boundary shoulders when a == b or c == d
    if a == b:
        y[x <= b] = np.where(x[x <= b] >= a, 1.0, 0.0)
    if c == d:
        y[x >= c] = np.where(x[x >= c] <= d, 1.0, 0.0)
    return np.clip(y, 0.0, 1.0)


def trimf(x, a, b, c):
    """Triangular membership function with parameters (a <= b <= c)."""
    return trapmf(x, a, b, b, c)


def eval_mf(x, spec):
    """Evaluate a membership function specification dict."""
    kind = spec["type"]
    p = spec["params"]
    if kind == "trap":
        return trapmf(x, p[0], p[1], p[2], p[3])
    if kind == "tri":
        return trimf(x, p[0], p[1], p[2])
    raise ValueError(f"Unsupported MF type: {kind}")


# ---------------------------------------------------------------------------
# 2. Data Loading, Exploratory Analysis & Preprocessing
# ---------------------------------------------------------------------------
def load_and_preprocess():
    df_raw = pd.read_excel(RAW_XLSX)

    # Examine raw dataset metadata
    raw_info = {
        "n_rows": int(df_raw.shape[0]),
        "n_cols": int(df_raw.shape[1]),
        "columns": list(df_raw.columns),
        "dtypes": {col: str(dt) for col, dt in df_raw.dtypes.items()},
        "missing_values": {col: int(cnt) for col, cnt in df_raw.isnull().sum().items()},
        "duplicate_rows": int(df_raw.duplicated().sum()),
    }

    # Select the 3 recommended inputs + 1 target variable
    col_map = {
        df_raw.columns[0]: "RecordID",
        df_raw.columns[2]: "HouseAge",
        df_raw.columns[3]: "DistanceToMRT",
        df_raw.columns[4]: "NumStores",
        df_raw.columns[7]: "HousePrice",
    }
    df = df_raw[list(col_map.keys())].rename(columns=col_map).copy()

    # Ensure clean numeric types
    df["HouseAge"] = df["HouseAge"].astype(float)
    df["DistanceToMRT"] = df["DistanceToMRT"].astype(float)
    df["NumStores"] = df["NumStores"].astype(float)
    df["HousePrice"] = df["HousePrice"].astype(float)

    # Outlier inspection (IQR 1.5x rule) on selected variables
    features = ["HouseAge", "DistanceToMRT", "NumStores", "HousePrice"]
    outliers = {}
    desc_full = {}
    for col in features:
        s = df[col]
        q1, q3 = float(s.quantile(0.25)), float(s.quantile(0.75))
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        out_mask = (s < lo) | (s > hi)
        outliers[col] = {
            "q1": round(q1, 3),
            "q3": round(q3, 3),
            "iqr": round(iqr, 3),
            "lower_bound": round(lo, 3),
            "upper_bound": round(hi, 3),
            "n_outliers": int(out_mask.sum()),
            "outlier_pct": round(100.0 * out_mask.sum() / len(s), 2),
        }
        desc_full[col] = {
            "min": round(float(s.min()), 3),
            "q25": round(q1, 3),
            "median": round(float(s.median()), 3),
            "mean": round(float(s.mean()), 3),
            "std": round(float(s.std()), 3),
            "q75": round(q3, 3),
            "max": round(float(s.max()), 3),
        }

    corr_with_target = {
        col: round(float(df[col].corr(df["HousePrice"])), 4)
        for col in ["HouseAge", "DistanceToMRT", "NumStores"]
    }

    # Fixed-seed 70% training / 30% test split (no data leakage)
    rng = np.random.default_rng(RANDOM_SEED)
    perm = rng.permutation(len(df))
    n_train = int(round(TRAIN_RATIO * len(df)))
    train_idx = perm[:n_train]
    test_idx = perm[n_train:]

    train_df = df.iloc[train_idx].reset_index(drop=True)
    test_df = df.iloc[test_idx].reset_index(drop=True)

    # Save preprocessed datasets
    df_tagged = df.copy()
    df_tagged["Split"] = "test"
    df_tagged.loc[train_idx, "Split"] = "train"
    df_tagged.to_csv(PROC_DIR / "real_estate_preprocessed_full.csv", index=False)
    train_df.to_csv(PROC_DIR / "train_data_70pct.csv", index=False)
    test_df.to_csv(PROC_DIR / "test_data_30pct.csv", index=False)

    # Training-only descriptive statistics
    desc_train = {}
    for col in features:
        s = train_df[col]
        desc_train[col] = {
            "min": round(float(s.min()), 3),
            "p10": round(float(s.quantile(0.10)), 3),
            "q25": round(float(s.quantile(0.25)), 3),
            "median": round(float(s.median()), 3),
            "mean": round(float(s.mean()), 3),
            "std": round(float(s.std()), 3),
            "q75": round(float(s.quantile(0.75)), 3),
            "p90": round(float(s.quantile(0.90)), 3),
            "max": round(float(s.max()), 3),
        }

    return df, train_df, test_df, {
        "raw_info": raw_info,
        "desc_full": desc_full,
        "desc_train": desc_train,
        "outliers": outliers,
        "correlations": corr_with_target,
        "n_train": int(len(train_df)),
        "n_test": int(len(test_df)),
        "random_seed": RANDOM_SEED,
    }


# ---------------------------------------------------------------------------
# 3. Shared Fuzzy Input Structure (Determined Strictly From Training Data)
# ---------------------------------------------------------------------------
def build_input_mfs(train_df):
    """
    Construct identical antecedent MFs for both Mamdani and Sugeno strictly
    from the exact training-set quartiles (min, Q25, Q50, Q75, max).
    Shoulder trapezoids at the extremes and central triangles form a complete
    Ruspini partition (sum of memberships == 1.0 everywhere) with zero
    hand-picked thresholds.
    """
    specs = [
        ("HouseAge", "years", "House Age (years)"),
        ("DistanceToMRT", "m", "Distance to Nearest MRT (m)"),
        ("NumStores", "stores", "Number of Convenience Stores"),
    ]
    input_mfs = {}
    for feat, unit, label in specs:
        s = train_df[feat]
        q0 = round(float(s.min()), 2)
        q25 = round(float(s.quantile(0.25)), 2)
        q50 = round(float(s.quantile(0.50)), 2)
        q75 = round(float(s.quantile(0.75)), 2)
        q100 = round(float(s.max()), 2)
        input_mfs[feat] = {
            "universe": [q0, q100],
            "quantiles": {"min": q0, "q25": q25, "q50": q50, "q75": q75, "max": q100},
            "unit": unit,
            "label": label,
            "terms": {
                "Low": {"type": "trap", "params": [q0, q0, q25, q50]},
                "Medium": {"type": "tri", "params": [q25, q50, q75]},
                "High": {"type": "trap", "params": [q50, q75, q100, q100]},
            },
        }
    return input_mfs


def build_output_mfs_mamdani(train_df):
    """
    Five linguistic output fuzzy sets for Mamdani derived strictly from exact
    training-set percentiles: (min, P10, Q25, Q50, Q75, P90, P99).
    Using P99 as the upper shoulder endpoint provides a principled, data-driven
    robust upper bound that prevents the single extreme training anomaly (117.5,
    ~6 SD above mean) from skewing Centroid integration.
    """
    s = train_df["HousePrice"]
    p0 = round(float(s.min()), 2)
    p10 = round(float(s.quantile(0.10)), 2)
    p25 = round(float(s.quantile(0.25)), 2)
    p50 = round(float(s.quantile(0.50)), 2)
    p75 = round(float(s.quantile(0.75)), 2)
    p90 = round(float(s.quantile(0.90)), 2)
    p99 = round(float(s.quantile(0.99)), 2)
    output_mfs = {
        "universe": [p0, p99],
        "percentiles": {"min": p0, "p10": p10, "q25": p25, "q50": p50, "q75": p75, "p90": p90, "p99": p99},
        "unit": "10,000 NTD/Ping",
        "label": "Unit-Area House Price (10k NTD/Ping)",
        "terms": {
            "Very Low":  {"type": "trap", "params": [p0, p0, p10, p25], "center": p10},
            "Low":       {"type": "tri",  "params": [p10, p25, p50], "center": p25},
            "Medium":    {"type": "tri",  "params": [p25, p50, p75], "center": p50},
            "High":      {"type": "tri",  "params": [p50, p75, p90], "center": p75},
            "Very High": {"type": "trap", "params": [p75, p90, p99, p99], "center": p90},
        },
    }
    return output_mfs


# ---------------------------------------------------------------------------
# 4. Complete 27-Rule Base & Parameter Determination (Training Data Only)
# ---------------------------------------------------------------------------
TERM_ORDER = ["Low", "Medium", "High"]


def compute_memberships_single(age, mrt, stores, input_mfs):
    """Compute membership degrees for one sample, clamping values into training bounds."""
    age_c = np.clip(age, *input_mfs["HouseAge"]["universe"])
    mrt_c = np.clip(mrt, *input_mfs["DistanceToMRT"]["universe"])
    sto_c = np.clip(stores, *input_mfs["NumStores"]["universe"])
    return {
        "HouseAge": {t: float(eval_mf(age_c, spec)) for t, spec in input_mfs["HouseAge"]["terms"].items()},
        "DistanceToMRT": {t: float(eval_mf(mrt_c, spec)) for t, spec in input_mfs["DistanceToMRT"]["terms"].items()},
        "NumStores": {t: float(eval_mf(sto_c, spec)) for t, spec in input_mfs["NumStores"]["terms"].items()},
    }


def compute_firing_matrix(ages, mrts, stores, input_mfs, rules):
    """Vectorized firing-strength matrix W of shape (N, 27) using min t-norm."""
    ages_c = np.clip(np.asarray(ages, dtype=float), *input_mfs["HouseAge"]["universe"])
    mrts_c = np.clip(np.asarray(mrts, dtype=float), *input_mfs["DistanceToMRT"]["universe"])
    stos_c = np.clip(np.asarray(stores, dtype=float), *input_mfs["NumStores"]["universe"])

    m_age = {t: eval_mf(ages_c, spec) for t, spec in input_mfs["HouseAge"]["terms"].items()}
    m_mrt = {t: eval_mf(mrts_c, spec) for t, spec in input_mfs["DistanceToMRT"]["terms"].items()}
    m_sto = {t: eval_mf(stos_c, spec) for t, spec in input_mfs["NumStores"]["terms"].items()}

    W = np.empty((len(ages_c), len(rules)), dtype=float)
    for k, rule in enumerate(rules):
        W[:, k] = np.minimum(
            np.minimum(m_age[rule["age"]], m_mrt[rule["mrt"]]),
            m_sto[rule["stores"]],
        )
    return W


def build_rules_from_training(train_df, input_mfs, output_mfs):
    """
    Construct the complete 27-rule base with IDENTICAL antecedents for Mamdani
    and Zero-Order Sugeno.
    - Zero-Order Sugeno consequent c_k: firing-strength-weighted average price
      of training samples activating rule k. For sparse zero-support cells
      (MRT=High & Stores=High), a domain-consistent neighbor average is used.
    - Mamdani consequent label: nearest linguistic output set center to c_k.
    """
    base_rules = []
    idx = 1
    for a in TERM_ORDER:
        for m in TERM_ORDER:
            for s in TERM_ORDER:
                base_rules.append({"id": idx, "age": a, "mrt": m, "stores": s})
                idx += 1

    W_tr = compute_firing_matrix(
        train_df["HouseAge"].values,
        train_df["DistanceToMRT"].values,
        train_df["NumStores"].values,
        input_mfs,
        base_rules,
    )
    y_tr = train_df["HousePrice"].values

    # Compute firing-strength-weighted mean per rule strictly on training data
    centers = {lbl: spec["center"] for lbl, spec in output_mfs["terms"].items()}
    raw_c = {}
    support_sum = {}
    support_cnt = {}
    for k, rule in enumerate(base_rules):
        w = W_tr[:, k]
        sw = float(w.sum())
        cnt = int((w > 1e-9).sum())
        support_sum[k] = sw
        support_cnt[k] = cnt
        if sw > 0.5:
            raw_c[k] = float((w * y_tr).sum() / sw)
        else:
            raw_c[k] = None

    # Data-driven fallback for low-support cells (sum_w <= 0.5):
    # Compute the empirical average price increment when NumStores moves from
    # Medium to High across all populated training (Age, MRT) rule pairs.
    key_to_idx = {(r["age"], r["mrt"], r["stores"]): k for k, r in enumerate(base_rules)}
    pair_deltas = []
    for k, rule in enumerate(base_rules):
        if rule["stores"] == "High" and raw_c[k] is not None:
            j_med = key_to_idx[(rule["age"], rule["mrt"], "Medium")]
            if raw_c[j_med] is not None:
                pair_deltas.append(raw_c[k] - raw_c[j_med])
    emp_store_delta = float(np.mean(pair_deltas)) if pair_deltas else 0.0

    sparse_rules_info = []
    for k, rule in enumerate(base_rules):
        if raw_c[k] is None:
            j_med = key_to_idx[(rule["age"], rule["mrt"], "Medium")]
            base_neighbor = raw_c[j_med] if raw_c[j_med] is not None else float(y_tr.mean())
            fallback_val = base_neighbor + emp_store_delta
            raw_c[k] = fallback_val
            rule["consequent_source"] = "empirical neighbor fallback (low support)"
            sparse_rules_info.append({
                "rule_id": rule["id"],
                "antecedent": f"({rule['age']}, {rule['mrt']}, {rule['stores']})",
                "train_weight_sum": round(support_sum[k], 2),
                "train_active_count": support_cnt[k],
                "neighbor_rule_id": base_rules[j_med]["id"],
                "neighbor_c": round(base_neighbor, 2),
                "empirical_delta": round(emp_store_delta, 3),
                "fallback_c": round(fallback_val, 2),
            })
        else:
            rule["consequent_source"] = "training weighted mean"

        c_val = round(raw_c[k], 2)
        mamdani_lbl = min(centers.keys(), key=lambda lbl: abs(centers[lbl] - c_val))
        rule["train_weight_sum"] = round(support_sum[k], 2)
        rule["train_active_count"] = support_cnt[k]
        rule["sugeno_c"] = c_val
        rule["mamdani_output"] = mamdani_lbl

    sparse_meta = {
        "support_threshold": 0.5,
        "empirical_med_to_high_stores_delta": round(emp_store_delta, 3),
        "n_populated_pairs_for_delta": len(pair_deltas),
        "sparse_rules": sparse_rules_info,
    }
    return base_rules, sparse_meta


# ---------------------------------------------------------------------------
# 5. Mamdani & Zero-Order Sugeno Inference Engines
# ---------------------------------------------------------------------------
class MamdaniFIS:
    """
    Mamdani Fuzzy Inference System:
      - AND (t-norm)    : min
      - Implication     : min (clipping)
      - Aggregation     : max
      - Defuzzification : Centroid (Center of Gravity) over a 600-point grid
    """
    def __init__(self, input_mfs, output_mfs, rules, n_grid=600):
        self.input_mfs = input_mfs
        self.output_mfs = output_mfs
        self.rules = rules
        lo, hi = output_mfs["universe"]
        self.y_grid = np.linspace(lo, hi, n_grid)
        # Precompute output MF vectors for fast evaluation
        self.out_vecs = {
            lbl: eval_mf(self.y_grid, spec)
            for lbl, spec in output_mfs["terms"].items()
        }
        self.rule_out_matrix = np.array([self.out_vecs[r["mamdani_output"]] for r in rules])  # (27, G)

    def predict(self, ages, mrts, stores):
        W = compute_firing_matrix(ages, mrts, stores, self.input_mfs, self.rules)  # (N, 27)
        preds = np.empty(len(W), dtype=float)
        y_grid = self.y_grid
        out_mat = self.rule_out_matrix
        for i in range(len(W)):
            # Implication (min) & Aggregation (max)
            clipped = np.minimum(W[i, :, None], out_mat)
            agg = clipped.max(axis=0)
            denom = agg.sum()
            preds[i] = float((y_grid * agg).sum() / denom) if denom > 1e-12 else float(y_grid.mean())
        return preds

    def trace_single(self, age, mrt, stores):
        """Return full step-by-step intermediate values for one sample."""
        mems = compute_memberships_single(age, mrt, stores, self.input_mfs)
        firing_rules = []
        agg = np.zeros_like(self.y_grid)
        rule_curves = {}
        for r in self.rules:
            mu_a = mems["HouseAge"][r["age"]]
            mu_m = mems["DistanceToMRT"][r["mrt"]]
            mu_s = mems["NumStores"][r["stores"]]
            w = min(mu_a, mu_m, mu_s)
            if w > 1e-9:
                clipped = np.minimum(w, self.out_vecs[r["mamdani_output"]])
                agg = np.maximum(agg, clipped)
                rule_curves[r["id"]] = clipped
                firing_rules.append({
                    "rule_id": r["id"],
                    "age_term": r["age"],
                    "mrt_term": r["mrt"],
                    "stores_term": r["stores"],
                    "mu_age": round(mu_a, 4),
                    "mu_mrt": round(mu_m, 4),
                    "mu_stores": round(mu_s, 4),
                    "firing_strength": round(w, 4),
                    "mamdani_output": r["mamdani_output"],
                    "sugeno_c": r["sugeno_c"],
                })
        c_num = float((self.y_grid * agg).sum())
        c_den = float(agg.sum())
        centroid = c_num / c_den
        return {
            "memberships": mems,
            "firing_rules": firing_rules,
            "y_grid": self.y_grid,
            "rule_curves": rule_curves,
            "aggregated": agg,
            "centroid_num": round(c_num, 4),
            "centroid_den": round(c_den, 4),
            "prediction": round(centroid, 4),
        }


class ZeroOrderSugenoFIS:
    """
    Zero-Order Sugeno (TSK) Fuzzy Inference System:
      - AND (t-norm)    : min (identical to Mamdani)
      - Consequent      : Constant singleton z_k = c_k (from training data)
      - Defuzzification : Weighted Average sum(w_k * c_k) / sum(w_k)
    """
    def __init__(self, input_mfs, rules):
        self.input_mfs = input_mfs
        self.rules = rules
        self.c_vec = np.array([r["sugeno_c"] for r in rules], dtype=float)

    def predict(self, ages, mrts, stores):
        W = compute_firing_matrix(ages, mrts, stores, self.input_mfs, self.rules)
        denom = np.maximum(W.sum(axis=1), 1e-12)
        return (W @ self.c_vec) / denom

    def trace_single(self, age, mrt, stores):
        mems = compute_memberships_single(age, mrt, stores, self.input_mfs)
        firing_rules = []
        num, den = 0.0, 0.0
        for r in self.rules:
            mu_a = mems["HouseAge"][r["age"]]
            mu_m = mems["DistanceToMRT"][r["mrt"]]
            mu_s = mems["NumStores"][r["stores"]]
            w = min(mu_a, mu_m, mu_s)
            if w > 1e-9:
                wc = w * r["sugeno_c"]
                num += wc
                den += w
                firing_rules.append({
                    "rule_id": r["id"],
                    "age_term": r["age"],
                    "mrt_term": r["mrt"],
                    "stores_term": r["stores"],
                    "mu_age": round(mu_a, 4),
                    "mu_mrt": round(mu_m, 4),
                    "mu_stores": round(mu_s, 4),
                    "firing_strength": round(w, 4),
                    "sugeno_c": r["sugeno_c"],
                    "weighted_output": round(wc, 4),
                })
        pred = num / den
        return {
            "memberships": mems,
            "firing_rules": firing_rules,
            "sum_w": round(den, 4),
            "sum_wc": round(num, 4),
            "prediction": round(pred, 4),
        }


# ---------------------------------------------------------------------------
# 6. Metrics & Benchmarking
# ---------------------------------------------------------------------------
def evaluate_predictions(y_true, y_pred):
    err = y_true - y_pred
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    ss_res = float(np.sum(err ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    r2 = 1.0 - ss_res / ss_tot
    return {
        "MAE": round(mae, 4),
        "RMSE": round(rmse, 4),
        "R2": round(r2, 4),
        "MaxAbsError": round(float(np.max(np.abs(err))), 4),
        "MeanResidual": round(float(np.mean(err)), 4),
        "StdResidual": round(float(np.std(err)), 4),
    }


def benchmark_execution_time(model, test_df, n_repeats=50):
    ages = test_df["HouseAge"].values
    mrts = test_df["DistanceToMRT"].values
    stos = test_df["NumStores"].values
    # Warm-up
    _ = model.predict(ages, mrts, stos)
    times = []
    for _ in range(n_repeats):
        t0 = time.perf_counter()
        _ = model.predict(ages, mrts, stos)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000.0)  # ms for full test set
    mean_total_ms = float(np.mean(times))
    mean_per_sample_ms = mean_total_ms / len(test_df)
    return {
        "total_test_ms": round(mean_total_ms, 4),
        "per_sample_ms": round(mean_per_sample_ms, 5),
        "n_repeats": n_repeats,
    }


# ---------------------------------------------------------------------------
# 7. Visualization Generators (300 DPI)
# ---------------------------------------------------------------------------
def plot_input_mfs(input_mfs):
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 3.4))
    colors = {"Low": C_TEAL, "Medium": C_AMBER, "High": C_CORAL}
    for ax, (feat, info) in zip(axes, input_mfs.items()):
        lo, hi = info["universe"]
        xs = np.linspace(lo, hi, 500)
        for term, spec in info["terms"].items():
            ys = eval_mf(xs, spec)
            ax.plot(xs, ys, label=term, color=colors[term], linewidth=2.2)
            ax.fill_between(xs, 0, ys, color=colors[term], alpha=0.12)
        ax.set_title(info["label"])
        ax.set_xlabel(f"{feat} ({info['unit']})")
        ax.set_ylabel("Membership Degree ($\\mu$)")
        ax.set_ylim(-0.04, 1.08)
        ax.legend(loc="best", fontsize=8.5)
    fig.suptitle("Shared Antecedent Membership Functions (Derived From Training Data)", fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig1_input_mfs.png", bbox_inches="tight")
    plt.close(fig)


def plot_output_mfs_mamdani(output_mfs):
    fig, ax = plt.subplots(figsize=(7.5, 3.5))
    lo, hi = output_mfs["universe"]
    xs = np.linspace(lo, hi, 600)
    palette = [C_RED, C_CORAL, C_AMBER, C_TEAL, C_NAVY]
    for (term, spec), col in zip(output_mfs["terms"].items(), palette):
        ys = eval_mf(xs, spec)
        ax.plot(xs, ys, label=term, color=col, linewidth=2.3)
        ax.fill_between(xs, 0, ys, color=col, alpha=0.14)
    ax.set_title("Mamdani Output Membership Functions (Unit-Area House Price)")
    ax.set_xlabel("Unit-Area House Price (10,000 NTD / Ping)")
    ax.set_ylabel("Membership Degree ($\\mu$)")
    ax.set_ylim(-0.04, 1.08)
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.18), fontsize=8.5)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig2_mamdani_output_mfs.png", bbox_inches="tight")
    plt.close(fig)


def plot_system_diagrams():
    """Clean block diagram comparing Mamdani and Zero-Order Sugeno architectures."""
    fig, axes = plt.subplots(2, 1, figsize=(10.5, 4.8))
    configs = [
        (
            axes[0],
            "Mamdani Fuzzy Inference System (Centroid Defuzzification)",
            C_NAVY,
            [
                ("Crisp Inputs\nAge, MRT, Stores", "#EDF2F7"),
                ("Fuzzification\n3 Terms / Input\n(Trap + Tri MFs)", "#E6FFFA"),
                ("27-Rule Inference\nAND = min\nImplication = min", "#FEFCBF"),
                ("Aggregation\nMax Envelope of\n5 Output Fuzzy Sets", "#FEEBC8"),
                ("Centroid\nDefuzzification\n(Area Integral)", "#EBF8FF"),
                ("Predicted Price\n(10k NTD/Ping)", "#C6F6D5"),
            ],
        ),
        (
            axes[1],
            "Zero-Order Sugeno Fuzzy Inference System (Weighted Average)",
            C_TEAL,
            [
                ("Crisp Inputs\nAge, MRT, Stores", "#EDF2F7"),
                ("Fuzzification\nIDENTICAL Input\nMFs (Trap + Tri)", "#E6FFFA"),
                ("27-Rule Firing\nIDENTICAL IFs\nAND = min (w_k)", "#FEFCBF"),
                ("Constant Consequents\nz_k = c_k\n(Train Weighted Mean)", "#E9D8FD"),
                ("Weighted Average\nsum(w_k * c_k)\n/ sum(w_k)", "#EBF8FF"),
                ("Predicted Price\n(10k NTD/Ping)", "#C6F6D5"),
            ],
        ),
    ]
    for ax, title, border_col, boxes in configs:
        ax.set_xlim(0, 12.2)
        ax.set_ylim(0, 2.2)
        ax.axis("off")
        ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color=border_col, pad=4)
        xs = np.linspace(0.15, 10.35, len(boxes))
        w, h = 1.65, 1.35
        for i, ((txt, fill), x0) in enumerate(zip(boxes, xs)):
            rect = patches.FancyBboxPatch(
                (x0, 0.42), w, h,
                boxstyle="round,pad=0.06,rounding_size=0.12",
                linewidth=1.5, edgecolor=border_col, facecolor=fill,
            )
            ax.add_patch(rect)
            ax.text(x0 + w / 2, 0.42 + h / 2, txt, ha="center", va="center", fontsize=8.0, fontweight="bold", color="#1A202C")
            if i < len(boxes) - 1:
                ax.annotate(
                    "", xy=(xs[i + 1] - 0.04, 1.1), xytext=(x0 + w + 0.04, 1.1),
                    arrowprops=dict(arrowstyle="->", lw=1.8, color=border_col),
                )
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig3_system_diagrams.png", bbox_inches="tight")
    plt.close(fig)


def plot_surfaces(mamdani, sugeno, train_df):
    """Generate two 3D surface pairs (Mamdani & Sugeno) with identical fixed medians."""
    med_age = round(float(train_df["HouseAge"].median()), 1)     # 16.2
    med_sto = round(float(train_df["NumStores"].median()), 1)    # 4.0

    # Grid 1: Age vs MRT (Stores = 4.0)
    age_g = np.linspace(0.0, 43.8, 35)
    mrt_g = np.linspace(23.4, 4000.0, 35)
    AG, MG = np.meshgrid(age_g, mrt_g)
    S_fixed = np.full(AG.size, med_sto)
    Z_mam_1 = mamdani.predict(AG.ravel(), MG.ravel(), S_fixed).reshape(AG.shape)
    Z_sug_1 = sugeno.predict(AG.ravel(), MG.ravel(), S_fixed).reshape(AG.shape)

    # Grid 2: MRT vs Stores (Age = 16.2)
    sto_g = np.linspace(0.0, 10.0, 35)
    MG2, SG2 = np.meshgrid(mrt_g, sto_g)
    A_fixed = np.full(MG2.size, med_age)
    Z_mam_2 = mamdani.predict(A_fixed, MG2.ravel(), SG2.ravel()).reshape(MG2.shape)
    Z_sug_2 = sugeno.predict(A_fixed, MG2.ravel(), SG2.ravel()).reshape(MG2.shape)

    # Figure 4: Mamdani 2 surfaces
    fig = plt.figure(figsize=(11.5, 4.6))
    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    surf1 = ax1.plot_surface(AG, MG, Z_mam_1, cmap="viridis", edgecolor="none", alpha=0.92)
    ax1.set_title(f"Mamdani Surface 1: Age vs. MRT (Stores = {med_sto:.0f})")
    ax1.set_xlabel("House Age (yrs)", labelpad=6)
    ax1.set_ylabel("Distance to MRT (m)", labelpad=8)
    ax1.set_zlabel("Predicted Price", labelpad=5)
    ax1.set_zlim(15, 60)
    ax1.set_yticks([0, 1000, 2000, 3000, 4000])
    ax1.view_init(elev=25, azim=42)
    fig.colorbar(surf1, ax=ax1, shrink=0.55, pad=0.1)

    ax2 = fig.add_subplot(1, 2, 2, projection="3d")
    surf2 = ax2.plot_surface(MG2, SG2, Z_mam_2, cmap="viridis", edgecolor="none", alpha=0.92)
    ax2.set_title(f"Mamdani Surface 2: MRT vs. Stores (Age = {med_age:.1f} yrs)")
    ax2.set_xlabel("Distance to MRT (m)", labelpad=8)
    ax2.set_ylabel("Convenience Stores", labelpad=6)
    ax2.set_zlabel("Predicted Price", labelpad=5)
    ax2.set_zlim(15, 60)
    ax2.set_xticks([0, 1000, 2000, 3000, 4000])
    ax2.view_init(elev=25, azim=-48)
    fig.colorbar(surf2, ax=ax2, shrink=0.55, pad=0.1)

    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig4_mamdani_surfaces.png", bbox_inches="tight")
    plt.close(fig)

    # Figure 5: Sugeno 2 surfaces
    fig = plt.figure(figsize=(11.5, 4.6))
    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    surf1 = ax1.plot_surface(AG, MG, Z_sug_1, cmap="plasma", edgecolor="none", alpha=0.92)
    ax1.set_title(f"Zero-Order Sugeno Surface 1: Age vs. MRT (Stores = {med_sto:.0f})")
    ax1.set_xlabel("House Age (yrs)", labelpad=6)
    ax1.set_ylabel("Distance to MRT (m)", labelpad=8)
    ax1.set_zlabel("Predicted Price", labelpad=5)
    ax1.set_zlim(15, 60)
    ax1.set_yticks([0, 1000, 2000, 3000, 4000])
    ax1.view_init(elev=25, azim=42)
    fig.colorbar(surf1, ax=ax1, shrink=0.55, pad=0.1)

    ax2 = fig.add_subplot(1, 2, 2, projection="3d")
    surf2 = ax2.plot_surface(MG2, SG2, Z_sug_2, cmap="plasma", edgecolor="none", alpha=0.92)
    ax2.set_title(f"Zero-Order Sugeno Surface 2: MRT vs. Stores (Age = {med_age:.1f} yrs)")
    ax2.set_xlabel("Distance to MRT (m)", labelpad=8)
    ax2.set_ylabel("Convenience Stores", labelpad=6)
    ax2.set_zlabel("Predicted Price", labelpad=5)
    ax2.set_zlim(15, 60)
    ax2.set_xticks([0, 1000, 2000, 3000, 4000])
    ax2.view_init(elev=25, azim=-48)
    fig.colorbar(surf2, ax=ax2, shrink=0.55, pad=0.1)

    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig5_sugeno_surfaces.png", bbox_inches="tight")
    plt.close(fig)


def plot_actual_vs_predicted(y_test, pred_mam, pred_sug, m_mam, m_sug):
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.5), sharey=True)
    lims = [5, 82]

    for ax, pred, title, col, met in [
        (axes[0], pred_mam, "Mamdani FIS: Actual vs. Predicted", C_NAVY, m_mam),
        (axes[1], pred_sug, "Zero-Order Sugeno FIS: Actual vs. Predicted", C_TEAL, m_sug),
    ]:
        ax.scatter(y_test, pred, color=col, alpha=0.72, edgecolors="white", linewidth=0.5, s=42, label="Test samples (n=124)")
        ax.plot(lims, lims, "--", color=C_RED, linewidth=1.6, label="Ideal prediction (y = x)")
        ax.set_xlim(lims)
        ax.set_ylim(lims)
        ax.set_title(title)
        ax.set_xlabel("Actual Unit-Area Price (10k NTD/Ping)")
        ax.set_ylabel("Predicted Unit-Area Price (10k NTD/Ping)")
        txt = f"MAE = {met['MAE']:.2f}\nRMSE = {met['RMSE']:.2f}\n$R^2$ = {met['R2']:.4f}"
        ax.text(0.05, 0.94, txt, transform=ax.transAxes, va="top", fontsize=9,
                bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor=col, alpha=0.92))
        ax.legend(loc="lower right", fontsize=8.5)

    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig6_actual_vs_predicted.png", bbox_inches="tight")
    plt.close(fig)


def plot_residuals(y_test, pred_mam, pred_sug):
    res_mam = y_test - pred_mam
    res_sug = y_test - pred_sug

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3))
    # Left: Residuals vs Predicted
    axes[0].scatter(pred_mam, res_mam, color=C_NAVY, alpha=0.65, s=36, label=f"Mamdani (SD={np.std(res_mam):.2f})")
    axes[0].scatter(pred_sug, res_sug, color=C_CORAL, alpha=0.65, marker="^", s=38, label=f"Sugeno (SD={np.std(res_sug):.2f})")
    axes[0].axhline(0, color="black", linestyle="--", linewidth=1.3)
    axes[0].set_title("Residuals vs. Predicted Price (Test Set)")
    axes[0].set_xlabel("Predicted Price (10k NTD/Ping)")
    axes[0].set_ylabel("Residual (Actual - Predicted)")
    axes[0].legend(loc="upper left", fontsize=8.5)

    # Right: Residual Distribution Histogram (full dynamic range covering all 124 samples)
    all_res = np.concatenate([res_mam, res_sug])
    lo_bin = float(np.floor(all_res.min() / 5.0) * 5.0)
    hi_bin = float(np.ceil(all_res.max() / 5.0) * 5.0)
    bins = np.linspace(lo_bin, hi_bin, 25)
    assert np.histogram(res_mam, bins=bins)[0].sum() == len(res_mam), "Mamdani residual clipped by histogram!"
    assert np.histogram(res_sug, bins=bins)[0].sum() == len(res_sug), "Sugeno residual clipped by histogram!"
    axes[1].hist(res_mam, bins=bins, alpha=0.55, color=C_NAVY, edgecolor="white", label=f"Mamdani (n={len(res_mam)})")
    axes[1].hist(res_sug, bins=bins, alpha=0.55, color=C_CORAL, edgecolor="white", label=f"Sugeno (n={len(res_sug)})")
    axes[1].axvline(0, color="black", linestyle="--", linewidth=1.3)
    axes[1].set_xlim(lo_bin - 1, hi_bin + 1)
    axes[1].set_title("Prediction Error (Residual) Distribution (All 124 Samples)")
    axes[1].set_xlabel("Residual (Actual - Predicted)")
    axes[1].set_ylabel("Number of Test Houses")
    axes[1].legend(loc="upper left", fontsize=8.5)

    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig7_residuals.png", bbox_inches="tight")
    plt.close(fig)


def plot_worked_example(sample_row, mam_trace, sug_trace):
    """
    Visual step-by-step trace for one real test house showing:
      - Left: Mamdani clipped rule outputs, max aggregation envelope, and Centroid
      - Right: Zero-Order Sugeno rule firing strengths, constants c_k, and Weighted Average
    """
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.3))

    # Left panel: Mamdani aggregation & centroid
    ax = axes[0]
    y_grid = mam_trace["y_grid"]
    agg = mam_trace["aggregated"]
    ax.fill_between(y_grid, 0, agg, color=C_NAVY, alpha=0.28, label="Aggregated Fuzzy Output (max)")
    ax.plot(y_grid, agg, color=C_NAVY, linewidth=2.2)
    # Plot individual clipped rule levels
    shown = set()
    for fr in mam_trace["firing_rules"]:
        lbl = fr["mamdani_output"]
        curve = mam_trace["rule_curves"][fr["rule_id"]]
        tag = f"Clipped {lbl} (w={fr['firing_strength']:.2f})" if lbl not in shown else None
        ax.plot(y_grid, curve, linestyle=":", linewidth=1.3, alpha=0.85, label=tag)
        shown.add(lbl)
    c_val = mam_trace["prediction"]
    ax.axvline(c_val, color=C_RED, linestyle="--", linewidth=2.2, label=f"Centroid = {c_val:.2f}")
    ax.axvline(sample_row["HousePrice"], color=C_GREEN, linestyle="-.", linewidth=1.8, label=f"Actual = {sample_row['HousePrice']:.2f}")
    ax.set_title("Mamdani Aggregation & Centroid Defuzzification")
    ax.set_xlabel("Unit-Area House Price (10k NTD/Ping)")
    ax.set_ylabel("Membership Degree ($\\mu$)")
    ax.set_ylim(0, 1.05)
    ax.legend(loc="upper right", fontsize=7.5)

    # Right panel: Zero-Order Sugeno singletons & weighted average
    ax2 = axes[1]
    fr_s = sug_trace["firing_rules"]
    c_vals = [r["sugeno_c"] for r in fr_s]
    w_vals = [r["firing_strength"] for r in fr_s]
    r_ids = [f"R{r['rule_id']}" for r in fr_s]
    markerline, stemlines, baseline = ax2.stem(c_vals, w_vals, linefmt="-", markerfmt="o", basefmt="k-")
    plt.setp(stemlines, color=C_TEAL, linewidth=2.2)
    plt.setp(markerline, color=C_TEAL, markersize=6.5)
    # Smart staggered label placement with clean leader lines for tight clusters
    sorted_pts = sorted(zip(c_vals, w_vals, r_ids), key=lambda t: t[0])
    # Assign clean non-overlapping positions when singletons are horizontally close
    offsets = {}
    low_cluster = [t for t in sorted_pts if t[1] < 0.25]
    high_cluster = [t for t in sorted_pts if t[1] >= 0.25]
    low_slots = [(-26, 26), (-10, 56), (16, 42), (30, 14)]
    for idx_c, (_, _, rid) in enumerate(low_cluster):
        offsets[rid] = low_slots[idx_c % len(low_slots)]
    high_slots = [(-18, 12), (-16, 22), (18, 10), (16, 12)]
    for idx_c, (_, _, rid) in enumerate(high_cluster):
        offsets[rid] = high_slots[idx_c % len(high_slots)]
    for cv, wv, rid in sorted_pts:
        dx, dy = offsets[rid]
        use_arrow = abs(dx) > 18 or dy > 24
        ax2.annotate(
            f"{rid} ({cv:.1f})", (cv, wv), textcoords="offset points", xytext=(dx, dy),
            ha="center", fontsize=7.0, color="#1A202C", fontweight="bold",
            arrowprops=dict(arrowstyle="-", color="#718096", lw=0.7) if use_arrow else None,
        )
    s_val = sug_trace["prediction"]
    ax2.axvline(s_val, color=C_CORAL, linestyle="--", linewidth=2.2, label=f"Weighted Avg = {s_val:.2f}")
    ax2.axvline(sample_row["HousePrice"], color=C_GREEN, linestyle="-.", linewidth=1.8, label=f"Actual = {sample_row['HousePrice']:.2f}")
    ax2.set_title("Zero-Order Sugeno Singletons & Weighted Average")
    ax2.set_xlabel("Rule Consequent Constant $c_k$ (10k NTD/Ping)")
    ax2.set_ylabel("Rule Firing Strength ($w_k$)")
    ax2.set_xlim(min(c_vals) - 7, max(c_vals) + 12)
    ax2.set_ylim(0, max(w_vals) * 1.42)
    ax2.legend(loc="upper right", fontsize=8.0)

    fig.suptitle(
        f"Step-by-Step Worked Trace on Test Record #{int(sample_row['RecordID'])} "
        f"(Age={sample_row['HouseAge']:.1f} yrs, MRT={sample_row['DistanceToMRT']:.1f} m, Stores={int(sample_row['NumStores'])})",
        fontweight="bold", y=1.03,
    )
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig8_worked_example_trace.png", bbox_inches="tight")
    plt.close(fig)


def plot_metric_bars(m_mam, m_sug, t_mam, t_sug):
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.4))
    # MAE & RMSE
    x = np.arange(2)
    w = 0.34
    axes[0].bar(x - w / 2, [m_mam["MAE"], m_mam["RMSE"]], w, color=C_NAVY, label="Mamdani")
    axes[0].bar(x + w / 2, [m_sug["MAE"], m_sug["RMSE"]], w, color=C_TEAL, label="Zero-Order Sugeno")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(["MAE", "RMSE"])
    axes[0].set_ylabel("Error (10k NTD/Ping)")
    axes[0].set_title("Error Metrics (Lower is Better)")
    for i, (vm, vs) in enumerate([(m_mam["MAE"], m_sug["MAE"]), (m_mam["RMSE"], m_sug["RMSE"])]):
        axes[0].text(i - w / 2, vm + 0.15, f"{vm:.2f}", ha="center", fontsize=8.5, fontweight="bold")
        axes[0].text(i + w / 2, vs + 0.15, f"{vs:.2f}", ha="center", fontsize=8.5, fontweight="bold")
    axes[0].set_ylim(0, max(m_mam["RMSE"], m_sug["RMSE"]) * 1.22)
    axes[0].legend(fontsize=8)

    # R^2
    axes[1].bar(["Mamdani", "Sugeno"], [m_mam["R2"], m_sug["R2"]], color=[C_NAVY, C_TEAL], width=0.5)
    axes[1].set_title("Coefficient of Determination ($R^2$)")
    axes[1].set_ylabel("$R^2$ (Higher is Better)")
    axes[1].set_ylim(0, 0.85)
    for i, val in enumerate([m_mam["R2"], m_sug["R2"]]):
        axes[1].text(i, val + 0.02, f"{val:.4f}", ha="center", fontsize=9, fontweight="bold")

    # Execution Time (total test set ms)
    axes[2].bar(["Mamdani", "Sugeno"], [t_mam["total_test_ms"], t_sug["total_test_ms"]], color=[C_NAVY, C_TEAL], width=0.5)
    axes[2].set_title("Test-Set Execution Time (n=124)")
    axes[2].set_ylabel("Average Time (ms, Lower is Better)")
    top_t = max(t_mam["total_test_ms"], t_sug["total_test_ms"])
    axes[2].set_ylim(0, top_t * 1.25)
    for i, val in enumerate([t_mam["total_test_ms"], t_sug["total_test_ms"]]):
        axes[2].text(i, val + top_t * 0.03, f"{val:.3f} ms", ha="center", fontsize=8.5, fontweight="bold")

    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig9_metric_comparison.png", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 8. Main Pipeline
# ---------------------------------------------------------------------------
def main():
    print("=" * 72)
    print("BIM466 Fuzzy Logic Project #14 - Real Estate Price Prediction")
    print("=" * 72)

    df_full, train_df, test_df, data_summary = load_and_preprocess()
    input_mfs = build_input_mfs(train_df)
    output_mfs = build_output_mfs_mamdani(train_df)
    rules, sparse_meta = build_rules_from_training(train_df, input_mfs, output_mfs)

    mamdani = MamdaniFIS(input_mfs, output_mfs, rules, n_grid=600)
    sugeno = ZeroOrderSugenoFIS(input_mfs, rules)

    # Evaluate on identical 124-sample test set
    y_test = test_df["HousePrice"].values
    pred_mam = mamdani.predict(test_df["HouseAge"].values, test_df["DistanceToMRT"].values, test_df["NumStores"].values)
    pred_sug = sugeno.predict(test_df["HouseAge"].values, test_df["DistanceToMRT"].values, test_df["NumStores"].values)

    m_mam = evaluate_predictions(y_test, pred_mam)
    m_sug = evaluate_predictions(y_test, pred_sug)
    t_mam = benchmark_execution_time(mamdani, test_df, n_repeats=100)
    t_sug = benchmark_execution_time(sugeno, test_df, n_repeats=100)

    print(f"Mamdani           : MAE={m_mam['MAE']:.4f}, RMSE={m_mam['RMSE']:.4f}, R2={m_mam['R2']:.4f}, "
          f"Time={t_mam['total_test_ms']:.4f} ms ({t_mam['per_sample_ms']:.5f} ms/sample)")
    print(f"Zero-Order Sugeno : MAE={m_sug['MAE']:.4f}, RMSE={m_sug['RMSE']:.4f}, R2={m_sug['R2']:.4f}, "
          f"Time={t_sug['total_test_ms']:.4f} ms ({t_sug['per_sample_ms']:.5f} ms/sample)")

    speedup = round(t_mam["total_test_ms"] / max(t_sug["total_test_ms"], 1e-9), 1)
    print(f"Sugeno Speedup    : {speedup}x faster")

    # Select 10 representative test samples spanning low, medium, and high actual prices
    test_eval = test_df.copy()
    test_eval["MamdaniPred"] = np.round(pred_mam, 2)
    test_eval["MamdaniAbsErr"] = np.round(np.abs(y_test - pred_mam), 2)
    test_eval["SugenoPred"] = np.round(pred_sug, 2)
    test_eval["SugenoAbsErr"] = np.round(np.abs(y_test - pred_sug), 2)
    test_eval_sorted = test_eval.sort_values("HousePrice").reset_index(drop=True)
    rep_positions = np.linspace(2, len(test_eval_sorted) - 3, 10, dtype=int)
    rep_samples = test_eval_sorted.iloc[rep_positions].copy().reset_index(drop=True)
    rep_samples.to_csv(RES_DIR / "representative_10_samples.csv", index=False)

    # Choose a clean test sample where 4 to 8 rules fire for the detailed step-by-step trace
    best_worked_idx = None
    best_score = -1
    for i, row in test_eval.iterrows():
        tr = mamdani.trace_single(row["HouseAge"], row["DistanceToMRT"], row["NumStores"])
        n_fr = len(tr["firing_rules"])
        # Prefer a sample with 4 or 8 firing rules and very clean accuracy near the median
        if n_fr in (4, 8):
            err = abs(row["HousePrice"] - row["SugenoPred"])
            score = (10.0 if n_fr == 8 else 8.0) - err
            if score > best_score:
                best_score = score
                best_worked_idx = i
    worked_row = test_eval.loc[best_worked_idx]
    mam_trace = mamdani.trace_single(worked_row["HouseAge"], worked_row["DistanceToMRT"], worked_row["NumStores"])
    sug_trace = sugeno.trace_single(worked_row["HouseAge"], worked_row["DistanceToMRT"], worked_row["NumStores"])

    print(f"Worked Example    : RecordID={int(worked_row['RecordID'])}, "
          f"Age={worked_row['HouseAge']}, MRT={worked_row['DistanceToMRT']:.2f}, Stores={int(worked_row['NumStores'])}, "
          f"Actual={worked_row['HousePrice']}, Mamdani={mam_trace['prediction']:.2f}, Sugeno={sug_trace['prediction']:.2f}, "
          f"FiringRules={len(mam_trace['firing_rules'])}")

    # Generate all figures
    plot_input_mfs(input_mfs)
    plot_output_mfs_mamdani(output_mfs)
    plot_system_diagrams()
    plot_surfaces(mamdani, sugeno, train_df)
    plot_actual_vs_predicted(y_test, pred_mam, pred_sug, m_mam, m_sug)
    plot_residuals(y_test, pred_mam, pred_sug)
    plot_worked_example(worked_row, mam_trace, sug_trace)
    plot_metric_bars(m_mam, m_sug, t_mam, t_sug)

    # Save complete structured results for report & presentation scripts
    rules_df = pd.DataFrame(rules)
    rules_df.to_csv(RES_DIR / "complete_27_rules.csv", index=False)

    full_results = {
        "environment": {
            "python_version": platform.python_version(),
            "os": f"{platform.system()} {platform.release()}",
            "processor": platform.processor() or platform.machine(),
            "numpy_version": np.__version__,
            "pandas_version": pd.__version__,
            "matplotlib_version": matplotlib.__version__,
        },
        "data_summary": data_summary,
        "input_mfs": input_mfs,
        "output_mfs": output_mfs,
        "rules": rules,
        "sparse_rule_meta": sparse_meta,
        "metrics": {
            "Mamdani": {**m_mam, **t_mam},
            "Sugeno": {**m_sug, **t_sug},
            "speedup_factor": speedup,
        },
        "representative_10_samples": rep_samples.to_dict(orient="records"),
        "worked_example": {
            "record_id": int(worked_row["RecordID"]),
            "HouseAge": float(worked_row["HouseAge"]),
            "DistanceToMRT": round(float(worked_row["DistanceToMRT"]), 3),
            "NumStores": int(worked_row["NumStores"]),
            "ActualPrice": float(worked_row["HousePrice"]),
            "memberships": mam_trace["memberships"],
            "mamdani_firing_rules": mam_trace["firing_rules"],
            "mamdani_centroid_num": mam_trace["centroid_num"],
            "mamdani_centroid_den": mam_trace["centroid_den"],
            "mamdani_prediction": mam_trace["prediction"],
            "sugeno_firing_rules": sug_trace["firing_rules"],
            "sugeno_sum_w": sug_trace["sum_w"],
            "sugeno_sum_wc": sug_trace["sum_wc"],
            "sugeno_prediction": sug_trace["prediction"],
        },
    }
    with open(RES_DIR / "experiment_results.json", "w", encoding="utf-8") as f:
        json.dump(full_results, f, indent=2)

    print("All datasets, metrics, and figures saved successfully.")


if __name__ == "__main__":
    main()
