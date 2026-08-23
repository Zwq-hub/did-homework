"""T2: heterogeneity of the DID effect by firm size."""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
RESULTS_FILE = OUTPUT_DIR / "T2_size_heterogeneity_results.csv"
FIGURE_FILE = OUTPUT_DIR / "T2_size_heterogeneity.png"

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
CONTROL_TERMS = "capital_intensity + export_share + soe"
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


def assign_size_groups(data: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    firm_average_size = data.groupby("firm_id")["firm_size"].mean()
    size_cutoff = float(firm_average_size.median())
    size_group = firm_average_size.ge(size_cutoff).map(
        {True: "large", False: "small"}
    )

    data = data.copy()
    data["size_group"] = data["firm_id"].map(size_group)
    if data["size_group"].isna().any():
        raise ValueError("Some observations could not be assigned to a firm-size group.")
    return data, size_cutoff


def estimate_group_model(data: pd.DataFrame):
    formula = (
        "log_tfp ~ digital + "
        f"{CONTROL_TERMS} + C(firm_id) + C(year)"
    )
    model = smf.ols(formula, data=data)
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore",
            message="invalid value encountered in sqrt",
            category=RuntimeWarning,
        )
        return model.fit(cov_type="cluster", cov_kwds={"groups": data["firm_id"]})


def result_row(group_name: str, data: pd.DataFrame, result) -> dict[str, object]:
    estimate = float(result.params["digital"])
    std_error = float(result.bse["digital"])
    return {
        "size_group": group_name,
        "coefficient": estimate,
        "std_error_cluster_firm": std_error,
        "t_value": float(result.tvalues["digital"]),
        "p_value": float(result.pvalues["digital"]),
        "ci_low": estimate - 1.96 * std_error,
        "ci_high": estimate + 1.96 * std_error,
        "n_obs": int(result.nobs),
        "n_firms": int(data["firm_id"].nunique()),
        "significant_at_5pct": bool(result.pvalues["digital"] < SIGNIFICANCE_LEVEL),
    }


def save_outputs(results: pd.DataFrame) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results.to_csv(RESULTS_FILE, index=False)

    plot_data = results.set_index("size_group").loc[["large", "small"]].reset_index()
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
    ax.set_xticklabels(["Large firms", "Small firms"])
    ax.set_ylabel("Coefficient on digital")
    ax.set_title("T2 DID Estimates by Firm Size")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIGURE_FILE, dpi=180)
    plt.close(fig)


def print_report(
    results: pd.DataFrame, size_cutoff: float, data: pd.DataFrame
) -> None:
    large = results.loc[results["size_group"] == "large"].iloc[0]
    small = results.loc[results["size_group"] == "small"].iloc[0]
    coefficient_difference = float(large["coefficient"] - small["coefficient"])
    same_sign = large["coefficient"] * small["coefficient"] > 0
    larger_effect = "大企业" if abs(large["coefficient"]) > abs(small["coefficient"]) else "小企业"

    if same_sign and abs(coefficient_difference) > 0:
        judgment = (
            f"两组估计方向一致，但绝对值较大的组为{larger_effect}，"
            "提示数字化转型效应存在规模异质性差异。"
        )
    elif same_sign:
        judgment = "两组估计方向和大小基本一致，未见明显规模异质性。"
    else:
        judgment = "两组估计符号相反，数字化转型效应可能对企业规模较为敏感。"

    print("T2 企业规模异质性分析（合成模拟数据，不构成真实世界因果证据）")
    print(f"企业平均规模中位数分界值 = {size_cutoff:.6f}")
    print(f"大企业组：系数 = {large['coefficient']:.6f}，p = {large['p_value']:.6f}，N = {int(large['n_obs'])}")
    print(f"小企业组：系数 = {small['coefficient']:.6f}，p = {small['p_value']:.6f}，N = {int(small['n_obs'])}")
    print(f"组间系数差（大企业 - 小企业） = {coefficient_difference:.6f}")
    print(f"判定：{judgment}")
    print("方案一输出（可直接复制回填 T2.md）：")
    print(f"- 大规模企业组：系数={large['coefficient']:.6f}，p={large['p_value']:.6f}")
    print(f"- 小规模企业组：系数={small['coefficient']:.6f}，p={small['p_value']:.6f}")
    print(
        "- 对比组间差异："
        f"大企业组减小企业组的系数差为 {coefficient_difference:.6f}，"
        f"大企业组 N={int(large['n_obs'])}，小企业组 N={int(small['n_obs'])}。"
    )
    print(f"- 符合预期 / 异常之处：{judgment}")
    print(
        "- 如果异常，可能原因是什么？下一步怎么改："
        "可能来自规模分组阈值、组内样本量或处理效应差异；可进一步使用交互项模型和正式组间系数检验。"
    )
    print(f"CSV 输出：{RESULTS_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")
    print(f"有效观测总数：{int(data.shape[0])}")


def main() -> None:
    data, size_cutoff = assign_size_groups(load_data())
    rows = []
    for group_name in ["large", "small"]:
        group_data = data.loc[data["size_group"] == group_name].copy()
        if group_data.empty:
            raise ValueError(f"The {group_name} firm group has no observations.")
        rows.append(result_row(group_name, group_data, estimate_group_model(group_data)))

    results = pd.DataFrame(rows)
    save_outputs(results)
    print_report(results, size_cutoff, data)


if __name__ == "__main__":
    main()