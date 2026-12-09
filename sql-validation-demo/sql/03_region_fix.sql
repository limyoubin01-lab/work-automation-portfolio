-- [4차] 지역 판정 (자동 적용)
--  · 일반 모델이 지역 나라(CN/IN)에서 팔리면 → 그 지역판 번호로
--  · 지역판이 다른 나라에서 팔리면           → 일반 모델 번호로
WITH sales AS (
    SELECT r.rowid AS row_id, r.*, s.region AS model_region, s.generic_serial,
           m.region AS country_region
    FROM raw_sales r
    JOIN spec_master s ON s.serial = r.serial_raw
    LEFT JOIN region_map m ON m.country = r.country
)
SELECT row_id, country, channel, model_web, serial_raw,
       CASE WHEN model_region = '' THEN '일반 → 지역판' ELSE '지역판 → 일반' END AS change_type,
       COALESCE(v.serial, sales.generic_serial)                            AS fixed_serial
FROM sales
LEFT JOIN spec_master v                       -- 이 나라의 지역판
       ON v.generic_serial = sales.serial_raw AND v.region = sales.country_region
WHERE (model_region = '' AND country_region IS NOT NULL AND v.serial IS NOT NULL)
   OR (model_region <> '' AND (country_region IS NULL OR country_region <> model_region))
ORDER BY change_type, country;
