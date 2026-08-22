"""R7: re-estimate the baseline DID after excluding state-owned firms."""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
RESULTS_FILE = OUTPUT_DIR / "R7_excluding_soe_results.csv"
FIGURE_FILE = OUTPUT_DIR / "R7_sample_adjustment_comparison.png"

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


def usable_controls(data: pd.DataFrame) -> list[str]:
    return [
        control
        for control in BASE_CONTROLS
        if data[control].nunique(dropna=True) > 1
    ]


def estimate_model(data: pd.DataFrame):
    controls = usable_controls(data)
    formula = "log_tfp ~ digital"
    if controls:
        formula += " + " + " + ".join(controls)
    formula += " + C(firm_id) + C(year)"
    model = smf.ols(formula, data=data)
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore",
            message="invalid value encountered in sqrt",
            category=RuntimeWarning,
        )
        result = model.fit(
            cov_type="cluster", cov_kwds={"groups": data["firm_id"]}
        )
    return result, controls, formula


def collect_result(
    model_name: str, data: pd.DataFrame
) -> dict[str, object]:
    result, controls, formula = estimate_model(data)
    coefficient = float(result.params["digital"])
    p_value = float(result.pvalues["digital"])
    return {
        "model": model_name,
        "controls_used": ", ".join(controls) if controls else "none",
        "formula": formula,
        "coefficient": coefficient,
        "std_error_cluster_firm": float(result.bse["digital"]),
        "t_value": float(result.tvalues["digital"]),
        "p_value": p_value,
        "n_obs": int(result.nobs),
        "n_firms": int(data["firm_id"].nunique()),
        "significant_at_5pct": bool(p_value < SIGNIFICANCE_LEVEL),
    }


def add_comparison_fields(
    restricted: dict[str, object], baseline: dict[str, object]
) -> dict[str, object]:
    baseline_coefficient = float(baseline["coefficient"])
    restricted_coefficient = float(restricted["coefficient"])
    return {
        **restricted,
        "baseline_coefficient": baseline_coefficient,
        "baseline_p_value": float(baseline["p_value"]),
        "baseline_n_obs": int(baseline["n_obs"]),
        "n_obs_change": int(restricted["n_obs"]) - int(baseline["n_obs"]),
        "same_direction_as_baseline": bool(
            baseline_coefficient == 0
            or restricted_coefficient == 0
            or baseline_coefficient * restricted_coefficient > 0
        ),
        "significance_preserved_at_5pct": bool(
            restricted["significant_at_5pct"] == baseline["significant_at_5pct"]
        ),
    }


def save_outputs(
    baseline: dict[str, object], restricted: dict[str, object]
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([baseline, restricted]).to_csv(RESULTS_FILE, index=False)

    plot_data = pd.DataFrame([baseline, restricted])
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(
        plot_data["model"],
        plot_data["coefficient"],
        color=["#003153", "#AE0B2A"],
        edgecolor="white",
        width=0.55,
    )
    ax.axhline(0, color="#555555", linewidth=1)
    ax.set_title("R7 DID Coefficient: Excluding State-Owned Firms")
    ax.set_ylabel("Coefficient on digital")
    ax.grid(axis="y", alpha=0.25)
    for bar, value in zip(bars, plot_data["coefficient"]):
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
    baseline: dict[str, object], restricted: dict[str, object]
) -> None:
    direction_text = "是" if restricted["same_direction_as_baseline"] else "否"
    significance_text = (
        "是" if restricted["significance_preserved_at_5pct"] else "否"
    )
    passed = bool(
        restricted["same_direction_as_baseline"]
        and restricted["significance_preserved_at_5pct"]
    )
    judgment = "通过：剔除国企后方向和 5% 显著性均保持。" if passed else (
        "警示：剔除国企后方向或 5% 显著性未保持，应谨慎解释。"
    )

    print("R7 样本调整检验（合成模拟数据，不构成真实世界因果证据）")
    print(
        f"全样本：coefficient={baseline['coefficient']:.6f}, "
        f"std_error={baseline['std_error_cluster_firm']:.6f}, "
        f"p_value={baseline['p_value']:.6f}, N={baseline['n_obs']}, "
        f"firms={baseline['n_firms']}"
    )
    print(
        f"剔除国企：coefficient={restricted['coefficient']:.6f}, "
        f"std_error={restricted['std_error_cluster_firm']:.6f}, "
        f"p_value={restricted['p_value']:.6f}, N={restricted['n_obs']}, "
        f"firms={restricted['n_firms']}"
    )
    print(f"样本观测数变化：{restricted['n_obs_change']}")
    print(f"与全样本方向一致？：{direction_text}")
    print(f"5% 显著性是否保持？：{significance_text}")
    print(judgment)
    print()
    print("方案一输出（可直接复制回填 R7.md）：")
    print(
        f"- 剔除国企样本后，系数 = {restricted['coefficient']:.6f}，"
        f"p = {restricted['p_value']:.6f}"
    )
    print(
        f"- 样本观测数：全样本 {baseline['n_obs']}，剔除国企后 {restricted['n_obs']}，"
        f"变化 {restricted['n_obs_change']}"
    )
    print(
        f"- 和基准全样本对比：方向一致？{direction_text}，"
        f"显著性是否保持？{significance_text}"
    )
    print(f"- 符合预期 / 异常之处：{judgment}")
    print(
        "- 如果异常，可能原因是什么？下一步怎么改："
        "可能说明国企样本对总体效应有较大影响；应检查处理效应异质性、样本构成和国企识别规则。"
    )
    print(f"CSV 输出：{RESULTS_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")


def main() -> None:
    data = load_data()
    baseline = collect_result("full_sample", data)
    non_soe_data = data.loc[data["soe"] == 0].copy()
    restricted = collect_result("excluding_soe", non_soe_data)
    restricted = add_comparison_fields(restricted, baseline)
    save_outputs(baseline, restricted)
    print_report(baseline, restricted)


if __name__ == "__main__":
    main()