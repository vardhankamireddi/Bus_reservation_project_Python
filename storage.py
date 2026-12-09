import json
import os
from datetime import date, timedelta
from models import Bus, Route, Passenger, Ticket

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
FILES = {
    "buses": os.path.join(DATA_DIR, "buses.json"),
    "routes": os.path.join(DATA_DIR, "routes.json"),
    "passengers": os.path.join(DATA_DIR, "passengers.json"),
    "tickets": os.path.join(DATA_DIR, "tickets.json"),
}


class StorageManager:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self._initialize_sample_data()

    def _read_json(self, filepath):
        if not os.path.exists(filepath):
            return []
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []

    def _write_json(self, filepath, data_list):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump([item.to_dict() for item in data_list], f, indent=4)

    def _initialize_sample_data(self):
        if not os.path.exists(FILES["buses"]):
            self.save_buses([
                Bus("B101", "AP39TX1234", 24, "AC Sleeper"),
                Bus("B102", "AP39TX5678", 32, "Super Luxury Seater"),
            ])

        if not os.path.exists(FILES["routes"]):
            self.save_routes([
                Route("R101", "Visakhapatnam", "Hyderabad", "21:00", 1250.0),
                Route("R102", "Visakhapatnam", "Vijayawada", "07:30", 650.0),
            ])

        if not os.path.exists(FILES["passengers"]):
            self.save_passengers([
                Passenger("P101", "Ravi Kumar", "9876543210"),
                Passenger("P102", "Ananya Sharma", "9123456780"),
            ])

        if not os.path.exists(FILES["tickets"]):
            tomorrow = (date.today() + timedelta(days=1)).strftime("%Y-%m-%d")
            self.save_tickets([
                Ticket("T1001", "P101", "B101", "R101", tomorrow, 2, "CONFIRMED"),
                Ticket("T1002", "P102", "B101", "R101", tomorrow, 7, "CONFIRMED"),
            ])

    def load_buses(self):
        return [Bus.from_dict(d) for d in self._read_json(FILES["buses"])]

    def save_buses(self, buses):
        self._write_json(FILES["buses"], buses)

    def load_routes(self):
        return [Route.from_dict(d) for d in self._read_json(FILES["routes"])]

    def save_routes(self, routes):
        self._write_json(FILES["routes"], routes)

    def load_passengers(self):
        return [Passenger.from_dict(d) for d in self._read_json(FILES["passengers"])]

    def save_passengers(self, passengers):
        self._write_json(FILES["passengers"], passengers)

    def load_tickets(self):
        return [Ticket.from_dict(d) for d in self._read_json(FILES["tickets"])]

    def save_tickets(self, tickets):
        self._write_json(FILES["tickets"], tickets)
