import json
from pathlib import Path
from wsgiref.simple_server import make_server

DATA = Path(__file__).parent / "data" / "items.json"


def application(environ, start_response):
    path = environ.get("PATH_INFO", "/")
    method = environ.get("REQUEST_METHOD", "GET")
    status = "200 OK"

    if method != "GET":
        status = "405 Method Not Allowed"
        body = {"error": "Method not allowed"}

    elif path == "/health":
        body = {"status": "ok"}

    elif path == "/":
        body = {"service": "inventory", "items": "/items"}

    elif path == "/items":
        body = json.loads(DATA.read_text(encoding="utf-8"))

    elif path.startswith("/items/"):
        item_id = path.removeprefix("/items/")
        items = json.loads(DATA.read_text(encoding="utf-8"))
        body = next(
            (item for item in items if str(item["id"]) == item_id),
            None
        )

        if body is None:
            status = "404 Not Found"
            body = {"error": "Item not found"}

    else:
        status = "404 Not Found"
        body = {"error": "Not found"}

    payload = json.dumps(body).encode("utf-8")

    headers = [
        ("Content-Type", "application/json"),
        ("Content-Length", str(len(payload)))
    ]

    if status.startswith("405"):
        headers.append(("Allow", "GET"))

    start_response(status, headers)
    return [payload]


if __name__ == "__main__":
    with make_server("127.0.0.1", 8000, application) as server:
        print("Serving on http://127.0.0.1:8000")
        server.serve_forever()