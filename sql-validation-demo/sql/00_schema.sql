-- 가상 데이터용 테이블. CSV를 그대로 읽어 넣는다.
CREATE TABLE spec_master (
    serial          TEXT PRIMARY KEY,   -- 모델 번호 (A01-xxxxx 일반 / A02-xxxxx 지역판)
    brand           TEXT NOT NULL,
    model           TEXT NOT NULL,
    network         TEXT NOT NULL,      -- 4G / 5G
    region          TEXT,               -- 지역판이면 CN / IN, 일반 모델이면 빈 값
    generic_serial  TEXT                -- 지역판이 가리키는 일반 모델 번호
);
CREATE TABLE raw_sales (
    file_id     TEXT NOT NULL,          -- 수집 파일
    country     TEXT NOT NULL,
    channel     TEXT NOT NULL,
    model_web   TEXT NOT NULL,          -- 판매처 웹사이트에 적힌 모델명
    serial_raw  TEXT NOT NULL,          -- 수집 담당자가 붙인 번호 (틀릴 수 있음)
    units       INTEGER NOT NULL,
    month       TEXT NOT NULL
);
CREATE TABLE prev_month (month TEXT, country TEXT, channel TEXT, units INTEGER);
CREATE TABLE region_map (country TEXT PRIMARY KEY, region TEXT NOT NULL);
