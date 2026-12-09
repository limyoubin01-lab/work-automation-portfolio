"""가상 데이터에 일부러 넣은 문제를 SQL이 정확히 그 개수만큼 잡는지 확인한다."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data"))

import run_checks  # noqa: E402
from generate_data import EXPECTED  # noqa: E402


def rows_of(name):
    return run_checks.run(run_checks.connect(), name)


def test_raw_row_count():
    con = run_checks.connect()
    assert con.execute("SELECT COUNT(*) FROM raw_sales").fetchone()[0] == EXPECTED["raw_rows"]


def test_text_rows():
    _, rows = rows_of("01_text_rows.sql")
    assert len(rows) == EXPECTED["text_rows"]


def test_network_mismatch_has_proposal():
    cols, rows = rows_of("02_network_mismatch.sql")
    assert len(rows) == EXPECTED["network_mismatch"]
    assert all(r[cols.index("proposed_serial")] for r in rows)


def test_region_fix_both_directions():
    cols, rows = rows_of("03_region_fix.sql")
    assert len(rows) == EXPECTED["region_fix"]
    kinds = {r[cols.index("change_type")] for r in rows}
    assert kinds == {"일반 → 지역판", "지역판 → 일반"}


def test_duplicates():
    cols, rows = rows_of("04_duplicates.sql")
    assert sum(r[cols.index("dup_rows")] for r in rows) == EXPECTED["duplicate_rows"]


def test_channel_alerts():
    cols, rows = rows_of("05_channel_change.sql")
    assert len(rows) == EXPECTED["channel_alerts"]
    assert {r[cols.index("change")] for r in rows} & {"사라짐"}


def test_totals_preserved_after_dedup():
    """정리 후 합계 = 원본 합계 − 텍스트 행 − 중복 행 (숫자가 새로 생기거나 사라지지 않음)."""
    con = run_checks.connect()
    raw = con.execute("SELECT SUM(units) FROM raw_sales").fetchone()[0]
    text = sum(r[-1] for r in run_checks.run(con, "01_text_rows.sql")[1])
    cols, dup = run_checks.run(con, "04_duplicates.sql")
    dup_units = sum(r[cols.index("dup_units")] for r in dup)
    cols, final = run_checks.run(con, "06_final_summary.sql")
    assert sum(r[cols.index("units")] for r in final) == raw - text - dup_units
