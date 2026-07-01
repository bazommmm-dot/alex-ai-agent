import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse

from core.database import (
    init_db, get_accounts, get_account, save_account,
    create_rule, get_rules, set_rule_enabled, delete_rule, get_logs
)
from core.wb_api import (
    check_wb_token, status_text, get_campaigns, get_campaign_budget,
    flatten_campaigns, change_bid
)

app = FastAPI()
init_db()


def connected_count():
    return sum(1 for a in get_accounts() if a["status"] == "ok")


def rub_from_kopecks(value):
    try:
        return f"{int(value) / 100:.2f} ₽"
    except Exception:
        return "—"


def layout(content: str):
    return f"""
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WB Bidder</title>
<style>
* {{ box-sizing: border-box; }}
body {{
    margin: 0; min-height: 100vh; font-family: Arial, sans-serif; color: white;
    background: radial-gradient(circle at top left, rgba(255,122,0,0.25), transparent 35%),
                radial-gradient(circle at bottom right, rgba(120,60,255,0.30), transparent 35%),
                #0f0f12;
}}
.app {{ max-width: 480px; margin: 0 auto; padding: 18px 16px 100px; }}
.top, .card, .item, .account {{
    background: rgba(255,255,255,0.075); border: 1px solid rgba(255,255,255,0.11);
    border-radius: 22px;
}}
.top {{ padding: 22px; background: linear-gradient(135deg, rgba(255,122,0,0.25), rgba(120,60,255,0.23)); }}
.logo {{ font-size: 28px; font-weight: 900; }}
.hello {{ margin-top: 8px; color: #cfcfcf; font-size: 14px; }}
.grid {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-top:16px; }}
.stat {{ padding:15px; border-radius:18px; background:rgba(255,255,255,0.08); }}
.stat small {{ color:#aaa; }} .stat strong {{ display:block; margin-top:8px; font-size:22px; }}
.section {{ margin:22px 0 12px; font-size:18px; font-weight:900; }}
.item, .account {{ display:flex; align-items:center; justify-content:space-between; padding:17px; color:white; text-decoration:none; margin-bottom:12px; }}
.item-left {{ display:flex; align-items:center; gap:14px; }}
.icon {{ width:44px; height:44px; border-radius:15px; background:linear-gradient(135deg,#ff7a00,#7b3cff); display:flex; align-items:center; justify-content:center; font-size:22px; }}
.title {{ font-weight:800; }} .desc, .account p {{ margin-top:4px; color:#aaa; font-size:12px; }}
.arrow {{ color:#ff9a3d; font-size:24px; }}
.account h3 {{ margin:0; font-size:15px; }}
.btn {{ display:inline-block; padding:11px 13px; border-radius:13px; color:white; text-decoration:none; font-size:13px; font-weight:800; background:linear-gradient(135deg,#ff7a00,#7b3cff); border:none; cursor:pointer; }}
.btn2 {{ display:inline-block; padding:10px 12px; border-radius:12px; color:#ff9a3d; border:1px solid rgba(255,154,61,.35); text-decoration:none; font-size:13px; font-weight:800; background:rgba(0,0,0,.15); }}
.card {{ padding:18px; margin-bottom:14px; }}
label {{ display:block; color:#ccc; font-size:13px; margin-bottom:8px; }}
input, select {{ width:100%; margin-bottom:14px; padding:14px; border-radius:14px; border:1px solid rgba(255,255,255,0.15); background:rgba(0,0,0,0.35); color:white; font-size:15px; }}
button {{ width:100%; padding:16px; border:none; border-radius:16px; color:white; background:linear-gradient(135deg,#ff7a00,#7b3cff); font-size:16px; font-weight:900; cursor:pointer; }}
.back {{ display:block; margin-top:18px; text-align:center; color:#ff9a3d; text-decoration:none; }}
.nav {{ position:fixed; bottom:14px; left:50%; transform:translateX(-50%); width:calc(100% - 28px); max-width:480px; padding:10px; border-radius:24px; background:rgba(20,20,24,0.92); border:1px solid rgba(255,255,255,0.12); display:grid; grid-template-columns:repeat(4,1fr); gap:8px; }}
.nav a {{ text-align:center; color:#aaa; text-decoration:none; font-size:11px; padding:8px 2px; }}
.nav span {{ display:block; font-size:20px; margin-bottom:3px; }}
.error {{ color:#ff6b6b; white-space:pre-wrap; font-size:12px; }}
.ok {{ color:#7CFF9B; }}
.small {{ color:#aaa; font-size:12px; }}
.row {{ display:flex; gap:8px; flex-wrap:wrap; align-items:center; }}
pre {{ white-space:pre-wrap; color:#ccc; font-size:12px; }}
</style>
</head>
<body>
<div class="app">{content}</div>
<div class="nav">
    <a href="/"><span>🏠</span>Главная</a>
    <a href="/accounts"><span>🏪</span>Кабинеты</a>
    <a href="/ads"><span>📈</span>Реклама</a>
    <a href="/bidder"><span>🤖</span>Бидер</a>
</div>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def home():
    content = f"""
    <div class="top">
        <div class="logo">🚀 WB Bidder</div>
        <div class="hello">Добро пожаловать, Алекс 👋</div>
        <div class="grid">
            <div class="stat"><small>API кабинеты</small><strong>{connected_count()}/5</strong></div>
            <div class="stat"><small>Автобидер</small><strong>{sum(1 for r in get_rules() if r['enabled'])} ON</strong></div>
        </div>
    </div>

    <div class="section">Главное меню</div>
    <a class="item" href="/accounts"><div class="item-left"><div class="icon">🏪</div><div><div class="title">Кабинеты WB</div><div class="desc">API ключи</div></div></div><div class="arrow">›</div></a>
    <a class="item" href="/ads"><div class="item-left"><div class="icon">📈</div><div><div class="title">Реклама</div><div class="desc">Кампании, бюджеты, ставки</div></div></div><div class="arrow">›</div></a>
    <a class="item" href="/bidder"><div class="item-left"><div class="icon">🤖</div><div><div class="title">Автобидер</div><div class="desc">Правила управления ставками</div></div></div><div class="arrow">›</div></a>
    """
    return layout(content)


@app.get("/accounts", response_class=HTMLResponse)
async def accounts_page():
    cards = ""
    for acc in get_accounts():
        name = acc["name"] if acc["name"] else f"Кабинет №{acc['id']}"
        button_text = "Изменить" if acc["api_key"] else "Подключить"
        cards += f"""
        <div class="account">
            <div><h3>🏪 {name}</h3><p>{status_text(acc["status"])}</p></div>
            <a class="btn" href="/account/{acc['id']}">{button_text}</a>
        </div>
        """
    return layout(f"<div class='section'>🏪 Кабинеты WB</div>{cards}")


@app.get("/account/{account_id}", response_class=HTMLResponse)
async def account_form(account_id: int):
    acc = get_account(account_id)
    if not acc:
        return RedirectResponse("/accounts", status_code=303)

    content = f"""
    <div class="section">🏪 Кабинет №{account_id}</div>
    <div class="card">
        <p>{status_text(acc["status"])}</p>
        <form method="post" action="/account/{account_id}">
            <label>Название кабинета</label>
            <input name="name" placeholder="Например: Основной кабинет" value="{acc["name"]}">
            <label>WB API-ключ</label>
            <input name="api_key" placeholder="Вставь API-ключ WB" value="{acc["api_key"]}">
            <button type="submit">Сохранить и проверить API</button>
        </form>
        <a class="back" href="/accounts">← Назад</a>
    </div>
    """
    return layout(content)


@app.post("/account/{account_id}")
async def save_account_route(account_id: int, name: str = Form(...), api_key: str = Form(...)):
    status = check_wb_token(api_key)
    save_account(account_id, name, api_key, status)
    return RedirectResponse("/accounts", status_code=303)


@app.get("/ads", response_class=HTMLResponse)
async def ads_page():
    html = "<div class='section'>📈 Реклама WB</div>"
    active_accounts = [a for a in get_accounts() if a["status"] == "ok"]

    if not active_accounts:
        return layout("""
        <div class="section">📈 Реклама WB</div>
        <div class="card"><h3>Нет подключенных кабинетов</h3><p class="small">Сначала добавь WB API-ключ в разделе Кабинеты.</p></div>
        """)

    for acc in active_accounts:
        campaigns_result = get_campaigns(acc["api_key"])
        html += f"<div class='card'><h3>🏪 {acc['name'] or 'Кабинет ' + str(acc['id'])}</h3>"

        if not campaigns_result["ok"]:
            html += f"<p class='error'>{campaigns_result['status']}: {campaigns_result['error']}</p></div>"
            continue

        data = campaigns_result["data"]
        flat = flatten_campaigns(data)
        html += f"<p class='small'>Всего кампаний: <b>{data.get('all', len(flat))}</b></p>"

        if not flat:
            html += "<p class='small'>Кампаний не найдено.</p></div>"
            continue

        for camp in flat[:30]:
            advert_id = camp["advert_id"]
            budget = get_campaign_budget(acc["api_key"], advert_id) if advert_id else {"ok": False, "error": "Нет advert_id", "data": None}
            budget_text = "—"
            if budget["ok"] and isinstance(budget["data"], dict):
                # WB может возвращать разные поля; показываем JSON кратко
                budget_text = budget["data"].get("total", budget["data"].get("balance", "см. детали"))

            html += f"""
            <div class="account">
                <div>
                    <h3>📢 Кампания {advert_id}</h3>
                    <p>Тип: {camp['type']} · Статус: {camp['status']}</p>
                    <p>Бюджет: {budget_text}</p>
                </div>
                <a class="btn" href="/campaign/{acc['id']}/{advert_id}">Открыть</a>
            </div>
            """
        html += "</div>"

    return layout(html)


@app.get("/campaign/{account_id}/{advert_id}", response_class=HTMLResponse)
async def campaign_page(account_id: int, advert_id: int):
    acc = get_account(account_id)
    if not acc or acc["status"] != "ok":
        return RedirectResponse("/accounts", status_code=303)

    budget = get_campaign_budget(acc["api_key"], advert_id)

    budget_html = "<p class='small'>Бюджет не получен</p>"
    if budget["ok"]:
        budget_html = f"<pre>{budget['data']}</pre>"
    else:
        budget_html = f"<p class='error'>{budget['status']}: {budget['error']}</p>"

    content = f"""
    <div class="section">📢 Кампания {advert_id}</div>

    <div class="card">
        <h3>Бюджет</h3>
        {budget_html}
    </div>

    <div class="card">
        <h3>Изменить ставку</h3>
        <p class="small">Ставка указывается в копейках. 250 = 2.50 ₽.</p>
        <form method="post" action="/campaign/{account_id}/{advert_id}/change-bid">
            <label>Артикул WB / nm_id</label>
            <input name="nm_id" placeholder="Например: 160345597">

            <label>Ставка в копейках</label>
            <input name="bid_kopecks" placeholder="Например: 250">

            <label>Место размещения</label>
            <select name="placement">
                <option value="combined">combined — поиск и рекомендации</option>
                <option value="search">search — поиск</option>
                <option value="recommendations">recommendations — рекомендации</option>
            </select>

            <button type="submit">Изменить ставку в WB</button>
        </form>
    </div>

    <div class="card">
        <h3>Создать правило автобидера</h3>
        <form method="post" action="/bidder/rule/create">
            <input type="hidden" name="account_id" value="{account_id}">
            <input type="hidden" name="advert_id" value="{advert_id}">
            <label>Артикул WB / nm_id</label>
            <input name="nm_id" placeholder="Например: 160345597">
            <label>Placement</label>
            <select name="placement">
                <option value="combined">combined</option>
                <option value="search">search</option>
                <option value="recommendations">recommendations</option>
            </select>
            <label>Целевая позиция</label>
            <input name="target_position" value="5">
            <label>Минимальная ставка, коп.</label>
            <input name="min_bid_kopecks" value="100">
            <label>Максимальная ставка, коп.</label>
            <input name="max_bid_kopecks" value="1000">
            <label>Шаг, коп.</label>
            <input name="step_kopecks" value="50">
            <button type="submit">Создать правило</button>
        </form>
    </div>

    <a class="back" href="/ads">← Назад к рекламе</a>
    """
    return layout(content)


@app.post("/campaign/{account_id}/{advert_id}/change-bid")
async def change_bid_route(account_id: int, advert_id: int, nm_id: int = Form(...), bid_kopecks: int = Form(...), placement: str = Form(...)):
    acc = get_account(account_id)
    if not acc:
        return RedirectResponse("/ads", status_code=303)

    result = change_bid(acc["api_key"], advert_id, nm_id, bid_kopecks, placement)
    status = "Успешно" if result["ok"] else f"Ошибка {result['status']}: {result['error']}"

    return layout(f"""
    <div class="section">Изменение ставки</div>
    <div class="card">
        <h3>{status}</h3>
        <p>Кампания: {advert_id}</p>
        <p>nm_id: {nm_id}</p>
        <p>Новая ставка: {bid_kopecks} коп.</p>
        <p>Placement: {placement}</p>
        <pre>{result.get('data')}</pre>
        <a class="back" href="/campaign/{account_id}/{advert_id}">← Назад</a>
    </div>
    """)


@app.post("/bidder/rule/create")
async def create_bidder_rule_route(
    account_id: int = Form(...),
    advert_id: int = Form(...),
    nm_id: int = Form(...),
    placement: str = Form(...),
    target_position: int = Form(...),
    min_bid_kopecks: int = Form(...),
    max_bid_kopecks: int = Form(...),
    step_kopecks: int = Form(...),
):
    create_rule(account_id, advert_id, nm_id, placement, target_position, min_bid_kopecks, max_bid_kopecks, step_kopecks)
    return RedirectResponse("/bidder", status_code=303)


@app.get("/bidder", response_class=HTMLResponse)
async def bidder_page():
    rules = get_rules()
    html = "<div class='section'>🤖 Автобидер</div>"

    if not rules:
        html += "<div class='card'><h3>Правил нет</h3><p class='small'>Открой рекламную кампанию и создай правило.</p></div>"
    for r in rules:
        enabled = "🟢 ON" if r["enabled"] else "⚪ OFF"
        html += f"""
        <div class="card">
            <h3>{enabled} · Кампания {r['advert_id']}</h3>
            <p class="small">Кабинет: {r['account_name'] or r['account_id']}</p>
            <p class="small">nm_id: {r['nm_id']} · placement: {r['placement']}</p>
            <p class="small">Цель: топ {r['target_position']} · лимит: {r['min_bid_kopecks']}–{r['max_bid_kopecks']} коп. · шаг {r['step_kopecks']} коп.</p>
            <p class="small">Статус: {r['last_status'] or 'ещё не запускался'}</p>
            <div class="row">
                <a class="btn2" href="/bidder/rule/{r['id']}/on">Включить</a>
                <a class="btn2" href="/bidder/rule/{r['id']}/off">Выключить</a>
                <a class="btn2" href="/bidder/rule/{r['id']}/delete">Удалить</a>
            </div>
        </div>
        """

    html += "<div class='section'>Логи</div>"
    for log in get_logs(20):
        html += f"<div class='card small'>{log['created_at']} · Кампания {log['advert_id']} · {log['result']}</div>"

    return layout(html)


@app.get("/bidder/rule/{rule_id}/on")
async def rule_on(rule_id: int):
    set_rule_enabled(rule_id, True)
    return RedirectResponse("/bidder", status_code=303)


@app.get("/bidder/rule/{rule_id}/off")
async def rule_off(rule_id: int):
    set_rule_enabled(rule_id, False)
    return RedirectResponse("/bidder", status_code=303)


@app.get("/bidder/rule/{rule_id}/delete")
async def rule_delete(rule_id: int):
    delete_rule(rule_id)
    return RedirectResponse("/bidder", status_code=303)
