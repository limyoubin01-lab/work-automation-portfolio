-- [2차] 웹 모델명의 4G/5G 표기와 기준표 네트워크가 다른 행 → 자동 수정하지 않고 '제안'만
SELECT r.country, r.channel, r.model_web, r.serial_raw,
       s.network AS spec_network,
       CASE WHEN r.model_web LIKE '%5G%' THEN '5G' ELSE '4G' END AS web_network,
       n.serial AS proposed_serial
FROM raw_sales r
JOIN spec_master s ON s.serial = r.serial_raw
LEFT JOIN spec_master n                       -- 같은 브랜드에서 네트워크가 맞는 모델을 후보로
       ON n.brand = s.brand AND n.network = '5G' AND n.region = ''
WHERE (r.model_web LIKE '%5G%' AND s.network = '4G')
   OR (r.model_web LIKE '%4G%' AND s.network = '5G')
ORDER BY r.country;
