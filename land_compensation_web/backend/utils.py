# utils.py
import requests
from urllib.parse import urlencode
from decimal import Decimal
try:
    from config import API_ENDPOINT, API_KEY
except Exception:
    API_ENDPOINT = ""
    API_KEY = ""

def lookup_land_price_by_jibun(sido, sigungu, eupmyeon, jibun, year=None):
    if not API_ENDPOINT or "YOUR_PUBLIC_DATA_ENDPOINT_HERE" in API_ENDPOINT:
        return {
            "unit_price": 510000.0,
            "base_date": "2025-01-01",
            "pnu": None,
            "note": "API 미설정 - 데모값"
        }
    params = {"serviceKey": API_KEY,"sido": sido,"sigungu": sigungu,
              "eupmyeon": eupmyeon,"jibun": jibun}
    if year:
        params["year"] = year
    resp = requests.get(API_ENDPOINT, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    try:
        items = data.get('response', {}).get('body', {}).get('items', [])
        if not items:
            return None
        item = items[0]
        unit_price = float(item.get('unitPrice') or item.get('price_per_m2') or 0)
        base_date = item.get('baseDate') or item.get('date') or None
        pnu = item.get('pnu') or None
        return {"unit_price": unit_price, "base_date": base_date, "pnu": pnu}
    except:
        return None

def calc_compensation(unit_price, area_m2):
    return float(Decimal(unit_price) * Decimal(area_m2))
