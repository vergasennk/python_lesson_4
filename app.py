import argparse
import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from storage import DB_PATH, add_item, init_db, list_items, update_item


def validate_item_data(data):
    if not isinstance(data, dict):
        raise ValueError("JSON body must be an object")
    if "title" not in data or "topic" not in data:
        raise ValueError("Fields 'title' and 'topic' are required")
    title = data["title"]
    topic = data["topic"]
    if not isinstance(title, str) or not isinstance(topic, str):
        raise ValueError("Fields 'title' and 'topic' must be strings")
    title = title.strip()
    topic = topic.strip()
    if not title or not topic:
        raise ValueError("Fields 'title' and 'topic' must not be empty")
    return title, topic


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = (json.dumps(data, ensure_ascii=False) + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        if self.headers.get_content_type() != "application/json":
            raise ValueError("Content-Type must be application/json")
        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ValueError("Invalid Content-Length") from None
        if not 0 < size <= 8192:
            raise ValueError("Body must contain 1 to 8192 bytes")
        raw = self.rfile.read(size)
        if len(raw) != size:
            raise ValueError("Incomplete body")
        try:
            return json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("Invalid JSON") from None

    def database_error(self, error):
        self.log_error("Database error: %s", error)
        self.send_json(500, {"error": "database unavailable"})

    def do_GET(self):
        parsed = urlsplit(self.path)
        path = parsed.path
        if path == "/health":
            self.send_json(200, {"status": "ok"})
            return
        if path == "/api/items":
            params = parse_qs(parsed.query, keep_blank_values=True)
            topic = params["topic"][0] if "topic" in params else None
            try:
                self.send_json(200, {"items": list_items(topic)})
            except sqlite3.Error as error:
                self.database_error(error)
            return
        self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if urlsplit(self.path).path != "/api/items":
            self.send_json(404, {"error": "not found"})
            return
        try:
            data = self.read_json()
            title, topic = validate_item_data(data)
            item = add_item(title, topic)
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
            return
        except sqlite3.Error as error:
            self.database_error(error)
            return
        self.send_json(201, item)

    def do_PUT(self):
        path = urlsplit(self.path).path
        prefix = "/api/items/"
        if not path.startswith(prefix):
            self.send_json(404, {"error": "not found"})
            return
        raw_id = path[len(prefix):]
        if not raw_id or "/" in raw_id:
            self.send_json(404, {"error": "not found"})
            return
        try:
            item_id = int(raw_id)
            if item_id <= 0:
                raise ValueError
        except ValueError:
            self.send_json(400, {"error": "id must be a positive integer"})
            return

        try:
            data = self.read_json()
            title, topic = validate_item_data(data)
            updated_item = update_item(item_id, title, topic)
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
            return
        except sqlite3.Error as error:
            self.database_error(error)
            return

        if updated_item is None:
            self.send_json(404, {"error": "item not found"})
            return
        self.send_json(200, updated_item)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    init_db()
    print(f"Database: {DB_PATH}", flush=True)
    with ThreadingHTTPServer((args.host, args.port), Handler) as server:
        print(f"Listening on {args.host}:{args.port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
