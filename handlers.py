import json
import math

from urllib.parse import urlsplit
from http.server import BaseHTTPRequestHandler


class OrderRequestHandler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):

        body = json.dumps(
            payload,
            ensure_ascii=False,
            allow_nan=False
        ).encode("utf-8")

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )

        self.send_header(
            "Content-Length",
            str(len(body))
        )

        self.end_headers()
        self.wfile.write(body)

    def read_json(self):

        try:
            length = int(
                self.headers.get("Content-Length", "0")
            )
        except ValueError:
            raise ValueError("Invalid Content-Length")

        if length <= 0:
            raise ValueError("JSON body is required")

        if length > 1024 * 1024:
            raise ValueError("Request body is too large")

        try:
            data = json.loads(
                self.rfile.read(length).decode("utf-8")
            )
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("Invalid JSON")

        if not isinstance(data, dict):
            raise ValueError("JSON body must be an object")

        return data

    # GET /orders/active
    def do_GET(self):

        path = urlsplit(self.path).path

        if path != "/orders/active":
            return self.send_json(
                404,
                {"error": "Endpoint not found"}
            )

        try:
            orders = self.server.database.get_active_orders()

            self.send_json(200, orders)

        except Exception:
            self.log_error("Failed to get active orders")

            self.send_json(
                500,
                {"error": "Internal server error"}
            )

    def do_POST(self):
        path = urlsplit(self.path).path
        routes = {
            "/orders": self.add_order,
            "/orders/apply": lambda data: self.change_status(
                data, "applied"
            ),
            "/orders/discard": lambda data: self.change_status(
                data, "discarded"
            ),
            "/orders/delete": self.delete_order
        }

        handler = routes.get(path)

        if handler is None:
            return self.send_json(
                404,
                {"error": "Endpoint not found"}
            )

        try:
            data = self.read_json()
            handler(data)

        except ValueError as error:
            self.send_json(
                400,
                {"error": str(error)}
            )

        except Exception:
            self.log_error("Request processing failed")

            self.send_json(
                500,
                {"error": "Internal server error"}
            )

    # POST /orders
    def add_order(self, data):
        order_sum = data.get("sum")
        user_number = data.get("user_number")

        if (
            isinstance(order_sum, bool)
            or not isinstance(order_sum, (int, float))
            or not math.isfinite(order_sum)
            or order_sum < 0
        ):
            raise ValueError("Invalid sum")

        if (
            isinstance(user_number, bool)
            or not isinstance(user_number, int)
            or user_number <= 0
        ):
            raise ValueError("Invalid user_number")

        order = self.server.database.add_order(
            order_sum,
            user_number
        )

        self.send_json(201, order)

    @staticmethod
    def validate_id(data):

        order_id = data.get("id")

        if (
            isinstance(order_id, bool)
            or not isinstance(order_id, int)
            or order_id <= 0
        ):
            raise ValueError("Invalid order ID")

        return order_id

    # POST /orders/apply
    # POST /orders/discard
    def change_status(self, data, status):
        order_id = self.validate_id(data)
        updated = self.server.database.set_status(
            order_id,
            status
        )

        if not updated:
            return self.send_json(
                404,
                {"error": "Active order not found"}
            )

        self.send_json(
            200,
            {
                "success": True,
                "id": order_id,
                "status": status
            }
        )

    # POST /orders/delete
    def delete_order(self, data):
        order_id = self.validate_id(data)
        deleted = self.server.database.delete_order(
            order_id
        )

        if not deleted:
            return self.send_json(
                404,
                {"error": "Order not found"}
            )

        self.send_json(
            200,
            {
                "success": True,
                "id": order_id
            }
        )