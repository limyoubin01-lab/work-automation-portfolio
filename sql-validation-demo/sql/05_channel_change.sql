-- 지난달 대비 판매처별 변동 (중복 제거 뒤 기준): 50% 넘게 변했거나, 생기거나, 사라진 판매처
WITH dedup AS (
    SELECT * FROM (
        SELECT *, ROW_NUMBER() OVER (PARTITION BY country, channel, model_web, serial_raw, units
                                     ORDER BY file_id) AS seen
        FROM raw_sales)
    WHERE seen = 1
),
this_month AS (SELECT country, channel, SUM(units) AS units FROM dedup GROUP BY country, channel),
joined AS (
    SELECT COALESCE(t.country, p.country) AS country, COALESCE(t.channel, p.channel) AS channel,
           p.units AS prev_units, t.units AS this_units
    FROM this_month t
    FULL OUTER JOIN prev_month p ON p.country = t.country AND p.channel = t.channel
)
SELECT country, channel, prev_units, this_units,
       CASE WHEN prev_units IS NULL THEN '신규'
            WHEN this_units IS NULL THEN '사라짐'
            ELSE printf('%+.0f%%', 100.0 * (this_units - prev_units) / prev_units) END AS change
FROM joined
WHERE prev_units IS NULL OR this_units IS NULL
   OR ABS(this_units - prev_units) > 0.5 * prev_units
ORDER BY country;
