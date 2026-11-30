API каталога материалов с хранением данных в SQLite 

Запуск сервера
--------------
python3 app.py --host 127.0.0.1 --port 8001

При запуске приложение само создаёт каталог data и файл базы catalogue.db.

Добавление стартовых записей
----------------------------
curl -i -X POST -H "Content-Type: application/json" -d '{"title": "Основы синтаксиса Python", "topic": "python"}' http://localhost:8001/api/items
curl -i -X POST -H "Content-Type: application/json" -d '{"title": "Работа с SQLite в Python", "topic": "python"}' http://localhost:8001/api/items
curl -i -X POST -H "Content-Type: application/json" -d '{"title": "Сборка образов Podman", "topic": "podman"}' http://localhost:8001/api/items
curl -i -X POST -H "Content-Type: application/json" -d '{"title": "Проброс портов в контейнерах", "topic": "podman"}' http://localhost:8001/api/items

Тестирование запросов
---------------------
1) Корректный PUT — обновляем первую запись данными из файла update_item.json:

curl -i -X PUT -H "Content-Type: application/json" --data-binary @update_item.json http://localhost:8001/api/items/1

Ожидаемый ответ: 200 OK
{"id": 1, "title": "Обновлённый материал", "topic": "linux"}

2) Некорректный PUT — название состоит только из пробелов:

curl -i -X PUT -H "Content-Type: application/json" -d '{"title": "   ", "topic": "linux"}' http://localhost:8001/api/items/1

Ожидаемый ответ: 400 Bad Request
{"error": "Fields 'title' and 'topic' must not be empty"}

3) Выборка по обновлённой теме:

curl -i "http://localhost:8001/api/items?topic=linux"

Ожидаемый ответ: 200 OK
{"items": [{"id": 1, "title": "Обновлённый материал", "topic": "linux"}]}

Проверка сохранности данных после перезапуска
---------------------------------------------
Останавливаем сервер по Ctrl+C и снова запускаем его командой
python3 app.py --host 127.0.0.1 --port 8001.
Затем выполняем GET /api/items: изменённая первая запись остаётся на месте,
а три остальные записи также присутствуют в базе.