# SQL 검수 데모 — 판매 데이터 통합 · 검증을 SQL로

[04 · 판매 데이터 통합 · 검증 프로그램](../README.md#04--판매-데이터-통합--검증-프로그램)의 검수 로직을
**SQL로 다시 구현한 개인 데모**입니다. 실무에서는 pandas로 처리한 단계를, 데이터베이스에서도 같은 기준으로 검증할 수 있도록 옮겼습니다.

- 데이터는 모두 **가상**입니다 (`data/generate_data.py`가 생성, 브랜드 · 판매처 이름도 가상)
- 검수 SQL이 잡아야 할 문제를 **정해진 개수만큼 일부러 넣고**, 그 개수를 정확히 잡는지 테스트로 확인합니다
- 표준 라이브러리만 사용 (Python `sqlite3` · `csv`), 설치 없이 실행

## 실행

```bash
python data/generate_data.py    # 가상 데이터 생성 (CSV 4개)
python run_checks.py            # 검수 실행 → results/report.md
python -m pytest -q tests       # 7개 테스트
```

## 검수 항목과 결과

| SQL | 검수 내용 | 처리 방식 | 사용한 SQL | 결과 |
|---|---|---|---|---|
| `01_text_rows.sql` | 번호 형식(A0n-nnnnn)이 아닌 텍스트 행 | 제외 | `GLOB` 패턴 | 12건 |
| `02_network_mismatch.sql` | 웹 모델명 4G/5G ↔ 기준표 네트워크 불일치 | **제안만** (사람이 확정) | `JOIN` · `CASE` · 후보 `LEFT JOIN` | 6건 |
| `03_region_fix.sql` | 일반 모델 ↔ 지역판 판정 (양방향) | 자동 적용 | `CTE` · `COALESCE` · 조건부 `LEFT JOIN` | 7건 |
| `04_duplicates.sql` | 같은 데이터가 두 파일에 들어간 경우 | 두 번째부터 제외 | `ROW_NUMBER() OVER (PARTITION BY …)` | 20행 |
| `05_channel_change.sql` | 지난달 대비 ±50% · 신규 · 사라진 판매처 | 점검 목록 | `FULL OUTER JOIN` · `printf` | 2건 |
| `06_final_summary.sql` | 정리 후 나라별 합계 | 최종 집계 | `GROUP BY` · `COUNT(DISTINCT)` | 8개국 |

전체 결과 표: [`results/report.md`](results/report.md)

## 검증 방식

- **개수 검증**: 데이터 생성기가 넣은 문제 수(`EXPECTED`)와 SQL이 찾은 수가 같아야 통과
- **합계 보존**: 정리 후 합계 = 원본 합계 − 텍스트 행 − 중복 행 (숫자가 새로 생기거나 사라지지 않음)
- **테스트가 진짜 잡는지**: 지역 판정 SQL의 한쪽 조건을 일부러 지우면 테스트가 실패하는 것을 확인

## 실무 버전과의 관계

| | 실무 (04 프로젝트) | 이 데모 |
|---|---|---|
| 데이터 | 수집 파일 21개 · 40,224행 | 가상 185행 |
| 처리 | Python · pandas | SQL (SQLite) |
| 사람 판단 | 검토 화면에서 확정 · 보정이력 | 제안 컬럼(`proposed_serial`)까지 |
| 검증 | 정답 파일과 칸 단위 비교 · pytest 285개 | 주입한 문제 개수 · 합계 보존 · pytest 7개 |

> Claude Code와 함께 작성했습니다. 쿼리 설계 · 검수 기준 · 테스트 기준은 실무 프로젝트에서 정한 규칙을 따랐습니다.
