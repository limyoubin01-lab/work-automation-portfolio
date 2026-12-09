"""가상 판매 데이터 생성기.

실제 업무 데이터는 쓰지 않습니다. 브랜드 · 모델 · 판매처 이름은 모두 가상입니다.
검수 SQL이 잡아내야 할 문제를 '정해진 개수만큼' 일부러 넣어 둡니다 (EXPECTED).
"""
import csv
import random
from pathlib import Path

HERE = Path(__file__).parent
random.seed(20261209)

COUNTRIES = ["Germany", "France", "UK", "USA", "China", "India", "Thailand", "Brazil"]
CHANNELS = {
    "Germany": ["Shop 1", "Carrier 1"], "France": ["Shop 2", "Carrier 2"], "UK": ["Shop 3", "Carrier 3"],
    "USA": ["Shop 4", "Carrier 4"], "China": ["Shop 5"], "India": ["Shop 6"], "Thailand": ["Shop 7"],
    "Brazil": ["Shop 8"],
}
REGIONS = [("China", "CN"), ("India", "IN")]  # 지역 전용 모델이 있는 나라

# 기준표: 일반 모델 12개 + 지역판 4개
spec = []
for i, brand in enumerate("ABCDEF"):
    for j in (1, 2):
        serial = f"A01-{10000 + i * 100 + j:05d}"
        net = "5G" if j == 2 else "4G"
        spec.append(dict(serial=serial, brand=f"Brand {brand}", model=f"Model {brand}{j}",
                         network=net, region="", generic_serial=""))
generic = {s["model"]: s for s in spec}
for model, region in (("Model A1", "CN"), ("Model B1", "CN"), ("Model C1", "IN"), ("Model D1", "IN")):
    g = generic[model]
    spec.append(dict(serial=g["serial"].replace("A01", "A02"), brand=g["brand"], model=f"{model} {region}",
                     network=g["network"], region=region, generic_serial=g["serial"]))

rows = []


def add(file_id, country, channel, model_web, serial_raw, units):
    rows.append(dict(file_id=file_id, country=country, channel=channel, model_web=model_web,
                     serial_raw=serial_raw, units=units, month="2026-10"))


# 정상 행
for c_idx, country in enumerate(COUNTRIES):
    file_id = f"F{c_idx // 2 + 1:02d}"
    for channel in CHANNELS[country]:
        for s in spec[:12]:
            if country in ("China", "India") and s["model"] in ("Model A1", "Model B1", "Model C1", "Model D1"):
                continue  # 지역 나라에서는 아래에서 지역판으로 따로 넣음
            add(file_id, country, channel, s["model"], s["serial"], random.randint(5, 400))
for country, region in REGIONS:
    file_id = "F03"
    for s in spec[12:]:
        if s["region"] == region:
            add(file_id, country, CHANNELS[country][0], s["model"], s["serial"], random.randint(50, 600))

# 1) 번호 형식이 아닌 텍스트 행 12개
for k in range(12):
    country = COUNTRIES[k % len(COUNTRIES)]
    add("F01" if k < 6 else "F02", country, CHANNELS[country][0],
        random.choice(["Refurbished phone (used)", "Bundle set", "Unknown device"]),
        random.choice(["not clear", "-", "N/A"]), random.randint(1, 30))

# 2) 웹 모델명은 5G인데 기준표는 4G인 행 6개
for k, b in enumerate("ABCDEF"):
    country = ["Germany", "France", "UK", "USA", "Brazil", "Thailand"][k]
    s = generic[f"Model {b}1"]
    add("F04", country, CHANNELS[country][-1], f"Model {b}1 5G", s["serial"], random.randint(5, 80))

# 3) 지역 판정: 일반 모델이 지역 나라에서 팔림 4행 / 지역판이 다른 나라에서 팔림 3행
for model, country in (("Model A1", "China"), ("Model B1", "China"), ("Model C1", "India"), ("Model D1", "India")):
    add("F03", country, CHANNELS[country][0], model + " (import)", generic[model]["serial"], random.randint(5, 60))
for model, country in (("Model A1 CN", "Germany"), ("Model C1 IN", "UK"), ("Model D1 IN", "USA")):
    s = next(x for x in spec if x["model"] == model)
    add("F02", country, CHANNELS[country][0], model, s["serial"], random.randint(5, 60))

# 지난달(9월) 판매처별 합계: 한 판매처는 급증, 한 판매처는 이번 달에 사라짐
this_month = {}
for r in rows:
    this_month[(r["country"], r["channel"])] = this_month.get((r["country"], r["channel"]), 0) + r["units"]
prev = []
for (country, channel), units in sorted(this_month.items()):
    if (country, channel) == ("Thailand", "Shop 7"):
        units = round(units / 3.5)  # 이번 달 +250%
    else:
        units = round(units * random.uniform(0.85, 1.15))
    prev.append(dict(month="2026-09", country=country, channel=channel, units=units))
prev.append(dict(month="2026-09", country="Brazil", channel="Shop 9", units=812))  # 이번 달에 없음

# 4) (지난달 합계를 만든 뒤에 넣음) 같은 데이터가 두 파일에 들어간 경우: F04의 앞 20행을 F05로 다시 넣음
f05 = [r for r in rows if r["file_id"] == "F04"][:20]
for r in f05:
    rows.append({**r, "file_id": "F05"})

regions = [dict(country=c, region=r) for c, r in REGIONS]


def write(name, data):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
        w.writeheader(); w.writerows(data)


write("spec_master.csv", spec)
write("raw_sales.csv", rows)
write("prev_month.csv", prev)
write("region_map.csv", regions)

EXPECTED = dict(text_rows=12, network_mismatch=6, region_fix=7, duplicate_rows=20,
                channel_alerts=2, raw_rows=len(rows))
if __name__ == "__main__":
    print(f"raw_sales {len(rows)}행 · spec_master {len(spec)}행 · prev_month {len(prev)}행")
    print("EXPECTED", EXPECTED)
