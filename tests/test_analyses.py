"""Sanity checks: every business query runs and its numbers obey basic rules of the business."""

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "olist.duckdb"

pytestmark = pytest.mark.skipif(not DB_PATH.exists(), reason="run analysis/build_db.py first")


def query(name):
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        return con.execute((ROOT / "sql" / f"{name}.sql").read_text()).df()


def test_monthly_revenue_covers_20_complete_months():
    df = query("01_monthly_revenue")
    assert len(df) == 20
    assert (df["revenue"] > 0).all()


def test_cohort_month_zero_is_always_100_percent():
    df = query("02_cohort_retention")
    assert (df.loc[df["month_number"] == 0, "retention_pct"] == 100).all()
    assert (df["retention_pct"] <= 100).all()


def test_rfm_segments_cover_every_customer_once():
    df = query("03_rfm_segments")
    assert df["customers_pct"].sum() == pytest.approx(100, abs=0.5)
    assert df["revenue_pct"].sum() == pytest.approx(100, abs=0.5)


def test_pareto_ends_at_100_percent():
    df = query("04_category_pareto")
    assert df["cumulative_pct"].iloc[-1] == pytest.approx(100)
    assert df["cumulative_pct"].is_monotonic_increasing


def test_delay_buckets_do_not_duplicate_orders():
    df = query("05_delay_vs_reviews")
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        delivered_with_review = con.execute("""
            SELECT COUNT(DISTINCT o.order_id) FROM orders o JOIN reviews r USING (order_id)
            WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
        """).fetchone()[0]
    assert df["orders"].sum() == delivered_with_review


def test_state_logistics_only_large_samples():
    df = query("06_state_logistics")
    assert (df["orders"] >= 500).all()
    assert df["late_pct"].between(0, 100).all()


def test_rfm_segments_are_deterministic():
    """NTILE splits ties arbitrarily unless the ORDER BY has a tie-breaker: two runs must agree."""
    assert query("03_rfm_segments").equals(query("03_rfm_segments"))
