"""T1: robustness check using a continuous digitalization intensity measure."""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
RESULTS_FILE = OUTPUT_DIR / "T1_continuous_did_results.csv"
FIGURE_FILE = OUTPUT_DIR / "T1_continuous_vs_binary_did.png"

REQUIRED_COLUMNS = {
    "firm_id",
    "year",
    "treated",
    "digital",
    "relative_year",
    "log_tfp",
    "capital_intensity",
    "export_share",
    "soe",
}
CONTROL_TERMS = "capital_intensity + export_share + soe"
FIXED_EFFECT_TERMS = "C(firm_id) + C(year)"


def load_data() -> pd.DataFrame:
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Data file not found: {DATA_FILE}")

    data = pd.read_csv(DATA_FILE)
    missing_columns = REQUIRED_COLUMNS.difference(data.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Required columns are missing from the data: {missing}")

    analysis_columns = sorted(REQUIRED_COLUMNS)
    data = data.dropna(subset=analysis_columns).copy()
    if data.empty:
        raise ValueError("No complete observations remain after removing missing values.")
    return data


def build_continuous_intensity(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    years_since_adoption = data["relative_year"].clip(lower=0, upper=4)
    data["digital_intensity"] = (
        data["treated"].eq(1)
        & data["digital"].eq(1)
    ).astype(int) * (1.0 + 0.25 * years_since_adoption)
    return data


def fit_clustered_model(data: pd.DataFrame, treatment_term: str):
    formula = (
        f"log_tfp ~ {treatment_term} + {CONTROL_TERMS} + {FIXED_EFFECT_TERMS}"
    )
    model = smf.ols(formula, data=data)
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore",
            message="invalid value encountered in sqrt",
            category=RuntimeWarning,
        )
        return model.fit(cov_type="cluster", cov_kwds={"groups": data["firm_id"]})


def collect_result(result, model_name: str, treatment_term: str) -> dict:
    estimate = float(result.params[treatment_term])
    std_error = float(result.bse[treatment_term])
    return {
        "model": model_name,
        "term": treatment_term,
        "estimate": estimate,
        "std_error_cluster_firm": std_error,
        "t_value": float(result.tvalues[treatment_term]),
        "p_value": float(result.pvalues[treatment_term]),
        "ci_low": estimate - 1.96 * std_error,
        "ci_high": estimate + 1.96 * std_error,
        "n_obs": int(result.nobs),
        "n_firms": int(result.model.data.frame["firm_id"].nunique()),
    }


def save_outputs(results: pd.DataFrame) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results.to_csv(RESULTS_FILE, index=False)

    plot_data = results.copy()
    fig, ax = plt.subplots(figsize=(8, 4.8))
    positions = range(len(plot_data))
    ax.errorbar(
        positions,
        plot_data["estimate"],
        yerr=[
            plot_data["estimate"] - plot_data["ci_low"],
            plot_data["ci_high"] - plot_data["estimate"],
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
    ax.set_xticklabels(["连续强度 DID", "二元基准 DID"])
    ax.set_ylabel("Coefficient on treatment term")
    ax.set_title("T1 Continuous Digitalization Intensity vs Binary DID")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIGURE_FILE, dpi=180)
    plt.close(fig)


def print_report(results: pd.DataFrame, data: pd.DataFrame) -> None:
    continuous = results.loc[results["model"] == "continuous_intensity"].iloc[0]
    binary = results.loc[results["model"] == "binary_baseline"].iloc[0]
    same_sign = continuous["estimate"] * binary["estimate"] > 0
    continuous_significant = continuous["p_value"] < 0.05
    if continuous_significant and same_sign:
        judgment = "连续强度交互项显著且与二元基准同号，结果对处理变量测量方式具有稳健性。"
    elif same_sign:
        judgment = "连续强度交互项与二元基准同号，但未达到 5% 显著性，稳健性证据较弱。"
    else:
        judgment = "连续强度交互项与二元基准符号不同，结果对处理变量测量方式较敏感。"

    print("T1 处理变量测量方式（合成模拟数据，不构成真实世界因果证据）")
    print("方案一：处理后暴露年限连续强度，relative_year 从 0 到 4 映射为 1.00 到 2.00。")
    print(f"样本观测数量 N = {int(data.shape[0])}")
    print(f"连续强度交互项系数 = {continuous['estimate']:.6f}，p = {continuous['p_value']:.6f}")
    print(
        "和基准二元 DID 对比："
        f"连续强度系数 = {continuous['estimate']:.6f}，"
        f"二元 digital 系数 = {binary['estimate']:.6f}，"
        f"连续强度 p = {continuous['p_value']:.6f}，"
        f"二元 digital p = {binary['p_value']:.6f}。"
    )
    print(f"判定：{judgment}")
    print("可直接回填 T1.md 的 Markdown 结果片段：")
    print("- 数字化强度交互项系数 = " f"{continuous['estimate']:.6f}，p = {continuous['p_value']:.6f}")
    print(
        "- 和基准二元DID对比："
        f"连续强度系数为 {continuous['estimate']:.6f}（p = {continuous['p_value']:.6f}），"
        f"二元DID系数为 {binary['estimate']:.6f}（p = {binary['p_value']:.6f}）；{judgment}"
    )
    print("- 符合预期 / 异常之处：" f"{'符合预期' if same_sign else '异常，连续与二元估计符号不一致'}。")
    print(
        "- 如果异常，可能原因是什么？下一步怎么改？"
        "若结论敏感，可改用其他强度定义（如未封顶暴露年限或外部数字化指标）并进行预先说明。"
    )
    print(f"CSV 输出：{RESULTS_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")


def main() -> None:
    data = build_continuous_intensity(load_data())
    continuous_result = fit_clustered_model(data, "digital_intensity")
    binary_result = fit_clustered_model(data, "digital")
    results = pd.DataFrame(
        [
            collect_result(continuous_result, "continuous_intensity", "digital_intensity"),
            collect_result(binary_result, "binary_baseline", "digital"),
        ]
    )
    save_outputs(results)
    print_report(results, data)


if __name__ == "__main__":
    main()