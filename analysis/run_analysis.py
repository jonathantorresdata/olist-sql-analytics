"""Run every business question in sql/, save the results to outputs/ and the charts to docs/img/.

Usage: python analysis/run_analysis.py   (needs data/olist.duckdb from analysis/build_db.py)
"""

import logging
import sys
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "olist.duckdb"
SQL_DIR = ROOT / "sql"
OUT_DIR = ROOT / "outputs"
IMG_DIR = ROOT / "docs" / "img"

BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.titlecolor": INK, "axes.titlesize": 14, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.8, "legend.frameon": False,
})


def run_queries() -> dict[str, pd.DataFrame]:
    results = {}
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        for path in sorted(SQL_DIR.glob("*.sql")):
            df = con.execute(path.read_text()).df()
            df.to_csv(OUT_DIR / f"{path.stem}.csv", index=False)
            results[path.stem] = df
            logger.info("%-24s %4d rows", path.stem, len(df))
    return results


def save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(IMG_DIR / f"{name}.png", dpi=150)
    plt.close(fig)


def chart_revenue(df):
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(df["month"], df["revenue"] / 1000, color=BLUE, linewidth=2, marker="o", markersize=4)
    peak = df.loc[df["revenue"].idxmax()]
    ax.annotate(f"Black Friday\n{peak['revenue'] / 1000:,.0f} k", (peak["month"], peak["revenue"] / 1000),
                xytext=(-115, -35), textcoords="offset points", color=INK, fontsize=10,
                arrowprops={"arrowstyle": "-", "color": MUTED})
    ax.set_title("Monthly revenue grew 7x in 2017, then flattened in 2018")
    ax.set_ylabel("Revenue (thousand BRL)")
    ax.set_ylim(bottom=0)
    save(fig, "01_monthly_revenue")


def chart_cohorts(df):
    table = df[df["month_number"] > 0].pivot(index="cohort_month", columns="month_number", values="retention_pct")
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.imshow(table.values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(table.shape[1]), [f"+{c}" for c in table.columns])
    ax.set_yticks(range(table.shape[0]), [d.strftime("%Y-%m") for d in pd.to_datetime(table.index)])
    for (r, c), v in pd.DataFrame(table.values).stack().items():
        ax.text(c, r, f"{v:.2f}", ha="center", va="center", fontsize=8, color="#ffffff" if v > 0.6 else INK)
    ax.grid(False)
    ax.set_title("Less than 1 % of new customers buy again in any later month")
    ax.set_xlabel("Months after the first purchase")
    ax.set_ylabel("First purchase month")
    save(fig, "02_cohort_retention")


def chart_rfm(df):
    labels = df["segment"].str[3:]
    y = range(len(df))
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.barh([i - 0.2 for i in y], df["customers_pct"], height=0.38, color=BLUE, label="% of customers")
    ax.barh([i + 0.2 for i in y], df["revenue_pct"], height=0.38, color=ORANGE, label="% of revenue")
    ax.set_yticks(list(y), labels)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Share (%)")
    ax.set_title("15 % of customers are big spenders at risk: 29 % of revenue")
    ax.legend(loc="upper right")
    save(fig, "03_rfm_segments")


def chart_pareto(df):
    n80 = int((df["cumulative_pct"] < 80).sum()) + 1
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(df["rank"], df["cumulative_pct"], color=BLUE, linewidth=2)
    ax.axhline(80, color=MUTED, linewidth=1, linestyle="--")
    ax.axvline(n80, color=MUTED, linewidth=1, linestyle="--")
    ax.annotate(f"{n80} of {len(df)} categories = 80 % of revenue", (n80, 80), xytext=(12, -28),
                textcoords="offset points", color=INK, fontsize=10)
    ax.set_title(f"Revenue is spread: it takes {n80} categories to reach 80 %")
    ax.set_xlabel("Categories ranked by revenue")
    ax.set_ylabel("Cumulative share of revenue (%)")
    ax.set_ylim(0, 100)
    save(fig, "04_category_pareto")


def chart_delays(df):
    labels = df["delay_bucket"].str[3:]
    colors = [ORANGE if "late" in b else BLUE for b in df["delay_bucket"]]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    bars = ax.bar(labels, df["bad_review_pct"], color=colors, width=0.6)
    ax.bar_label(bars, labels=[f"{v:.0f} %" for v in df["bad_review_pct"]], color=INK, padding=3)
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("Orders with a 1-2 star review (%)")
    ax.set_title("One week late and half of the reviews are bad")
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)],
              labels=["On time or early", "Late"], loc="upper left")
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    save(fig, "05_delay_vs_reviews")


def chart_states(df):
    df = df.sort_values("avg_delivery_days")
    colors = [ORANGE if s == "SP" else BLUE for s in df["state"]]
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.barh(df["state"], df["avg_delivery_days"], color=colors, height=0.6)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Average days from purchase to delivery")
    ax.set_title("Customers far from São Paulo wait up to 2.7x longer")
    save(fig, "06_state_logistics")


def main() -> int:
    if not DB_PATH.exists():
        logger.error("Database not found: %s. Run analysis/build_db.py first.", DB_PATH)
        return 1
    OUT_DIR.mkdir(exist_ok=True)
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    r = run_queries()
    chart_revenue(r["01_monthly_revenue"])
    chart_cohorts(r["02_cohort_retention"])
    chart_rfm(r["03_rfm_segments"])
    chart_pareto(r["04_category_pareto"])
    chart_delays(r["05_delay_vs_reviews"])
    chart_states(r["06_state_logistics"])
    logger.info("Results in %s, charts in %s", OUT_DIR, IMG_DIR)
    return 0


if __name__ == "__main__":
    sys.exit(main())
