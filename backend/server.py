import json
import os
import sys
from pathlib import Path
from flask import Flask, g, jsonify, request, send_from_directory
from flask_cors import CORS

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import orders_dao
import products_dao
import uom_dao
from sql_connection import get_sql_connection, init_db

UI_DIR = Path(__file__).resolve().parent.parent / "ui"


def _parse_payload():
    if "data" in request.form:
        return json.loads(request.form["data"])
    json_data = request.get_json(silent=True)
    if json_data is not None:
        return json_data
    raise ValueError("Missing request payload.")


def create_app(db_path=None):
    app = Flask(__name__, static_folder=str(UI_DIR), static_url_path="")
    CORS(app)
    app.config["DB_PATH"] = db_path

    # Ensure database schema and seed data exist at startup
    init_conn = get_sql_connection(db_path=db_path)
    try:
        init_db(init_conn)
    finally:
        init_conn.close()

    def get_db():
        if "db_conn" not in g:
            g.db_conn = get_sql_connection(db_path=app.config.get("DB_PATH"))
        return g.db_conn

    @app.teardown_appcontext
    def close_db(exception=None):
        conn = g.pop("db_conn", None)
        if conn is not None:
            conn.close()

    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"})

    @app.route("/", methods=["GET"])
    def serve_index():
        return send_from_directory(UI_DIR, "index.html")

    @app.route("/<path:filename>", methods=["GET"])
    def serve_static(filename):
        target = UI_DIR / filename
        if target.is_file():
            return send_from_directory(UI_DIR, filename)
        return jsonify({"error": "Not found"}), 404

    @app.route("/getUOM", methods=["GET"])
    def get_uom():
        return jsonify(uom_dao.get_uoms(get_db()))

    @app.route("/insertUOM", methods=["POST"])
    def insert_uom():
        try:
            payload = _parse_payload()
            uom_id = uom_dao.insert_uom(get_db(), payload.get("uom_name"))
            return jsonify({"uom_id": uom_id})
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/getProducts", methods=["GET"])
    def get_products():
        return jsonify(products_dao.get_all_products(get_db()))

    @app.route("/insertProduct", methods=["POST"])
    def insert_product():
        try:
            payload = _parse_payload()
            if payload.get("product_id") and str(payload.get("product_id")) != "0":
                product_id = products_dao.update_product(get_db(), payload)
            else:
                product_id = products_dao.insert_new_product(get_db(), payload)
            return jsonify({"product_id": product_id})
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/updateProduct", methods=["POST"])
    def update_product():
        try:
            payload = _parse_payload()
            product_id = products_dao.update_product(get_db(), payload)
            return jsonify({"product_id": product_id})
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/deleteProduct", methods=["POST"])
    def delete_product():
        try:
            product_id = request.form.get("product_id")
            if product_id is None:
                payload = request.get_json(silent=True) or {}
                product_id = payload.get("product_id")
            deleted_id = products_dao.delete_product(get_db(), product_id)
            return jsonify({"product_id": deleted_id})
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/getAllOrders", methods=["GET"])
    def get_all_orders():
        return jsonify(orders_dao.get_all_orders(get_db()))

    @app.route("/getOrder/<int:order_id>", methods=["GET"])
    def get_order(order_id):
        order = orders_dao.get_order_by_id(get_db(), order_id)
        if order is None:
            return jsonify({"error": "Order not found"}), 404
        return jsonify(order)

    @app.route("/insertOrder", methods=["POST"])
    def insert_order():
        try:
            payload = _parse_payload()
            order_id = orders_dao.insert_order(get_db(), payload)
            return jsonify({"order_id": order_id})
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT") or os.getenv("FLASK_PORT", "5000"))
    host = os.getenv("FLASK_HOST", "0.0.0.0" if os.getenv("PORT") else "127.0.0.1")
    debug = os.getenv("FLASK_DEBUG", "false").strip().lower() == "true"
    print(f"Starting Python Flask Server For Grocery Store Management System at http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)
