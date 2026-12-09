"""가상 판매 데이터를 SQLite에 올리고 검수 SQL을 차례로 실행한다.

    python data/generate_data.py   # 가상 데이터 만들기 (이미 있으면 생략 가능)
    python run_checks.py           # 검수 실행 → results/report.md

표준 라이브러리만 사용 (sqlite3, csv).
"""
import csv
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).parent
SQL = HERE / "sql"
DATA = HERE / "data"

CHECKS = [
    ("01_text_rows.sql", "1차 · 번호 형식이 아닌 텍스트 행 (제외)"),
    ("02_network_mismatch.sql", "2차 · 네트워크 표기 불일치 (제안만)"),
    ("03_region_fix.sql", "4차 · 지역판 ↔ 일반 모델 (자동 적용)"),
    ("04_duplicates.sql", "두 파일에 중복으로 들어간 데이터"),
    ("05_channel_change.sql", "지난달 대비 판매처 변동 (±50% · 신규 · 사라짐)"),
    ("06_final_summary.sql", "정리 후 나라별 합계"),
]


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.executescript((SQL / "00_schema.sql").read_text(encoding="utf-8"))
    for table in ("spec_master", "raw_sales", "prev_month", "region_map"):
        with open(DATA / f"{table}.csv", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        cols = list(rows[0].keys())
        con.executemany(
            f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
            [tuple(r[c] for c in cols) for r in rows],
        )
    return con


def run(con: sqlite3.Connection, name: str):
    cur = con.execute((SQL / name).read_text(encoding="utf-8"))
    return [d[0] for d in cur.description], cur.fetchall()


def to_md(cols, rows, limit=12) -> str:
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows[:limit]:
        out.append("| " + " | ".join("" if v is None else str(v) for v in r) + " |")
    if len(rows) > limit:
        out.append(f"\n… 외 {len(rows) - limit}행")
    return "\n".join(out)


def main() -> int:
    con = connect()
    raw = con.execute("SELECT COUNT(*) FROM raw_sales").fetchone()[0]
    report = ["# 검수 결과 (가상 데이터)", "", f"취합 행 수: **{raw}행**", ""]
    for name, title in CHECKS:
        cols, rows = run(con, name)
        n = sum(r[cols.index("dup_rows")] for r in rows) if name.startswith("04") else len(rows)
        print(f"{title:<40} {n:>4}건")
        report += [f"## {title} — {n}건", f"`sql/{name}`", "", to_md(cols, rows), ""]
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "report.md").write_text("\n".join(report), encoding="utf-8")
    print("→ results/report.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
