import json
import os
from datetime import datetime, timezone, timedelta
import requests
from google import genai

EIA_KEY = os.environ["EIA_API_KEY"]
GEMINI_KEY = os.environ["GEMINI_API_KEY"]
DATA_PATH = "data/energy_report.json"
KST = timezone(timedelta(hours=9))


def fetch_eia_series(route, series_id, frequency, length=60):
    url = f"https://api.eia.gov/v2/{route}/data/"
    params = {
        "api_key": EIA_KEY,
        "frequency": frequency,
        "data[0]": "value",
        "facets[series][]": series_id,
        "sort[0][column]": "period",
        "sort[0][direction]": "desc",
        "length": length,
    }
    res = requests.get(url, params=params, timeout=30)
    res.raise_for_status()
    rows = res.json().get("response", {}).get("data", [])
    cleaned = [
        {"date": r["period"], "value": float(r["value"])}
        for r in rows
        if r.get("value") is not None
    ]
    if len(cleaned) < 2:
        raise ValueError(f"EIA 데이터가 충분하지 않습니다: {series_id}")
    return sorted(cleaned, key=lambda x: x["date"])


def analyze_with_ai(wti_data, stock_data):
    latest_wti, prev_wti = wti_data[-1], wti_data[-2]
    latest_stk, prev_stk = stock_data[-1], stock_data[-2]
    wti_diff = latest_wti["value"] - prev_wti["value"]
    stk_diff = latest_stk["value"] - prev_stk["value"]

    prompt = f"""
당신은 에너지 섹터 전문 애널리스트입니다. 아래 최신 EIA 데이터를 바탕으로 투자자용 데일리 브리핑을 한국어로 작성하세요.

[최신 데이터]
- WTI 현물 유가 ({latest_wti['date']}): ${latest_wti['value']:.2f}/배럴 (직전 대비 {wti_diff:+.2f}달러)
- 미국 주간 상업용 원유 재고 ({latest_stk['date']}): {latest_stk['value']:,.0f}천 배럴 (전주 대비 {stk_diff:+,.0f}천 배럴)

[작성 형식]
1. **한 줄 헤드라인**
2. **핵심 포인트 3가지**
   - 유가 흐름 해석
   - 원유 재고 증감의 수급 의미
   - 에너지 기업·정유주 관전 포인트
"""
    client = genai.Client(api_key=GEMINI_KEY)
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return response.text


def main():
    os.makedirs("data", exist_ok=True)
    wti = fetch_eia_series("petroleum/pri/spt", "RWTC", "daily", length=60)
    stocks = fetch_eia_series("petroleum/stoc/wstk", "WCESTUS1", "weekly", length=26)
    summary = analyze_with_ai(wti, stocks)

    today = datetime.now(KST).strftime("%Y-%m-%d")
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            db = json.load(f)
    else:
        db = {"posts": []}

    db["wti"] = wti
    db["stocks"] = stocks
    db["updated_at"] = datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")
    db["posts"] = [p for p in db.get("posts", []) if p.get("date") != today]
    db["posts"].insert(
        0,
        {
            "date": today,
            "wti_price": wti[-1]["value"],
            "stock_level": stocks[-1]["value"],
            "analysis": summary,
        },
    )
    db["posts"] = db["posts"][:60]

    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    print(f"Updated {DATA_PATH} successfully for {today}.")


if __name__ == "__main__":
    main()
