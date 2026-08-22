"""R6: winsorize log TFP at 1% on both tails and re-estimate DID."""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
RESULTS_FILE = OUTPUT_DIR / "R6_winsorized_results.csv"
FIGURE_FILE = OUTPUT_DIR / "R6_winsorized_comparison.png"

REQUIRED_COLUMNS = {
    "firm_id",
    "year",
    "digital",
    "log_tfp",
    "capital_intensity",
    "export_share",
    "soe",
}
BASE_CONTROLS = ["capital_intensity", "export_share", "soe"]
LOWER_QUANTILE = 0.01
UPPER_QUANTILE = 0.99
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


def winsorize_log_tfp(data: pd.DataFrame) -> tuple[pd.DataFrame, float, float]:
    result = data.copy()
    lower_bound = float(result["log_tfp"].quantile(LOWER_QUANTILE))
    upper_bound = float(result["log_tfp"].quantile(UPPER_QUANTILE))
    result["log_tfp_winsor1"] = result["log_tfp"].clip(
        lower=lower_bound, upper=upper_bound
    )
    return result, lower_bound, upper_bound


def estimate_model(data: pd.DataFrame, outcome: str):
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


def collect_result(model_name: str, outcome: str, result) -> dict[str, object]:
    return {
        "model": model_name,
        "outcome": outcome,
        "coefficient": float(result.params["digital"]),
        "std_error_cluster_firm": float(result.bse["digital"]),
        "t_value": float(result.tvalues["digital"]),
        "p_value": float(result.pvalues["digital"]),
        "n_obs": int(result.nobs),
        "significant_at_5pct": bool(result.pvalues["digital"] < SIGNIFICANCE_LEVEL),
    }


def add_comparison_fields(
    winsor_result: dict[str, object], baseline: dict[str, object]
) -> dict[str, object]:
    baseline_coefficient = float(baseline["coefficient"])
    winsor_coefficient = float(winsor_result["coefficient"])
    return {
        **winsor_result,
        "baseline_coefficient": baseline_coefficient,
        "baseline_p_value": float(baseline["p_value"]),
        "same_direction_as_baseline": bool(
            baseline_coefficient == 0
            or winsor_coefficient == 0
            or baseline_coefficient * winsor_coefficient > 0
        ),
        "significance_preserved_at_5pct": bool(
            winsor_result["significant_at_5pct"] == baseline["significant_at_5pct"]
        ),
    }


def save_outputs(
    baseline: dict[str, object],
    winsor_result: dict[str, object],
    lower_bound: float,
    upper_bound: float,
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output = pd.DataFrame([baseline, winsor_result])
    output["winsor_lower_bound"] = lower_bound
    output["winsor_upper_bound"] = upper_bound
    output.to_csv(RESULTS_FILE, index=False)

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(
        output["model"],
        output["coefficient"],
        color=["#003153", "#AE0B2A"],
        edgecolor="white",
        width=0.55,
    )
    ax.axhline(0, color="#555555", linewidth=1)
    ax.set_title("R6 DID Coefficient Before and After 1% Winsorization")
    ax.set_ylabel("Coefficient on digital")
    ax.grid(axis="y", alpha=0.25)
    for bar, value in zip(bars, output["coefficient"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + (0.02 if value >= 0 else -0.02),
            f"{value:.4f}",
            ha="center",
            va="bottom" if value >= 0 else "top",
        )
    fig.tight_layout()
    fig.savefig(FIGURE_FILE, dpi=180)
    plt.close(fig)


def print_report(
    baseline: dict[str, object],
    winsor_result: dict[str, object],
    lower_bound: float,
    upper_bound: float,
) -> None:
    direction_text = "是" if winsor_result["same_direction_as_baseline"] else "否"
    significance_text = (
        "是" if winsor_result["significance_preserved_at_5pct"] else "否"
    )
    passed = bool(
        winsor_result["same_direction_as_baseline"]
        and winsor_result["significance_preserved_at_5pct"]
    )
    judgment = "通过：winsorize 后方向和 5% 显著性均保持。" if passed else (
        "警示：winsorize 后方向或 5% 显著性未保持，应谨慎解释。"
    )

    print("R6 极端值 winsorize 检验（合成模拟数据，不构成真实世界因果证据）")
    print(f"1% 双边缩尾下界：{lower_bound:.6f}；上界：{upper_bound:.6f}")
    print(
        f"基准：coefficient={baseline['coefficient']:.6f}, "
        f"std_error={baseline['std_error_cluster_firm']:.6f}, "
        f"p_value={baseline['p_value']:.6f}, N={baseline['n_obs']}"
    )
    print(
        f"winsor(1%)：coefficient={winsor_result['coefficient']:.6f}, "
        f"std_error={winsor_result['std_error_cluster_firm']:.6f}, "
        f"p_value={winsor_result['p_value']:.6f}, N={winsor_result['n_obs']}"
    )
    print(f"与基准方向一致？：{direction_text}")
    print(f"显著性是否保持？：{significance_text}")
    print(judgment)
    print()
    print("方案一输出（可直接复制回填 R6.md）：")
    print(
        f"- winsor(1%)后核心系数 = {winsor_result['coefficient']:.6f}，"
        f"p = {winsor_result['p_value']:.6f}"
    )
    print(
        f"- 和基准结果对比：方向一致？{direction_text}，"
        f"显著性是否保持？{significance_text}"
    )
    print(f"- 符合预期 / 异常之处：{judgment}")
    print(
        "- 如果异常，可能原因是什么？下一步怎么改："
        "可能说明结果受极端观测影响；应检查异常值来源、缩尾阈值，并进行其他异常值敏感性分析。"
    )
    print(f"CSV 输出：{RESULTS_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")


def main() -> None:
    data = load_data()
    baseline = collect_result("baseline", "log_tfp", estimate_model(data, "log_tfp"))
    winsorized_data, lower_bound, upper_bound = winsorize_log_tfp(data)
    winsor_result = collect_result(
        "winsor_1pct", "log_tfp_winsor1", estimate_model(winsorized_data, "log_tfp_winsor1")
    )
    winsor_result = add_comparison_fields(winsor_result, baseline)
    save_outputs(baseline, winsor_result, lower_bound, upper_bound)
    print_report(baseline, winsor_result, lower_bound, upper_bound)


if __name__ == "__main__":
    main()