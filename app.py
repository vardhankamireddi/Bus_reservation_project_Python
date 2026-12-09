import json
import os
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from system import ReservationSystem

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
system = ReservationSystem()


class RequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[WEB] {self.address_string()} - {format % args}")

    def _send_json(self, status_code, payload):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        try:
            if path == "/" or path == "/index.html":
                html_path = os.path.join(BASE_DIR, "index.html")
                with open(html_path, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(content)

            elif path == "/api/data":
                system.reload()
                self._send_json(200, {
                    "buses": [b.to_dict() for b in system.buses.values()],
                    "routes": [r.to_dict() for r in system.routes.values()],
                    "passengers": [p.to_dict() for p in system.passengers.values()],
                    "tickets": [t.to_dict() for t in system.tickets.values()],
                    "report": system.get_occupancy_report()
                })

            elif path == "/api/search":
                src = params.get("source", [""])[0]
                dst = params.get("destination", [""])[0]
                t_date = params.get("date", [""])[0]
                trips = system.search_trips(src, dst, t_date)
                self._send_json(200, {"trips": trips})

            elif path == "/api/seats":
                bus_id = params.get("bus_id", [""])[0]
                route_id = params.get("route_id", [""])[0]
                t_date = params.get("date", [""])[0]
                avail = system.get_available_seats(bus_id, route_id, t_date)
                bus = system.buses[bus_id]
                self._send_json(200, {
                    "available_seats": avail,
                    "capacity": bus.seat_capacity,
                    "bus_type": bus.bus_type,
                    "registration_number": bus.registration_number
                })

            else:
                self._send_json(404, {"error": "Endpoint not found"})

        except ValueError as e:
            self._send_json(400, {"error": str(e)})
        except Exception as e:
            self._send_json(500, {"error": str(e)})

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8")
        try:
            data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Invalid JSON request body"})
            return

        try:
            if self.path == "/api/buses":
                bus = system.add_bus(
                    data.get("bus_id", ""),
                    data.get("registration_number", ""),
                    data.get("seat_capacity", 0),
                    data.get("bus_type", "")
                )
                self._send_json(200, {"message": f"Bus {bus.bus_id} added & synced!", "bus": bus.to_dict()})

            elif self.path == "/api/routes":
                route = system.add_route(
                    data.get("route_id", ""),
                    data.get("source", ""),
                    data.get("destination", ""),
                    data.get("departure_time", ""),
                    data.get("fare", 0)
                )
                self._send_json(200, {"message": f"Route {route.route_id} added & synced!", "route": route.to_dict()})

            elif self.path == "/api/passengers":
                p = system.register_passenger(
                    data.get("passenger_id", ""),
                    data.get("name", ""),
                    data.get("phone", "")
                )
                self._send_json(200, {"message": f"Passenger {p.name} registered & synced!", "passenger": p.to_dict()})

            elif self.path == "/api/book":
                t = system.book_ticket(
                    data.get("passenger_id", ""),
                    data.get("bus_id", ""),
                    data.get("route_id", ""),
                    data.get("travel_date", ""),
                    data.get("seat_number", 0)
                )
                self._send_json(200, {"message": f"Ticket {t.ticket_id} booked (Seat {t.seat_number})!", "ticket": t.to_dict()})

            elif self.path == "/api/cancel":
                t = system.cancel_ticket(data.get("ticket_id", ""))
                self._send_json(200, {"message": f"Ticket {t.ticket_id} cancelled! Seat {t.seat_number} released.", "ticket": t.to_dict()})

            else:
                self._send_json(404, {"error": "Endpoint not found"})

        except ValueError as e:
            self._send_json(400, {"error": str(e)})
        except Exception as e:
            self._send_json(500, {"error": str(e)})


def open_browser():
    time.sleep(0.8)
    webbrowser.open("http://127.0.0.1:8000")


if __name__ == "__main__":
    server_address = ("127.0.0.1", 8000)
    httpd = HTTPServer(server_address, RequestHandler)
    print("=" * 56)
    print("  Bus Reservation System Started!")
    print("  Opening browser at: http://127.0.0.1:8000")
    print("  Press Ctrl + C to stop the server.")
    print("=" * 56)
    threading.Thread(target=open_browser, daemon=True).start()
    httpd.serve_forever()
