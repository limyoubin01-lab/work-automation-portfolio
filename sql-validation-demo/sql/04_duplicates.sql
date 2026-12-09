-- 같은 데이터가 여러 파일에 들어간 경우 (두 번 읽힘) — 윈도 함수로 두 번째부터 표시
WITH ranked AS (
    SELECT file_id, country, channel, model_web, serial_raw, units,
           ROW_NUMBER() OVER (PARTITION BY country, channel, model_web, serial_raw, units
                              ORDER BY file_id) AS seen
    FROM raw_sales
)
SELECT file_id AS duplicated_in, country, channel, COUNT(*) AS dup_rows, SUM(units) AS dup_units
FROM ranked
WHERE seen > 1
GROUP BY file_id, country, channel
ORDER BY dup_rows DESC;
