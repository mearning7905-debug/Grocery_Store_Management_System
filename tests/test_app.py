import json
import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from server import create_app


@pytest.fixture
def client(tmp_path):
    db_file = tmp_path / "test_grocery.db"
    app = create_app(db_path=str(db_file))
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_ui_pages_served(client):
    health = client.get("/health")
    assert health.status_code == 200
    assert health.get_json() == {"status": "ok"}

    for route in ["/", "/index.html", "/manage-product.html", "/order.html", "/js/custom/common.js"]:
        resp = client.get(route)
        assert resp.status_code == 200


def test_seeded_uom_and_products(client):
    uom_resp = client.get("/getUOM")
    assert uom_resp.status_code == 200
    uoms = uom_resp.get_json()
    uom_names = {u["uom_name"] for u in uoms}
    assert {"each", "kg", "litre", "dozen", "pack"}.issubset(uom_names)

    prod_resp = client.get("/getProducts")
    assert prod_resp.status_code == 200
    products = prod_resp.get_json()
    assert len(products) >= 6


def test_insert_uom_and_duplicate_validation(client):
    resp = client.post("/insertUOM", data={"data": json.dumps({"uom_name": "Cubic Meter"})})
    assert resp.status_code == 200
    assert resp.get_json()["uom_id"] > 0

    dup_resp = client.post("/insertUOM", data={"data": json.dumps({"uom_name": "cubic meter"})})
    assert dup_resp.status_code == 400

    empty_resp = client.post("/insertUOM", data={"data": json.dumps({"uom_name": "   "})})
    assert empty_resp.status_code == 400


def test_product_crud_and_delete_protection(client):
    # Insert
    insert_resp = client.post(
        "/insertProduct",
        data={
            "data": json.dumps({
                "product_name": "Oak Wood",
                "uom_id": 1,
                "price_per_unit": 250.0,
            })
        },
    )
    assert insert_resp.status_code == 200
    pid = insert_resp.get_json()["product_id"]

    # Update
    update_resp = client.post(
        "/updateProduct",
        data={
            "data": json.dumps({
                "product_id": pid,
                "product_name": "Teak Wood",
                "uom_id": 2,
                "price_per_unit": 320.5,
            })
        },
    )
    assert update_resp.status_code == 200

    products = client.get("/getProducts").get_json()
    updated = next(p for p in products if p["product_id"] == pid)
    assert updated["name"] == "Teak Wood"
    assert updated["uom_id"] == 2
    assert updated["price_per_unit"] == 320.5

    # Delete unused product
    del_resp = client.post("/deleteProduct", data={"product_id": pid})
    assert del_resp.status_code == 200


def test_order_creation_validation_and_details(client):
    # Missing customer name fails
    bad_resp = client.post(
        "/insertOrder",
        data={
            "data": json.dumps({
                "customer_name": "  ",
                "grand_total": 100,
                "order_details": [{"product_id": 1, "quantity": 1, "total_price": 65}],
            })
        },
    )
    assert bad_resp.status_code == 400

    # Valid order (including duplicate product_id rows that get aggregated)
    ok_resp = client.post(
        "/insertOrder",
        data={
            "data": json.dumps({
                "customer_name": "Alice",
                "grand_total": 195.0,
                "order_details": [
                    {"product_id": 1, "quantity": 2, "total_price": 130.0},
                    {"product_id": 1, "quantity": 1, "total_price": 65.0},
                ],
            })
        },
    )
    assert ok_resp.status_code == 200
    order_id = ok_resp.get_json()["order_id"]

    orders = client.get("/getAllOrders").get_json()
    assert len(orders) == 1
    assert orders[0]["customer_name"] == "Alice"
    assert orders[0]["total"] == 195.0
    assert len(orders[0]["order_details"]) == 1
    assert orders[0]["order_details"][0]["quantity"] == 3.0

    detail_resp = client.get(f"/getOrder/{order_id}")
    assert detail_resp.status_code == 200
    assert detail_resp.get_json()["order_id"] == order_id

    # Product used in order cannot be deleted
    del_used = client.post("/deleteProduct", data={"product_id": 1})
    assert del_used.status_code == 400

