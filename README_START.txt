WB Bidder - запуск

1) Скопируй ВСЕ файлы и папки из этого архива в:
   Рабочий стол\wb_bidder_bot

2) В VS Code открой терминал в папке wb_bidder_bot

3) Установи библиотеки:
   pip install -r requirements.txt --trusted-host pypi.org --trusted-host files.pythonhosted.org

4) Запуск Mini App:
   cd mini_app
   uvicorn app:app --reload

5) Открой:
   http://127.0.0.1:8000

6) Запуск worker автобидера пока в безопасном режиме:
   cd ..
   python worker/scheduler.py

Важно:
- Для изменения ставок нужен WB API токен с доступом к продвижению/рекламе.
- Ставка меняется через официальный метод WB: PATCH /api/advert/v1/bids.
- Автобидер пока НЕ меняет ставки автоматически, пока ты не включишь rule в базе. Это защита.
