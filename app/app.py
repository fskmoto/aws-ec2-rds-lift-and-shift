from flask import Flask, request, jsonify
from sqlalchemy import create_engine, text
import os

app = Flask(__name__)
engine = create_engine(os.environ.get("DATABASE_URL"))

@app.get("/")
def health():
    return {"status": "ok"}

@app.get("/items")
def list_items():
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT id, name, price FROM items ORDER BY id"))
        return jsonify([{"id": r.id, "name": r.name, "price": float(r.price)} for r in rows])

@app.post("/items")
def add_item():
    data = request.get_json()
    with engine.begin() as conn:
        conn.execute(text("INSERT INTO items(name, price) VALUES (:n, :p)"), {"n": data["name"], "p": data["price"]})
    return {"ok": True}, 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
