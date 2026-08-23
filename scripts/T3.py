"""T3: test the managerial-capability complementarity mechanism."""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
RESULTS_FILE = OUTPUT_DIR / "T3_managerial_capability_interaction.csv"
FIGURE_FILE = OUTPUT_DIR / "T3_managerial_capability_interaction.png"

REQUIRED_COLUMNS = {
    "firm_id",
    "year",
    "digital",
    "managerial_capability",
    "log_tfp",
    "capital_intensity",
    "export_share",
    "soe",
}
SIGNIFICANCE_LEVEL = 0.05
TERMS = ["digital", "managerial_capability", "digital:managerial_capability"]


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


def estimate_model(data: pd.DataFrame):
    formula = (
        "log_tfp ~ digital * managerial_capability + "
        "capital_intensity + export_share + soe + C(firm_id) + C(year)"
    )
    model = smf.ols(formula, data=data)
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore",
            message="invalid value encountered in sqrt",
            category=RuntimeWarning,
        )
        return model.fit(cov_type="cluster", cov_kwds={"groups": data["firm_id"]})


def collect_results(result: object) -> pd.DataFrame:
    rows = []
    labels = {
        "digital": "digital 主效应",
        "managerial_capability": "managerial_capability 主项",
        "digital:managerial_capability": "digital × managerial_capability 交互项",
    }
    for term in TERMS:
        estimate = float(result.params[term])
        std_error = float(result.bse[term])
        rows.append(
            {
                "term": term,
                "term_label": labels[term],
                "coefficient": estimate,
                "std_error_cluster_firm": std_error,
                "t_value": float(result.tvalues[term]),
                "p_value": float(result.pvalues[term]),
                "ci_low": estimate - 1.96 * std_error,
                "ci_high": estimate + 1.96 * std_error,
                "n_obs": int(result.nobs),
                "n_firms": int(result.model.data.frame["firm_id"].nunique()),
                "significant_at_5pct": bool(result.pvalues[term] < SIGNIFICANCE_LEVEL),
            }
        )
    return pd.DataFrame(rows)


def save_outputs(results: pd.DataFrame) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results.to_csv(RESULTS_FILE, index=False)

    plot_data = results.set_index("term").loc[TERMS].reset_index()
    fig, ax = plt.subplots(figsize=(9, 5))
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
    ax.set_xticklabels(
        ["digital", "managerial capability", "digital × managerial capability"],
        rotation=12,
        ha="right",
    )
    ax.set_ylabel("Coefficient")
    ax.set_title("T3 Managerial-Capability Complementarity Mechanism")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIGURE_FILE, dpi=180)
    plt.close(fig)


def print_report(results: pd.DataFrame) -> None:
    digital = results.loc[results["term"] == "digital"].iloc[0]
    interaction = results.loc[
        results["term"] == "digital:managerial_capability"
    ].iloc[0]
    interaction_positive = interaction["coefficient"] > 0
    interaction_significant = interaction["p_value"] < SIGNIFICANCE_LEVEL

    if interaction_positive and interaction_significant:
        judgment = "交互项为正且在 5% 水平显著，支持数字化转型与管理能力存在互补效应。"
    elif interaction_positive:
        judgment = "交互项为正但未达到 5% 显著性，互补机制方向符合预期但统计证据不足。"
    else:
        judgment = "交互项非正，未支持数字化转型与管理能力存在正向互补效应。"

    print("T3 管理能力互补效应检验（合成模拟数据，不构成真实世界因果证据）")
    print(f"样本观测数量 N = {int(digital['n_obs'])}，企业数 = {int(digital['n_firms'])}")
    print(f"digital 主效应：系数 = {digital['coefficient']:.6f}，p = {digital['p_value']:.6f}")
    print(
        "digital × managerial_capability 交互项："
        f"系数 = {interaction['coefficient']:.6f}，p = {interaction['p_value']:.6f}"
    )
    print(f"判定：{judgment}")
    print("方案一输出（可直接复制回填 T3.md）：")
    print(f"- digital主效应系数 = {digital['coefficient']:.6f}，p = {digital['p_value']:.6f}")
    print(
        "- 交互项(digital×managerial_capability)系数 = "
        f"{interaction['coefficient']:.6f}，p = {interaction['p_value']:.6f}"
    )
    print(f"- 样本量：N = {int(digital['n_obs'])}，企业数 = {int(digital['n_firms'])}")
    print(f"- 符合预期 / 异常之处：{judgment}")
    print(
        "- 如果异常，可能原因是什么？下一步怎么改："
        "可能来自交互项识别精度、管理能力测量误差或样本统计功效不足；可进一步中心化管理能力并报告边际效应。"
    )
    print(f"CSV 输出：{RESULTS_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")


def main() -> None:
    data = load_data()
    result = estimate_model(data)
    results = collect_results(result)
    save_outputs(results)
    print_report(results)


if __name__ == "__main__":
    main()