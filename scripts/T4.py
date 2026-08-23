"""T4: control for industry-by-year shocks with interaction fixed effects."""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
RESULTS_FILE = OUTPUT_DIR / "T4_industry_year_fe_results.csv"
FIGURE_FILE = OUTPUT_DIR / "T4_industry_year_fe_comparison.png"

REQUIRED_COLUMNS = {
    "firm_id",
    "year",
    "industry",
    "digital",
    "log_tfp",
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

    data = data.dropna(subset=sorted(REQUIRED_COLUMNS)).copy()
    if data.empty:
        raise ValueError("No complete observations remain after removing missing values.")
    return data


def estimate_model(data: pd.DataFrame, industry_year_fe: bool):
    formula = (
        "log_tfp ~ digital + capital_intensity + export_share + soe"
        " + C(firm_id) + C(year)"
    )
    if industry_year_fe:
        formula += " + C(industry):C(year)"

    model = smf.ols(formula, data=data)
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore",
            message="invalid value encountered in sqrt",
            category=RuntimeWarning,
        )
        return model.fit(cov_type="cluster", cov_kwds={"groups": data["firm_id"]})


def result_row(model_name: str, specification: str, result) -> dict[str, object]:
    estimate = float(result.params["digital"])
    std_error = float(result.bse["digital"])
    return {
        "model": model_name,
        "specification": specification,
        "coefficient": estimate,
        "std_error_cluster_firm": std_error,
        "t_value": float(result.tvalues["digital"]),
        "p_value": float(result.pvalues["digital"]),
        "ci_low": estimate - 1.96 * std_error,
        "ci_high": estimate + 1.96 * std_error,
        "n_obs": int(result.nobs),
        "n_firms": int(result.model.data.frame["firm_id"].nunique()),
        "significant_at_5pct": bool(result.pvalues["digital"] < SIGNIFICANCE_LEVEL),
    }


def add_comparison_fields(
    robust: dict[str, object], baseline: dict[str, object]
) -> dict[str, object]:
    baseline_coefficient = float(baseline["coefficient"])
    robust_coefficient = float(robust["coefficient"])
    return {
        **robust,
        "baseline_coefficient": baseline_coefficient,
        "baseline_p_value": float(baseline["p_value"]),
        "coefficient_difference_from_baseline": robust_coefficient - baseline_coefficient,
        "same_direction_as_baseline": bool(
            baseline_coefficient == 0
            or robust_coefficient == 0
            or baseline_coefficient * robust_coefficient > 0
        ),
        "significance_preserved_at_5pct": bool(
            robust["significant_at_5pct"] == baseline["significant_at_5pct"]
        ),
    }


def save_outputs(results: pd.DataFrame) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results.to_csv(RESULTS_FILE, index=False)

    plot_data = results.set_index("model").loc[
        ["baseline", "industry_year_fe"]
    ].reset_index()
    fig, ax = plt.subplots(figsize=(8, 4.8))
    positions = range(len(plot_data))
    ax.errorbar(
        positions,
        plot_data["coefficient"],
        yerr=[
            plot_data["coefficient"] - plot_data["ci_low"],
            plot_data["ci_high"] - plot_data["coefficient"],
        ],
        fmt="o",
        color="#003153",
        ecolor="#00A8CC",
        capsize=4,
        linewidth=1.8,
        markersize=7,
    )
    ax.axhline(0, color="#666666", linewidth=1, linestyle="--")
    ax.set_xticks(list(positions))
    ax.set_xticklabels(["Baseline DID", "Industry × year FE"])
    ax.set_ylabel("Coefficient on digital")
    ax.set_title("T4 DID with Industry-by-Year Fixed Effects")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIGURE_FILE, dpi=180)
    plt.close(fig)


def print_report(results: pd.DataFrame) -> None:
    baseline = results.loc[results["model"] == "baseline"].iloc[0]
    robust = results.loc[results["model"] == "industry_year_fe"].iloc[0]
    direction_text = "是" if robust["same_direction_as_baseline"] else "否"
    significance_text = "是" if robust["significance_preserved_at_5pct"] else "否"

    if robust["same_direction_as_baseline"] and robust["significant_at_5pct"]:
        judgment = "通过：控制行业×年份固定效应后，digital 方向和统计显著性保持。"
    elif robust["same_direction_as_baseline"]:
        judgment = "警示：控制行业×年份固定效应后方向保持，但未达到 5% 显著性。"
    else:
        judgment = "警示：控制行业×年份固定效应后系数方向改变，结果对行业时间冲击较敏感。"

    print("T4 行业×年份交互固定效应检验（合成模拟数据，不构成真实世界因果证据）")
    print(
        f"基准 DID：系数 = {baseline['coefficient']:.6f}，"
        f"p = {baseline['p_value']:.6f}，N = {int(baseline['n_obs'])}"
    )
    print(
        f"加入行业×年份 FE 后：系数 = {robust['coefficient']:.6f}，"
        f"p = {robust['p_value']:.6f}，N = {int(robust['n_obs'])}"
    )
    print(f"系数差（加入 FE - 基准） = {robust['coefficient_difference_from_baseline']:.6f}")
    print(f"方向一致？：{direction_text}；5% 显著性保持？：{significance_text}")
    print(f"判定：{judgment}")
    print("方案一输出（可直接复制回填 T4.md）：")
    print(f"- 加入行业×年份FE后系数 = {robust['coefficient']:.6f}，p = {robust['p_value']:.6f}")
    print(
        "- 和基准结果对比："
        f"基准系数为 {baseline['coefficient']:.6f}（p = {baseline['p_value']:.6f}），"
        f"加入行业×年份FE后系数为 {robust['coefficient']:.6f}（p = {robust['p_value']:.6f}），"
        f"方向一致？{direction_text}，5%显著性保持？{significance_text}。"
    )
    print(f"- 符合预期 / 异常之处：{judgment}")
    print(
        "- 如果异常，可能原因是什么？下一步怎么改："
        "可能来自行业时间冲击与数字化转型高度相关或新增固定效应吸收了有效变异；可检查行业×年份样本覆盖并开展正式系数稳定性检验。"
    )
    print(f"CSV 输出：{RESULTS_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")


def main() -> None:
    data = load_data()
    baseline = result_row(
        "baseline",
        "firm FE + year FE",
        estimate_model(data, industry_year_fe=False),
    )
    robust = result_row(
        "industry_year_fe",
        "firm FE + year FE + industry-by-year FE",
        estimate_model(data, industry_year_fe=True),
    )
    results = pd.DataFrame([baseline, add_comparison_fields(robust, baseline)])
    save_outputs(results)
    print_report(results)


if __name__ == "__main__":
    main()