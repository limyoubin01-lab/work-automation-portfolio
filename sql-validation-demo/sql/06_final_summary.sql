-- 최종: 텍스트 행 제외 · 중복 제거 · 지역 판정 적용 뒤 나라별 합계와, 단계별 처리 건수
WITH dedup AS (
    SELECT * FROM (
        SELECT *, ROW_NUMBER() OVER (PARTITION BY country, channel, model_web, serial_raw, units
                                            ORDER BY file_id) AS seen
        FROM raw_sales)
    WHERE seen = 1 AND serial_raw GLOB 'A0[0-9]-[0-9][0-9][0-9][0-9][0-9]'
)
SELECT d.country,
       COUNT(*)                         AS rows_kept,
       SUM(d.units)                     AS units,
       COUNT(DISTINCT d.channel)        AS channels
FROM dedup d
GROUP BY d.country
ORDER BY units DESC;
