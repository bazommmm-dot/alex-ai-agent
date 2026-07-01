import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.database import init_db, get_rules, update_rule_status, add_bid_log
from core.wb_api import change_bid


def run_once():
    rules = [r for r in get_rules() if r["enabled"] and r["account_status"] == "ok"]

    if not rules:
        print("Нет активных правил автобидера.")
        return

    for r in rules:
        # Безопасная первая версия:
        # пока нет метода определения реальной позиции, просто проверяем, что правило живое.
        # Автоматическое изменение ставки подключим после проверки выдачи/позиции.
        status = (
            f"Правило активно. Кампания {r['advert_id']}, nm_id {r['nm_id']}. "
            f"Автосмена ставки пока в безопасном режиме."
        )
        update_rule_status(r["id"], status)
        print(status)


def main():
    init_db()
    print("WB Bidder worker запущен. Ctrl+C для остановки.")
    while True:
        run_once()
        time.sleep(60)


if __name__ == "__main__":
    main()
