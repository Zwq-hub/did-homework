"""R1: formal pre-trend test using a two-way fixed-effects event study."""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "digital_transformation_firm_panel.csv"
OUTPUT_DIR = ROOT / "output"
EVENT_RESULTS_FILE = OUTPUT_DIR / "R1_event_study.csv"
JOINT_TEST_FILE = OUTPUT_DIR / "R1_pretrend_joint_test.csv"
FIGURE_FILE = OUTPUT_DIR / "R1_event_study.png"

REQUIRED_COLUMNS = {
    "firm_id",
    "year",
    "treated",
    "relative_year",
    "log_tfp",
    "capital_intensity",
    "export_share",
    "soe",
}
EVENT_WINDOW = range(-4, 5)
BASE_PERIOD = -1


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


def build_event_variables(data: pd.DataFrame) -> tuple[pd.DataFrame, list[int]]:
    data = data.copy()
    event_periods = [period for period in EVENT_WINDOW if period != BASE_PERIOD]
    for period in event_periods:
        suffix = f"m{abs(period)}" if period < 0 else f"p{period}"
        variable = f"event_{suffix}"
        data[variable] = (
            (data["treated"] == 1) & (data["relative_year"] == period)
        ).astype(int)
    return data, event_periods


def estimate_event_study(data: pd.DataFrame, event_periods: list[int]):
    event_terms = []
    for period in event_periods:
        suffix = f"m{abs(period)}" if period < 0 else f"p{period}"
        event_terms.append(f"event_{suffix}")

    formula = (
        "log_tfp ~ "
        + " + ".join(event_terms)
        + " + capital_intensity + export_share + soe"
        + " + C(firm_id) + C(year)"
    )
    model = smf.ols(formula, data=data)
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore",
            message="invalid value encountered in sqrt",
            category=RuntimeWarning,
        )
        return model.fit(cov_type="cluster", cov_kwds={"groups": data["firm_id"]})


def collect_event_results(result, event_periods: list[int]) -> pd.DataFrame:
    rows = []
    for period in sorted(EVENT_WINDOW):
        if period == BASE_PERIOD:
            rows.append(
                {
                    "relative_year": period,
                    "term": "reference_period",
                    "estimate": 0.0,
                    "std_error": float("nan"),
                    "t_value": float("nan"),
                    "p_value": float("nan"),
                    "ci_low": float("nan"),
                    "ci_high": float("nan"),
                }
            )
            continue

        suffix = f"m{abs(period)}" if period < 0 else f"p{period}"
        term = f"event_{suffix}"
        estimate = result.params[term]
        std_error = result.bse[term]
        rows.append(
            {
                "relative_year": period,
                "term": term,
                "estimate": estimate,
                "std_error": std_error,
                "t_value": result.tvalues[term],
                "p_value": result.pvalues[term],
                "ci_low": estimate - 1.96 * std_error,
                "ci_high": estimate + 1.96 * std_error,
            }
        )
    return pd.DataFrame(rows)


def run_joint_pretrend_test(result, event_periods: list[int]) -> tuple[float, float]:
    pretrend_terms = []
    for period in event_periods:
        if period >= BASE_PERIOD:
            continue
        suffix = f"m{abs(period)}"
        pretrend_terms.append(f"event_{suffix} = 0")

    test_result = result.f_test(", ".join(pretrend_terms))
    return float(test_result.fvalue), float(test_result.pvalue)


