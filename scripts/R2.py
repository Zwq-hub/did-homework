"""R2: placebo permutation test for the DID estimate."""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
SUMMARY_FILE = OUTPUT_DIR / "R2_placebo_summary.csv"
COEFFICIENTS_FILE = OUTPUT_DIR / "R2_placebo_coefficients.csv"
FIGURE_FILE = OUTPUT_DIR / "R2_placebo_distribution.png"

SEED = 20260822
N_SIMULATIONS = 500
ADOPTION_YEAR = 2020
REQUIRED_COLUMNS = {
    "firm_id",
    "year",
    "treated",
    "post",
    "log_tfp",
    "capital_intensity",
    "export_share",
    "soe",
}


def load_data() -> pd.DataFrame:
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Data file not found: {DATA_FILE}")

    data = pd.read_csv(DATA_FILE)
    missing_columns = REQUIRED_COLUMNS.difference(data.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Required columns are missing from the data: {missing}")
    return data


def fit_did(data: pd.DataFrame, treatment_column: str):
    formula = (
        f"log_tfp ~ {treatment_column} + capital_intensity + export_share + soe"
        " + C(firm_id) + C(year)"
    )
    model = smf.ols(formula, data=data)
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore",
            message="invalid value encountered in sqrt",
            category=RuntimeWarning,
        )
        return model.fit(
            cov_type="cluster", cov_kwds={"groups": data["firm_id"]}
        )


def estimate_real_effect(data: pd.DataFrame) -> tuple[float, float, float]:
    result = fit_did(data, "digital")
    return (
        float(result.params["digital"]),
        float(result.bse["digital"]),
        float(result.pvalues["digital"]),
    )


def build_placebo_data(data: pd.DataFrame, placebo_treated: np.ndarray) -> pd.DataFrame:
    placebo_data = data.copy()
    firm_ids = placebo_data["firm_id"].drop_duplicates().to_numpy()
    placebo_by_firm = pd.Series(placebo_treated, index=firm_ids)
    placebo_data["placebo_treated"] = placebo_data["firm_id"].map(placebo_by_firm)
    placebo_data["placebo_digital"] = (
        placebo_data["placebo_treated"] * placebo_data["post"]
    ).astype(int)
    return placebo_data


def run_placebo_simulations(
    data: pd.DataFrame, rng: np.random.Generator
) -> np.ndarray:
    firm_ids = data["firm_id"].drop_duplicates().to_numpy()
    observed_treated = (
        data.drop_duplicates("firm_id")
        .set_index("firm_id")
        .loc[firm_ids, "treated"]
        .to_numpy(dtype=int)
    )
    coefficients = []
    for _ in range(N_SIMULATIONS):
        shuffled_treated = rng.permutation(observed_treated)
        placebo_data = build_placebo_data(data, shuffled_treated)
        result = fit_did(placebo_data, "placebo_digital")
        coefficients.append(float(result.params["placebo_digital"]))
    return np.asarray(coefficients)


def save_outputs(
    coefficients: np.ndarray,
    real_estimate: float,
    real_std_error: float,
    real_p_value: float,
) -> dict[str, float]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    placebo_mean = float(coefficients.mean())
    placebo_std = float(coefficients.std(ddof=1))
    real_percentile = float((coefficients <= real_estimate).mean() * 100)
    extreme_count = int(np.sum(np.abs(coefficients) >= abs(real_estimate)))
    permutation_p_value = float(
        (extreme_count + 1) / (len(coefficients) + 1)
    )

    pd.DataFrame(
        {
            "simulation": np.arange(1, len(coefficients) + 1),
            "placebo_estimate": coefficients,
        }
    ).to_csv(COEFFICIENTS_FILE, index=False)
    summary = {
        "n_simulations": len(coefficients),
        "random_seed": SEED,
        "placebo_mean": placebo_mean,
        "placebo_std": placebo_std,
        "real_estimate": real_estimate,
        "real_std_error": real_std_error,
        "real_p_value": real_p_value,
        "real_percentile_in_placebo_distribution": real_percentile,
        "two_sided_permutation_p_value": permutation_p_value,
    }
    pd.DataFrame([summary]).to_csv(SUMMARY_FILE, index=False)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(
        coefficients,
        bins=30,
        color="#00A8CC",
        edgecolor="white",
        alpha=0.85,
        label="Placebo estimates",
    )
    ax.axvline(
        real_estimate,
        color="#AE0B2A",
        linewidth=2,
        label=f"Real estimate = {real_estimate:.4f}",
    )
    ax.axvline(
        placebo_mean,
        color="#003153",
        linewidth=1.5,
        linestyle="--",
        label=f"Placebo mean = {placebo_mean:.4f}",
    )
    ax.set_title("R2 Placebo Permutation Distribution")
    ax.set_xlabel("Placebo DID coefficient")
    ax.set_ylabel("Frequency")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIGURE_FILE, dpi=180)
    plt.close(fig)
    return summary


def print_report(summary: dict[str, float]) -> None:
    p_value = summary["two_sided_permutation_p_value"]
    if p_value < 0.05:
        judgment = "警示：真实估计值处于安慰剂分布尾部，安慰剂检验未通过。"
    else:
        judgment = "通过：真实估计值未显著偏离安慰剂分布。"

    print("R2 安慰剂置换检验（合成模拟数据，不构成真实世界因果证据）")
    print(f"模拟次数：{int(summary['n_simulations'])}")
    print(f"安慰剂系数均值：{summary['placebo_mean']:.6f}")
    print(f"安慰剂系数标准差：{summary['placebo_std']:.6f}")
    print(f"真实基准系数：{summary['real_estimate']:.6f}")
    print(
        "真实估计值在安慰剂分布中的分位数："
        f"{summary['real_percentile_in_placebo_distribution']:.2f}%"
    )
    print(f"真实估计值的双侧置换 p-value：{p_value:.6f}")
    print("图形解读：红线为真实基准系数，蓝色分布为随机处理标签下的安慰剂系数。")
    print(judgment)
    print()
    print("方案一输出（可直接复制回填 R2.md）：")
    print(f"- 模拟次数：{int(summary['n_simulations'])}")
    print(
        f"- 安慰剂系数均值 = {summary['placebo_mean']:.6f}，"
        f"标准差 = {summary['placebo_std']:.6f}"
    )
    print(f"- 真实估计值的置换p值 = {p_value:.6f}")
    print(f"- 符合预期 / 异常之处：{judgment}")
    print(
        "- 如果异常，可能原因是什么？下一步怎么改："
        "若 p<0.05，应检查处理组选择、处理时点设定、模型规格和预趋势。"
    )
    print(f"CSV 输出：{SUMMARY_FILE.relative_to(ROOT)}")
    print(f"置换系数明细：{COEFFICIENTS_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")


def main() -> None:
    data = load_data()
    real_estimate, real_std_error, real_p_value = estimate_real_effect(data)
    rng = np.random.default_rng(SEED)
    coefficients = run_placebo_simulations(data, rng)
    summary = save_outputs(
        coefficients, real_estimate, real_std_error, real_p_value
    )
    print_report(summary)


if __name__ == "__main__":
    main()