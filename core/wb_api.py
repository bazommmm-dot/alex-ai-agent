import requests
from typing import Optional, Dict, Any


COMMON_PING_URL = "https://common-api.wildberries.ru/ping"
PROMOTION_COUNT_URL = "https://advert-api.wildberries.ru/adv/v1/promotion/count"
BUDGET_URL = "https://advert-api.wildberries.ru/adv/v1/budget"
CHANGE_BIDS_URL = "https://advert-api.wildberries.ru/api/advert/v1/bids"


def _headers(api_key: str) -> Dict[str, str]:
    return {
        "Authorization": api_key.strip(),
        "Content-Type": "application/json",
    }


def status_text(status: str) -> str:
    if status == "ok":
        return "🟢 API работает"
    if status == "bad":
        return "🔴 API-ключ не прошёл проверку"
    if status == "error":
        return "🟠 Ошибка соединения"
    return "⚪ Ключ не добавлен"


def check_wb_token(api_key: str) -> str:
    if not api_key or not api_key.strip():
        return "empty"
    try:
        r = requests.get(COMMON_PING_URL, headers=_headers(api_key), timeout=10)
        return "ok" if r.status_code == 200 else "bad"
    except Exception:
        return "error"


def wb_get(api_key: str, url: str, params: Optional[dict] = None) -> Dict[str, Any]:
    try:
        r = requests.get(url, headers=_headers(api_key), params=params, timeout=20)
        if r.status_code not in (200, 204):
            return {"ok": False, "status": r.status_code, "error": r.text, "data": None}
        if not r.text:
            return {"ok": True, "status": r.status_code, "error": "", "data": {}}
        return {"ok": True, "status": r.status_code, "error": "", "data": r.json()}
    except Exception as e:
        return {"ok": False, "status": 0, "error": str(e), "data": None}


def wb_patch(api_key: str, url: str, payload: dict) -> Dict[str, Any]:
    try:
        r = requests.patch(url, headers=_headers(api_key), json=payload, timeout=20)
        if r.status_code not in (200, 204):
            return {"ok": False, "status": r.status_code, "error": r.text, "data": None}
        if not r.text:
            return {"ok": True, "status": r.status_code, "error": "", "data": {}}
        return {"ok": True, "status": r.status_code, "error": "", "data": r.json()}
    except Exception as e:
        return {"ok": False, "status": 0, "error": str(e), "data": None}


def get_campaigns(api_key: str) -> Dict[str, Any]:
    return wb_get(api_key, PROMOTION_COUNT_URL)


def get_campaign_budget(api_key: str, advert_id: int) -> Dict[str, Any]:
    return wb_get(api_key, BUDGET_URL, {"id": advert_id})


def flatten_campaigns(data: dict) -> list[dict]:
    result = []
    adverts = data.get("adverts", []) if isinstance(data, dict) else []
    for group in adverts:
        for item in group.get("advert_list", []):
            result.append({
                "advert_id": item.get("advertId"),
                "change_time": item.get("changeTime"),
                "type": group.get("type"),
                "status": group.get("status"),
            })
    return result


def change_bid(api_key: str, advert_id: int, nm_id: int, bid_kopecks: int, placement: str = "combined") -> Dict[str, Any]:
    """
    Официальный формат WB:
    PATCH /api/advert/v1/bids
    bid_kopecks — ставка в копейках.
    placement: combined / search / recommendations.
    """
    payload = {
        "bids": [
            {
                "advert_id": int(advert_id),
                "nm_bids": [
                    {
                        "nm_id": int(nm_id),
                        "bid_kopecks": int(bid_kopecks),
                        "placement": placement,
                    }
                ],
            }
        ]
    }
    return wb_patch(api_key, CHANGE_BIDS_URL, payload)
