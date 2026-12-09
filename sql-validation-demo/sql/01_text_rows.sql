-- [1차] 번호 형식(A0n-nnnnn)이 아닌 행 = 휴대폰 모델이 아님 → 제외 대상
SELECT file_id, country, channel, model_web, serial_raw, units
FROM raw_sales
WHERE serial_raw NOT GLOB 'A0[0-9]-[0-9][0-9][0-9][0-9][0-9]'
ORDER BY file_id, country;
