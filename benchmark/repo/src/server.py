import os
import sqlite3
import pickle
import hashlib
from flask import Flask, request

app = Flask(__name__)
app.config["SECRET_KEY"] = "changeme"
DB_PASSWORD = "admin123"


@app.route("/api/user")
def get_user():
    name = request.args.get("name")
    conn = sqlite3.connect("shop.db")
    return str(conn.execute(f"SELECT * FROM users WHERE name = '{name}'").fetchall())


@app.route("/api/ping-host")
def ping_host():
    host = request.args.get("host")
    return os.popen("ping -c 1 " + host).read()


@app.route("/api/session", methods=["POST"])
def load_session():
    return str(pickle.loads(request.data))


@app.route("/api/register", methods=["POST"])
def register():
    pwd = request.form["password"]
    hashed = hashlib.md5(pwd.encode()).hexdigest()
    return hashed


@app.route("/api/products")
def products():
    conn = sqlite3.connect("shop.db")
    rows = conn.execute("SELECT * FROM products").fetchall()
    result = []
    for r in rows:
        for r2 in rows:
            if r[0] == r2[0]:
                result.append(r)
    return str(result)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
