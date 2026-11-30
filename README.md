API для каталога материалов с сохранением в SQLite.

## Запуск
```bash
python3 app.py --host 127.0.0.1 --port 8001
```
При старте автоматически создается папка `data` и база `catalogue.db`.

## Создание исходных записей
```bash
curl -i -X POST -H "Content-Type: application/json" -d '{"title": "Основы синтаксиса Python", "topic": "python"}' http://localhost:8001/api/items
curl -i -X POST -H "Content-Type: application/json" -d '{"title": "Работа с SQLite в Python", "topic": "python"}' http://localhost:8001/api/items
curl -i -X POST -H "Content-Type: application/json" -d '{"title": "Сборка образов Podman", "topic": "podman"}' http://localhost:8001/api/items
curl -i -X POST -H "Content-Type: application/json" -d '{"title": "Проброс портов в контейнерах", "topic": "podman"}' http://localhost:8001/api/items
```

## Проверка запросов

Корректный PUT (меняем первую запись через `update_item.json`):
```bash
curl -i -X PUT -H "Content-Type: application/json" --data-binary @update_item.json http://localhost:8001/api/items/1
```
Ответ: `200 OK`
```json
{"id": 1, "title": "Обновлённый материал", "topic": "linux"}
```

Ошибочный PUT (пробелы в названии):
```bash
curl -i -X PUT -H "Content-Type: application/json" -d '{"title": "   ", "topic": "linux"}' http://localhost:8001/api/items/1
```
Ответ: `400 Bad Request`
```json
{"error": "Fields 'title' and 'topic' must not be empty"}
```

Фильтр по новой теме после обновления:
```bash
curl -i "http://localhost:8001/api/items?topic=linux"
```
Ответ: `200 OK`
```json
{"items": [{"id": 1, "title": "Обновлённый материал", "topic": "linux"}]}
```

## Проверка после перезапуска
Остановить сервер через Ctrl+C и запустил заново (`python3 app.py --host 127.0.0.1 --port 8001`). Потом отправить `GET /api/items` - обновленная первая запись на месте, остальные три тоже сохранились.
