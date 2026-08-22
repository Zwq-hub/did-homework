"""R5: sensitivity of inference to the clustering level."""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
RESULTS_FILE = OUTPUT_DIR / "R5_cluster_level_results.csv"
FIGURE_FILE = OUTPUT_DIR / "R5_cluster_level_comparison.png"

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
    return data


def estimate_model(data: pd.DataFrame, cluster_column: str):
    formula = (
        "log_tfp ~ digital + capital_intensity + export_share + soe"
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
            cov_type="cluster",
            cov_kwds={"groups": data[cluster_column]},
        )


def collect_result(data: pd.DataFrame, cluster_column: str) -> dict[str, object]:
    result = estimate_model(data, cluster_column)
    return {
        "cluster_level": cluster_column,
        "n_clusters": int(data[cluster_column].nunique()),
        "coefficient": float(result.params["digital"]),
        "std_error": float(result.bse["digital"]),
        "t_value": float(result.tvalues["digital"]),
        "p_value": float(result.pvalues["digital"]),
        "n_obs": int(result.nobs),
        "significant_at_5pct": bool(result.pvalues["digital"] < SIGNIFICANCE_LEVEL),
    }


def add_comparison_fields(
    results: list[dict[str, object]],
) -> list[dict[str, object]]:
    firm_result = next(
        item for item in results if item["cluster_level"] == "firm_id"
    )
    firm_p_value = float(firm_result["p_value"])
    firm_significant = bool(firm_result["significant_at_5pct"])
    enriched = []
    for item in results:
        enriched.append(
            {
                **item,
                "firm_cluster_std_error": float(firm_result["std_error"]),
                "firm_cluster_p_value": firm_p_value,
                "p_value_change_vs_firm": float(item["p_value"]) - firm_p_value,
                "significance_preserved_vs_firm": bool(
                    item["significant_at_5pct"] == firm_significant
                ),
            }
        )
    return enriched


def save_outputs(results: list[dict[str, object]]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    result_table = pd.DataFrame(results)
    result_table.to_csv(RESULTS_FILE, index=False)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8))
    labels = result_table["cluster_level"].tolist()
    colors = ["#003153", "#AE0B2A"]
    axes[0].bar(labels, result_table["std_error"], color=colors, edgecolor="white")
    axes[0].set_title("Clustered standard errors")
    axes[0].set_ylabel("SE of digital coefficient")
    axes[1].bar(labels, result_table["p_value"], color=colors, edgecolor="white")
    axes[1].axhline(
        SIGNIFICANCE_LEVEL,
        color="#555555",
        linewidth=1.2,
        linestyle="--",
        label="5% threshold",
    )
    axes[1].set_title("P-values by clustering level")
    axes[1].set_ylabel("p-value")
    axes[1].legend(frameon=False)
    for axis in axes:
        axis.grid(axis="y", alpha=0.25)
    fig.suptitle("R5 Sensitivity to Cluster Level")
    fig.tight_layout()
    fig.savefig(FIGURE_FILE, dpi=180)
    plt.close(fig)


def print_report(results: list[dict[str, object]]) -> None:
    firm_result = next(
        item for item in results if item["cluster_level"] == "firm_id"
    )
    industry_result = next(
        item for item in results if item["cluster_level"] == "industry"
    )
    firm_significant = bool(firm_result["significant_at_5pct"])
    industry_significant = bool(industry_result["significant_at_5pct"])
    if firm_significant == industry_significant:
        judgment = "通过：更换聚类层级后 5% 显著性结论保持。"
    else:
        judgment = "警示：显著性结论对聚类层级敏感，应谨慎解释。"

    print("R5 改变聚类层级检验（合成模拟数据，不构成真实世界因果证据）")
    for item in results:
        print(
            f"聚类 {item['cluster_level']}（{item['n_clusters']} 个聚类组）："
            f"coefficient={item['coefficient']:.6f}, "
            f"std_error={item['std_error']:.6f}, "
            f"p_value={item['p_value']:.6f}, N={item['n_obs']}"
        )
    print("图形解读：左图比较聚类标准误，右图比较 p 值，虚线为 5% 显著性阈值。")
    print(judgment)
    print()
    print("方案一输出（可直接复制回填 R5.md）：")
    print(
        f"- 聚类firm_id：系数={firm_result['coefficient']:.6f}，"
        f"p={firm_result['p_value']:.6f}"
    )
    print(
        f"- 聚类industry：系数={industry_result['coefficient']:.6f}，"
        f"p={industry_result['p_value']:.6f}"
    )
    print(f"- 符合预期 / 异常之处：{judgment}")
    print(
        "- 如果异常，可能原因是什么？下一步怎么改："
        "行业聚类组数较少时标准误和 p 值可能不稳定；应报告聚类组数，并考虑小样本聚类修正或更细聚类层级。"
    )
    print(f"CSV 输出：{RESULTS_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")


def main() -> None:
    data = load_data()
    results = [
        collect_result(data, "firm_id"),
        collect_result(data, "industry"),
    ]
    results = add_comparison_fields(results)
    save_outputs(results)
    print_report(results)


if __name__ == "__main__":
    """R5: sensitivity of inference to the standard‑error clustering level."""
main()


from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
FIRM_RESULTS_FILE = OUTPUT_DIR / "R5_cluster_firm_id.csv"
INDUSTRY_RESULTS_FILE = OUTPUT_DIR / "R5_cluster_industry.csv"
COMPARISON_FILE = OUTPUT_DIR / "R5_cluster_comparison.csv"
FIGURE_FILE = OUTPUT_DIR / "R5_cluster_comparison.png"