def save_outputs(
    event_results: pd.DataFrame,
    f_statistic: float,
    p_value: float,
    n_obs: int,
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    event_results.to_csv(EVENT_RESULTS_FILE, index=False)
    pd.DataFrame(
        [
            {
                "test": "joint_test_pre_treatment_coefficients",
                "f_statistic": f_statistic,
                "p_value": p_value,
                "n_obs": n_obs,
                "n_pretrend_coefficients": 3,
            }
        ]
    ).to_csv(JOINT_TEST_FILE, index=False)

    plot_data = event_results.sort_values("relative_year")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.axhline(0, color="#555555", linewidth=1, linestyle="--")
    ax.axvline(-0.5, color="#AE0B2A", linewidth=1.2, linestyle=":")
    ax.errorbar(
        plot_data["relative_year"],
        plot_data["estimate"],
        yerr=[
            plot_data["estimate"] - plot_data["ci_low"],
            plot_data["ci_high"] - plot_data["estimate"],
        ],
        fmt="o-",
        color="#003153",
        ecolor="#00A8CC",
        capsize=3,
        linewidth=1.8,
        label="Event-study estimate",
    )
    ax.set_title("R1 Event-Study Estimates with 95% CI")
    ax.set_xlabel("Years relative to digital adoption")
    ax.set_ylabel("Coefficient relative to year -1")
    ax.set_xticks(sorted(EVENT_WINDOW))
    ax.legend(frameon=False)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIGURE_FILE, dpi=180)
    plt.close(fig)


def print_report(
    event_results: pd.DataFrame,
    f_statistic: float,
    p_value: float,
    n_obs: int,
) -> None:
    pretrend = event_results[event_results["relative_year"] < BASE_PERIOD]
    pretrend_flat = bool(
        p_value >= 0.05
        and (pretrend["ci_low"] <= 0).all()
        and (pretrend["ci_high"] >= 0).all()
    )

    print("R1 平行趋势正式检验（合成模拟数据，不构成真实世界因果证据）")
    print("事件研究系数：")
    for row in event_results.itertuples(index=False):
        if row.term == "reference_period":
            print(f"  relative_year={row.relative_year}: 基准期")
        else:
            print(
                f"  relative_year={row.relative_year}: "
                f"estimate={row.estimate:.6f}, std_error={row.std_error:.6f}, "
                f"p_value={row.p_value:.6f}"
            )
    print(f"处理前系数联合检验 F = {f_statistic:.6f}")
    print(f"处理前系数联合检验 p = {p_value:.6f}")
    print(f"样本观测数量 N = {n_obs}")
    print(f"事件研究图处理前是否平坦：{'是' if pretrend_flat else '否'}")
    if p_value < 0.05:
        print("处理前趋势存在差异风险")
    else:
        print("未发现处理前趋势存在统计显著差异")
    print(f"本项检验判定：{'通过' if pretrend_flat else '警示'}")
    print("方案一输出（可直接复制回填 R1.md）：")
    print(f"处理前系数联合检验 F = {f_statistic:.6f}")
    print(f"处理前系数联合检验 p = {p_value:.6f}")
    print(f"样本观测数量 N = {n_obs}")
    print(f"事件研究图处理前是否平坦：{'是' if pretrend_flat else '否'}")
    if pretrend_flat:
        print("未发现处理前趋势存在统计显著差异")
    else:
        print("处理前趋势存在差异风险")
    print(
        "- 符合预期 / 异常之处："
        f"{'通过：未发现处理前趋势存在统计显著差异。' if pretrend_flat else '警示：处理前趋势存在差异风险。'}"
    )
    print(
        "- 如果异常，可能原因是什么？下一步怎么改："
        "若处理前联合检验 p<0.05，应检查处理组选择、处理时点设定和模型规格。"
    )
    print(f"CSV 输出：{EVENT_RESULTS_FILE.relative_to(ROOT)}")
    print(f"联合检验 CSV：{JOINT_TEST_FILE.relative_to(ROOT)}")
    print(f"PNG 输出：{FIGURE_FILE.relative_to(ROOT)}")


def main() -> None:
    data = load_data()
    data, event_periods = build_event_variables(data)
    result = estimate_event_study(data, event_periods)
    event_results = collect_event_results(result, event_periods)
    f_statistic, p_value = run_joint_pretrend_test(result, event_periods)
    save_outputs(event_results, f_statistic, p_value, int(result.nobs))
    print_report(event_results, f_statistic, p_value, int(result.nobs))


if __name__ == "__main__":
    main()



