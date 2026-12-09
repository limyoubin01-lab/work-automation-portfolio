# 검수 결과 (가상 데이터)

취합 행 수: **185행**

## 1차 · 번호 형식이 아닌 텍스트 행 (제외) — 12건
`sql/01_text_rows.sql`

| file_id | country | channel | model_web | serial_raw | units |
|---|---|---|---|---|---|
| F01 | China | Shop 5 | Refurbished phone (used) | not clear | 20 |
| F01 | France | Shop 2 | Refurbished phone (used) | N/A | 23 |
| F01 | Germany | Shop 1 | Unknown device | - | 28 |
| F01 | India | Shop 6 | Unknown device | N/A | 14 |
| F01 | UK | Shop 3 | Bundle set | - | 14 |
| F01 | USA | Shop 4 | Bundle set | - | 17 |
| F02 | Brazil | Shop 8 | Refurbished phone (used) | N/A | 21 |
| F02 | France | Shop 2 | Unknown device | N/A | 25 |
| F02 | Germany | Shop 1 | Bundle set | - | 18 |
| F02 | Thailand | Shop 7 | Refurbished phone (used) | N/A | 11 |
| F02 | UK | Shop 3 | Unknown device | - | 9 |
| F02 | USA | Shop 4 | Refurbished phone (used) | N/A | 4 |

## 2차 · 네트워크 표기 불일치 (제안만) — 6건
`sql/02_network_mismatch.sql`

| country | channel | model_web | serial_raw | spec_network | web_network | proposed_serial |
|---|---|---|---|---|---|---|
| Brazil | Shop 8 | Model E1 5G | A01-10401 | 4G | 5G | A01-10402 |
| France | Carrier 2 | Model B1 5G | A01-10101 | 4G | 5G | A01-10102 |
| Germany | Carrier 1 | Model A1 5G | A01-10001 | 4G | 5G | A01-10002 |
| Thailand | Shop 7 | Model F1 5G | A01-10501 | 4G | 5G | A01-10502 |
| UK | Carrier 3 | Model C1 5G | A01-10201 | 4G | 5G | A01-10202 |
| USA | Carrier 4 | Model D1 5G | A01-10301 | 4G | 5G | A01-10302 |

## 4차 · 지역판 ↔ 일반 모델 (자동 적용) — 7건
`sql/03_region_fix.sql`

| row_id | country | channel | model_web | serial_raw | change_type | fixed_serial |
|---|---|---|---|---|---|---|
| 159 | China | Shop 5 | Model A1 (import) | A01-10001 | 일반 → 지역판 | A02-10001 |
| 160 | China | Shop 5 | Model B1 (import) | A01-10101 | 일반 → 지역판 | A02-10101 |
| 161 | India | Shop 6 | Model C1 (import) | A01-10201 | 일반 → 지역판 | A02-10201 |
| 162 | India | Shop 6 | Model D1 (import) | A01-10301 | 일반 → 지역판 | A02-10301 |
| 163 | Germany | Shop 1 | Model A1 CN | A02-10001 | 지역판 → 일반 | A01-10001 |
| 164 | UK | Shop 3 | Model C1 IN | A02-10201 | 지역판 → 일반 | A01-10201 |
| 165 | USA | Shop 4 | Model D1 IN | A02-10301 | 지역판 → 일반 | A01-10301 |

## 두 파일에 중복으로 들어간 데이터 — 20건
`sql/04_duplicates.sql`

| duplicated_in | country | channel | dup_rows | dup_units |
|---|---|---|---|---|
| F05 | Thailand | Shop 7 | 12 | 1923 |
| F05 | Brazil | Shop 8 | 8 | 1252 |

## 지난달 대비 판매처 변동 (±50% · 신규 · 사라짐) — 2건
`sql/05_channel_change.sql`

| country | channel | prev_units | this_units | change |
|---|---|---|---|---|
| Brazil | Shop 9 | 812 |  | 사라짐 |
| Thailand | Shop 7 | 574 | 2009 | +250% |

## 정리 후 나라별 합계 — 8건
`sql/06_final_summary.sql`

| country | rows_kept | units | channels |
|---|---|---|---|
| Germany | 26 | 6263 | 2 |
| USA | 26 | 5529 | 2 |
| France | 25 | 5346 | 2 |
| UK | 26 | 4043 | 2 |
| India | 12 | 2800 | 1 |
| China | 12 | 2554 | 1 |
| Brazil | 13 | 2136 | 1 |
| Thailand | 13 | 1998 | 1 |
