from datetime import datetime, date
from models import Bus, Route, Passenger, Ticket
from storage import StorageManager


class ReservationSystem:
    def __init__(self):
        self.storage = StorageManager()
        self.reload()

    def reload(self):
        """Always read latest state from JSON files so CLI and Web stay in sync."""
        self.buses = {b.bus_id: b for b in self.storage.load_buses()}
        self.routes = {r.route_id: r for r in self.storage.load_routes()}
        self.passengers = {p.passenger_id: p for p in self.storage.load_passengers()}
        self.tickets = {t.ticket_id: t for t in self.storage.load_tickets()}

    def _validate_date(self, travel_date_str):
        try:
            parsed = datetime.strptime(str(travel_date_str).strip(), "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Invalid date format. Use YYYY-MM-DD.")
        if parsed < date.today():
            raise ValueError("Cannot book or search for a past travel date.")
        return parsed

    def add_bus(self, bus_id, registration_number, seat_capacity, bus_type):
        self.reload()
        bus_id = str(bus_id).strip().upper()
        reg_num = str(registration_number).strip().upper()
        b_type = str(bus_type).strip()
        if not bus_id or not reg_num or not b_type:
            raise ValueError("All bus fields are required.")
        if bus_id in self.buses:
            raise ValueError(f"Bus ID '{bus_id}' already exists.")
        try:
            capacity = int(seat_capacity)
        except (TypeError, ValueError):
            raise ValueError("Seat capacity must be a valid number.")
        if capacity < 4 or capacity > 60:
            raise ValueError("Seat capacity must be between 4 and 60.")

        bus = Bus(bus_id, reg_num, capacity, b_type)
        self.buses[bus_id] = bus
        self.storage.save_buses(list(self.buses.values()))
        return bus

    def add_route(self, route_id, source, destination, departure_time, fare):
        self.reload()
        route_id = str(route_id).strip().upper()
        src = str(source).strip()
        dst = str(destination).strip()
        dep = str(departure_time).strip()
        if not route_id or not src or not dst or not dep:
            raise ValueError("All route fields are required.")
        if route_id in self.routes:
            raise ValueError(f"Route ID '{route_id}' already exists.")
        if src.lower() == dst.lower():
            raise ValueError("Source and destination cannot be the same.")
        try:
            fare_val = float(fare)
        except (TypeError, ValueError):
            raise ValueError("Fare must be a valid number.")
        if fare_val <= 0:
            raise ValueError("Fare must be greater than 0.")

        route = Route(route_id, src, dst, dep, fare_val)
        self.routes[route_id] = route
        self.storage.save_routes(list(self.routes.values()))
        return route

    def register_passenger(self, passenger_id, name, phone):
        self.reload()
        passenger_id = str(passenger_id).strip().upper()
        name_clean = str(name).strip()
        phone_clean = str(phone).strip()
        if not passenger_id or not name_clean or not phone_clean:
            raise ValueError("All passenger fields are required.")
        if passenger_id in self.passengers:
            raise ValueError(f"Passenger ID '{passenger_id}' already exists.")
        if not phone_clean.isdigit() or len(phone_clean) != 10:
            raise ValueError("Phone number must be exactly 10 digits.")

        passenger = Passenger(passenger_id, name_clean, phone_clean)
        self.passengers[passenger_id] = passenger
        self.storage.save_passengers(list(self.passengers.values()))
        return passenger

    def search_trips(self, source, destination, travel_date):
        self.reload()
        self._validate_date(travel_date)
        src = str(source).strip().lower()
        dst = str(destination).strip().lower()

        matching_routes = [
            r for r in self.routes.values()
            if r.source.lower() == src and r.destination.lower() == dst
        ]
        if not matching_routes:
            return []

        results = []
        for route in matching_routes:
            for bus in self.buses.values():
                avail_seats = self.get_available_seats(bus.bus_id, route.route_id, travel_date)
                results.append({
                    "route": route.to_dict(),
                    "bus": bus.to_dict(),
                    "travel_date": travel_date,
                    "available_count": len(avail_seats),
                    "available_seats": avail_seats
                })
        return results

    def get_available_seats(self, bus_id, route_id, travel_date):
        self.reload()
        if bus_id not in self.buses:
            raise ValueError(f"Bus ID '{bus_id}' not found.")
        if route_id not in self.routes:
            raise ValueError(f"Route ID '{route_id}' not found.")

        bus = self.buses[bus_id]
        booked_seats = {
            t.seat_number for t in self.tickets.values()
            if t.bus_id == bus_id
            and t.route_id == route_id
            and t.travel_date == travel_date
            and t.status == "CONFIRMED"
        }
        return [s for s in range(1, bus.seat_capacity + 1) if s not in booked_seats]

    def book_ticket(self, passenger_id, bus_id, route_id, travel_date, seat_number):
        self.reload()
        self._validate_date(travel_date)
        if passenger_id not in self.passengers:
            raise ValueError(f"Passenger ID '{passenger_id}' not found. Register first.")
        if bus_id not in self.buses:
            raise ValueError(f"Bus ID '{bus_id}' not found.")
        if route_id not in self.routes:
            raise ValueError(f"Route ID '{route_id}' not found.")

        bus = self.buses[bus_id]
        try:
            seat_num = int(seat_number)
        except (TypeError, ValueError):
            raise ValueError("Please select a valid seat number.")
        if seat_num < 1 or seat_num > bus.seat_capacity:
            raise ValueError(f"Seat number must be between 1 and {bus.seat_capacity}.")

        available = self.get_available_seats(bus_id, route_id, travel_date)
        if seat_num not in available:
            raise ValueError(f"Seat {seat_num} is already booked on {travel_date}.")

        next_num = 1001 + len(self.tickets)
        ticket_id = f"T{next_num}"
        while ticket_id in self.tickets:
            next_num += 1
            ticket_id = f"T{next_num}"

        ticket = Ticket(ticket_id, passenger_id, bus_id, route_id, travel_date, seat_num, "CONFIRMED")
        self.tickets[ticket_id] = ticket
        self.storage.save_tickets(list(self.tickets.values()))
        return ticket

    def cancel_ticket(self, ticket_id):
        self.reload()
        ticket_id = str(ticket_id).strip().upper()
        if ticket_id not in self.tickets:
            raise ValueError(f"Ticket ID '{ticket_id}' not found.")
        ticket = self.tickets[ticket_id]
        if ticket.status == "CANCELLED":
            raise ValueError(f"Ticket '{ticket_id}' is already cancelled.")

        ticket.status = "CANCELLED"
        self.storage.save_tickets(list(self.tickets.values()))
        return ticket

    def get_passenger_history(self, passenger_id):
        self.reload()
        passenger_id = str(passenger_id).strip().upper()
        if passenger_id not in self.passengers:
            raise ValueError(f"Passenger ID '{passenger_id}' not found.")
        return [t.to_dict() for t in self.tickets.values() if t.passenger_id == passenger_id]

    def get_occupancy_report(self):
        self.reload()
        report = []
        trip_keys = set((t.bus_id, t.route_id, t.travel_date) for t in self.tickets.values())
        for bus_id, route_id, travel_date in sorted(trip_keys):
            bus = self.buses.get(bus_id)
            route = self.routes.get(route_id)
            if not bus or not route:
                continue
            confirmed = sum(
                1 for t in self.tickets.values()
                if t.bus_id == bus_id and t.route_id == route_id and t.travel_date == travel_date and t.status == "CONFIRMED"
            )
            cancelled = sum(
                1 for t in self.tickets.values()
                if t.bus_id == bus_id and t.route_id == route_id and t.travel_date == travel_date and t.status == "CANCELLED"
            )
            occupancy_pct = round((confirmed / bus.seat_capacity) * 100, 1)
            revenue = confirmed * route.fare
            report.append({
                "travel_date": travel_date,
                "bus_id": bus_id,
                "bus_type": bus.bus_type,
                "route_id": route_id,
                "route_name": f"{route.source} -> {route.destination}",
                "capacity": bus.seat_capacity,
                "booked": confirmed,
                "cancelled": cancelled,
                "occupancy_pct": occupancy_pct,
                "revenue": revenue
            })
        return report
