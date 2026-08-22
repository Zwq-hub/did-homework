"""R4: sensitivity to alternative control-variable sets."""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
NO_CONTROLS_FILE = OUTPUT_DIR / "R4_no_controls.csv"
EXTRA_CONTROLS_FILE = OUTPUT_DIR / "R4_extra_controls.csv"
FIGURE_FILE = OUTPUT_DIR / "R4_control_set_comparison.png"

REQUIRED_COLUMNS = {
    "firm_id",
    "year",
    "digital",
    "log_tfp",
    "capital_intensity",
    "export_share",
    "soe",
    "firm_size",
}
BASE_CONTROLS = ["capital_intensity", "export_share", "soe"]
EXTRA_CONTROLS = BASE_CONTROLS + ["firm_size"]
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


def estimate_model(data: pd.DataFrame, controls: list[str]):
    control_formula = " + ".join(controls)
    formula = "log_tfp ~ digital"
    if control_formula:
        formula += f" + {control_formula}"
    formula += " + C(firm_id) + C(year)"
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


def result_row(model_name: str, controls: list[str], result) -> dict[str, object]:
    return {
        "model": model_name,
        "controls": ", ".join(controls) if controls else "none",
        "coefficient": float(result.params["digital"]),
        "std_error_cluster_firm": float(result.bse["digital"]),
        "t_value": float(result.tvalues["digital"]),
        "p_value": float(result.pvalues["digital"]),
        "n_obs": int(result.nobs),
        "significant_at_5pct": bool(result.pvalues["digital"] < SIGNIFICANCE_LEVEL),
    }


def add_comparison_fields(
    result: dict[str, object], baseline: dict[str, object]
) -> dict[str, object]:
    baseline_coefficient = float(baseline["coefficient"])
    coefficient = float(result["coefficient"])
    return {
        **result,
        "baseline_coefficient": baseline_coefficient,
        "baseline_p_value": float(baseline["p_value"]),
        "same_direction_as_baseline": bool(
            baseline_coefficient == 0
            or coefficient == 0
            or baseline_coefficient * coefficient > 0
        ),
        "significance_preserved_at_5pct": bool(
            result["significant_at_5pct"] == baseline["significant_at_5pct"]
        ),
    }


def save_outputs(
    no_controls: dict[str, object], extra_controls: dict[str, object]
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([no_controls]).to_csv(NO_CONTROLS_FILE, index=False)
    pd.DataFrame([extra_controls]).to_csv(EXTRA_CONTROLS_FILE, index=False)

    plot_data = pd.DataFrame([no_controls, extra_controls])
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(
        plot_data["model"],
        plot_data["coefficient"],
        color=["#AE0B2A", "#003153"],
        edgecolor="white",
        width=0.55,
    )
    ax.axhline(0, color="#555555", linewidth=1)
    ax.set_title("R4 DID Coefficient under Alternative Control Sets")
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
    baseline: dict[str, object],
    no_controls: dict[str, object],
    extra_controls: dict[str, object],
) -> None:
    no_direction = "是" if no_controls["same_direction_as_baseline"] else "否"
    extra_direction = "是" if extra_controls["same_direction_as_baseline"] else "否"
    no_significance = (
        "是" if no_controls["significance_preserved_at_5pct"] else "否"
    )
    extra_significance = (
        "是" if extra_controls["significance_preserved_at_5pct"] else "否"
    )
    passed = bool(
        no_controls["same_direction_as_baseline"]
        and extra_controls["same_direction_as_baseline"]
        and no_controls["significance_preserved_at_5pct"]
        and extra_controls["significance_preserved_at_5pct"]
    )
    judgment = "通过：不同控制变量集合下方向和 5% 显著性均保持。" if passed else (
        "警示：改变控制变量后方向或 5% 显著性未完全保持，应谨慎解释。"
    )

    print("R4 改变控制变量集合检验（合成模拟数据，不构成真实世界因果证据）")
    print(
        f"基准：coefficient={baseline['coefficient']:.6f}, "
        f"std_error={baseline['std_error_cluster_firm']:.6f}, "
        f"p_value={baseline['p_value']:.6f}, N={baseline['n_obs']}"
    )
    print(
        f"无控制：coefficient={no_controls['coefficient']:.6f}, "
        f"std_error={no_controls['std_error_cluster_firm']:.6f}, "
        f"p_value={no_controls['p_value']:.6f}, N={no_controls['n_obs']}"
    )
    print(
        f"增加 firm_size：coefficient={extra_controls['coefficient']:.6f}, "
        f"std_error={extra_controls['std_error_cluster_firm']:.6f}, "
        f"p_value={extra_controls['p_value']:.6f}, N={extra_controls['n_obs']}"
    )
    print(f"无控制与基准方向一致？：{no_direction}；显著性保持？：{no_significance}")
    print(f"增加控制与基准方向一致？：{extra_direction}；显著性保持？：{extra_significance}")
    print(judgment)
    print()
    print("方案一输出（可直接复制回填 R4.md）：")
    print(
        f"- 无控制组系数 = {no_controls['coefficient']:.6f}，"
        f"p = {no_controls['p_value']:.6f}"
    )
    print(
        f"- 增加额外控制系数 = {extra_controls['coefficient']:.6f}，"
        f"p = {extra_controls['p_value']:.6f}"
    )
    print(
        f"- 和基准结果对比：无控制方向一致？{no_direction}、显著性保持？{no_significance}；"
        f"增加控制方向一致？{extra_direction}、显著性保持？{extra_significance}。"
    )
    print(f"- 符合预期 / 异常之处：{judgment}")
    print(
        "- 如果异常，可能原因是什么？下一步怎么改："
        "可能来自遗漏变量、控制变量与处理变量相关或指标测量差异；应检查变量定义和模型规格。"
    )
    print(f"无控制结果 CSV：{NO_CONTROLS_FILE.relative_to(ROOT)}")
    print(f"增加控制结果 CSV：{EXTRA_CONTROLS_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")


def main() -> None:
    data = load_data()
    baseline = result_row("baseline", BASE_CONTROLS, estimate_model(data, BASE_CONTROLS))
    no_controls = add_comparison_fields(
        result_row("no_controls", [], estimate_model(data, [])), baseline
    )
    extra_controls = add_comparison_fields(
        result_row(
            "extra_controls_firm_size",
            EXTRA_CONTROLS,
            estimate_model(data, EXTRA_CONTROLS),
        ),
        baseline,
    )
    save_outputs(no_controls, extra_controls)
    print_report(baseline, no_controls, extra_controls)


if __name__ == "__main__":
    main()