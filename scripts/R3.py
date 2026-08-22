"""R3: replace log TFP with labor productivity in the baseline DID model."""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
RESULTS_FILE = OUTPUT_DIR / "R3_outcome_replacement_results.csv"
FIGURE_FILE = OUTPUT_DIR / "R3_outcome_replacement_comparison.png"

REQUIRED_COLUMNS = {
    "firm_id",
    "year",
    "digital",
    "log_tfp",
    "labor_productivity",
    "capital_intensity",
    "export_share",
    "soe",
}
SIGNIFICANCE_LEVEL = 0.05


def load_data() -> pd.DataFrame:
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Data file not found: {DATA_FILE}")

    data = pd.read_csv(DATA_FILE)
    missing_columns = REQUIRED_COLUMNS.difference(data.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Required columns are missing from the data: {missing}")
    return data


def estimate_outcome(data: pd.DataFrame, outcome: str):
    formula = (
        f"{outcome} ~ digital + capital_intensity + export_share + soe"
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


def collect_result(result, outcome: str) -> dict[str, object]:
    return {
        "outcome": outcome,
        "core_term": "digital",
        "coefficient": float(result.params["digital"]),
        "std_error_cluster_firm": float(result.bse["digital"]),
        "t_value": float(result.tvalues["digital"]),
        "p_value": float(result.pvalues["digital"]),
        "n_obs": int(result.nobs),
        "significant_at_5pct": bool(result.pvalues["digital"] < SIGNIFICANCE_LEVEL),
    }


def compare_results(results: pd.DataFrame) -> dict[str, object]:
    baseline = results.loc[results["outcome"] == "log_tfp"].iloc[0]
    replacement = results.loc[
        results["outcome"] == "labor_productivity"
    ].iloc[0]
    same_direction = bool(
        baseline["coefficient"] == 0
        or replacement["coefficient"] == 0
        or baseline["coefficient"] * replacement["coefficient"] > 0
    )
    significance_preserved = bool(
        baseline["significant_at_5pct"] == replacement["significant_at_5pct"]
    )
    return {
        "comparison": "replacement_vs_baseline",
        "baseline_outcome": "log_tfp",
        "replacement_outcome": "labor_productivity",
        "same_direction": same_direction,
        "significance_preserved_at_5pct": significance_preserved,
        "coefficient_ratio_replacement_to_baseline": (
            replacement["coefficient"] / baseline["coefficient"]
            if baseline["coefficient"] != 0
            else float("nan")
        ),
    }


def save_outputs(results: pd.DataFrame, comparison: dict[str, object]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output = results.copy()
    for key, value in comparison.items():
        output[key] = value
    output.to_csv(RESULTS_FILE, index=False)

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(
        output["outcome"],
        output["coefficient"],
        color=["#003153", "#00A8CC"],
        edgecolor="white",
        width=0.55,
    )
    ax.axhline(0, color="#555555", linewidth=1)
    ax.set_title("R3 DID Coefficient: Outcome Replacement")
    ax.set_ylabel("Coefficient on digital")
    ax.grid(axis="y", alpha=0.25)
    for bar, value in zip(bars, output["coefficient"]):
        offset = 0.02 if value >= 0 else -0.04
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + offset,
            f"{value:.4f}",
            ha="center",
            va="bottom" if value >= 0 else "top",
        )
    fig.tight_layout()
    fig.savefig(FIGURE_FILE, dpi=180)
    plt.close(fig)


def print_report(results: pd.DataFrame, comparison: dict[str, object]) -> None:
    baseline = results.loc[results["outcome"] == "log_tfp"].iloc[0]
    replacement = results.loc[
        results["outcome"] == "labor_productivity"
    ].iloc[0]
    direction_text = "是" if comparison["same_direction"] else "否"
    significance_text = "是" if comparison["significance_preserved_at_5pct"] else "否"
    passed = bool(
        comparison["same_direction"]
        and comparison["significance_preserved_at_5pct"]
    )
    judgment = "通过：替换结果变量后方向和 5% 显著性均保持。" if passed else (
        "警示：替换结果变量后方向或 5% 显著性未保持，应谨慎解释。"
    )

    print("R3 替换结果变量检验（合成模拟数据，不构成真实世界因果证据）")
    for row in results.itertuples(index=False):
        print(
            f"{row.outcome}: coefficient={row.coefficient:.6f}, "
            f"std_error={row.std_error_cluster_firm:.6f}, "
            f"p_value={row.p_value:.6f}, N={row.n_obs}"
        )
    print(f"方向一致？：{direction_text}")
    print(f"显著性是否保持？：{significance_text}")
    print(judgment)
    print()
    print("方案一输出（可直接复制回填 R3.md）：")
    print(
        f"- 替换后核心系数 = {replacement['coefficient']:.6f}，"
        f"p = {replacement['p_value']:.6f}"
    )
    print(
        f"- 和基准结果对比：方向一致？{direction_text}，"
        f"显著性是否保持？{significance_text}"
    )
    print(f"- 符合预期 / 异常之处：{judgment}")
    print(
        "- 如果异常，可能原因是什么？下一步怎么改："
        "可能来自替代指标的量纲、测量误差或与处理变量关联不同；应检查指标定义、变量变换和模型规格。"
    )
    print(f"CSV 输出：{RESULTS_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")


def main() -> None:
    data = load_data()
    baseline_result = collect_result(estimate_outcome(data, "log_tfp"), "log_tfp")
    replacement_result = collect_result(
        estimate_outcome(data, "labor_productivity"), "labor_productivity"
    )
    results = pd.DataFrame([baseline_result, replacement_result])
    comparison = compare_results(results)
    save_outputs(results, comparison)
    print_report(results, comparison)


if __name__ == "__main__":
    main()