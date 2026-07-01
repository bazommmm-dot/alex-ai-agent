import requests


def check_wb_token(api_key: str) -> str:
    if not api_key:
        return "empty"

    try:
        response = requests.get(
            "https://common-api.wildberries.ru/ping",
            headers={"Authorization": api_key},
            timeout=10,
        )

        if response.status_code == 200:
            return "ok"

        return "bad"

    except Exception:
        return "error"


def status_text(status: str) -> str:
    if status == "ok":
        return "🟢 API работает"
    if status == "bad":
        return "🔴 API-ключ не прошёл проверку"
    if status == "error":
        return "🟠 Ошибка соединения"
    return "⚪ Ключ не добавлен"


def get_campaigns(api_key: str):
    try:
        response = requests.get(
            "https://advert-api.wildberries.ru/adv/v1/promotion/count",
            headers={"Authorization": api_key},
            timeout=15,
        )

        if response.status_code != 200:
            return {
                "ok": False,
                "error": f"Ошибка WB API: {response.status_code} — {response.text}",
                "data": None,
            }

        return {
            "ok": True,
            "error": "",
            "data": response.json(),
        }

    except Exception as e:
        return {
            "ok": False,
            "error": str(e),
            "data": None,
        }