BASE_CONTROLS = ["capital_intensity", "export_share", "soe"]
REQUIRED_COLUMNS = {
    "firm_id",
    "year",
    "industry",
    "digital",
    "log_tfp",
    *BASE_CONTROLS,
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


def estimate_model(data: pd.DataFrame, cluster_column: str):
    formula = (
        "log_tfp ~ digital + capital_intensity + export_share + soe"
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
            cov_type="cluster",
            cov_kwds={"groups": data[cluster_column]},
        )


def collect_result(result, cluster_column: str, data: pd.DataFrame) -> dict[str, object]:
    coefficient = float(result.params["digital"])
    p_value = float(result.pvalues["digital"])
    return {
        "cluster_level": cluster_column,
        "n_clusters": int(data[cluster_column].nunique()),
        "coefficient": coefficient,
        "std_error": float(result.bse["digital"]),
        "t_value": float(result.tvalues["digital"]),
        "p_value": p_value,
        "n_obs": int(result.nobs),
        "significant_at_5pct": bool(p_value < SIGNIFICANCE_LEVEL),
    }


def add_comparison_fields(
    result: dict[str, object], firm_result: dict[str, object]
) -> dict[str, object]:
    return {
        **result,
        "firm_cluster_coefficient": firm_result["coefficient"],
        "firm_cluster_std_error": firm_result["std_error"],
        "firm_cluster_p_value": firm_result["p_value"],
        "same_coefficient": bool(
            abs(float(result["coefficient"]) - float(firm_result["coefficient"]))
            < 1e-12
        ),
        "significance_same_at_5pct": bool(
            result["significant_at_5pct"] == firm_result["significant_at_5pct"]
        ),
    }


def save_outputs(
    firm_result: dict[str, object], industry_result: dict[str, object]
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([firm_result]).to_csv(FIRM_RESULTS_FILE, index=False)
    pd.DataFrame([industry_result]).to_csv(INDUSTRY_RESULTS_FILE, index=False)
    comparison = pd.DataFrame([firm_result, industry_result])
    comparison.to_csv(COMPARISON_FILE, index=False)

    fig, ax = plt.subplots(figsize=(8, 5))
    plot_data = comparison
    bars = ax.bar(
        plot_data["cluster_level"],
        plot_data["std_error"],
        color=["#003153", "#AE0B2A"],
        edgecolor="white",
        width=0.55,
    )
    ax.set_title("R5 Standard Errors under Alternative Clustering Levels")
    ax.set_ylabel("Clustered standard error on digital")
    ax.grid(axis="y", alpha=0.25)
    for bar, value in zip(bars, plot_data["std_error"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value,
            f"{value:.4f}",
            ha="center",
            va="bottom",
        )
    fig.tight_layout()
    fig.savefig(FIGURE_FILE, dpi=180)
    plt.close(fig)


def print_report(
    firm_result: dict[str, object], industry_result: dict[str, object]
) -> None:
    significance_preserved = bool(
        firm_result["significant_at_5pct"] == industry_result["significant_at_5pct"]
    )
    judgment = (
        "通过：更换聚类层级后 5% 显著性判断保持。"
        if significance_preserved
        else "警示：更换聚类层级后 5% 显著性判断发生变化，应谨慎解释。"
    )

    print("R5 改变聚类层级检验（合成模拟数据，不构成真实世界因果证据）")
    print(
        f"聚类 firm_id（{firm_result['n_clusters']} 个聚类）："
        f"coefficient={firm_result['coefficient']:.6f}, "
        f"std_error={firm_result['std_error']:.6f}, "
        f"p_value={firm_result['p_value']:.6f}, N={firm_result['n_obs']}"
    )
    print(
        f"聚类 industry（{industry_result['n_clusters']} 个聚类）："
        f"coefficient={industry_result['coefficient']:.6f}, "
        f"std_error={industry_result['std_error']:.6f}, "
        f"p_value={industry_result['p_value']:.6f}, N={industry_result['n_obs']}"
    )
    print(f"5% 显著性判断是否保持：{'是' if significance_preserved else '否'}")
    print(judgment)
    print("注意：行业聚类数量较少时，行业聚类 p 值应结合小聚类数谨慎解读。")
    print()
    print("方案一输出（可直接复制回填 R5.md）：")
    print(
        f"- 聚类firm_id：系数={firm_result['coefficient']:.6f}，"
        f"p={firm_result['p_value']:.6f}"
    )
    print(
        f"- 聚类industry：系数={industry_result['coefficient']:.6f}，"
        f"p={industry_result['p_value']:.6f}"
    )
    print(f"- 符合预期 / 异常之处：{judgment}")
    print(
        "- 如果异常，可能原因是什么？下一步怎么改："
        "聚类层级改变了允许的误差相关结构；应报告聚类数量，并考虑更合适的聚类或小聚类修正。"
    )
    print(f"企业聚类结果 CSV：{FIRM_RESULTS_FILE.relative_to(ROOT)}")
    print(f"行业聚类结果 CSV：{INDUSTRY_RESULTS_FILE.relative_to(ROOT)}")
    print(f"对比结果 CSV：{COMPARISON_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")


def main() -> None:
    data = load_data()
    firm_result = collect_result(
        estimate_model(data, "firm_id"), "firm_id", data
    )
    industry_result = collect_result(
        estimate_model(data, "industry"), "industry", data
    )
    save_outputs(firm_result, industry_result)
    print_report(firm_result, industry_result)


if __name__ == "__main__":
    main()