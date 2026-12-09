class Entity:
    """Base class demonstrating inheritance and polymorphism."""
    def to_dict(self):
        raise NotImplementedError("Subclasses must implement to_dict()")


class Bus(Entity):
    def __init__(self, bus_id, registration_number, seat_capacity, bus_type):
        self.bus_id = str(bus_id).strip()
        self.registration_number = str(registration_number).strip().upper()
        self.seat_capacity = int(seat_capacity)
        self.bus_type = str(bus_type).strip()

    def to_dict(self):
        return {
            "bus_id": self.bus_id,
            "registration_number": self.registration_number,
            "seat_capacity": self.seat_capacity,
            "bus_type": self.bus_type
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["bus_id"],
            data["registration_number"],
            data["seat_capacity"],
            data["bus_type"]
        )


class Route(Entity):
    def __init__(self, route_id, source, destination, departure_time, fare):
        self.route_id = str(route_id).strip()
        self.source = str(source).strip().title()
        self.destination = str(destination).strip().title()
        self.departure_time = str(departure_time).strip()
        self.fare = float(fare)

    def to_dict(self):
        return {
            "route_id": self.route_id,
            "source": self.source,
            "destination": self.destination,
            "departure_time": self.departure_time,
            "fare": self.fare
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["route_id"],
            data["source"],
            data["destination"],
            data["departure_time"],
            data["fare"]
        )


class Passenger(Entity):
    def __init__(self, passenger_id, name, phone):
        self.passenger_id = str(passenger_id).strip()
        self.name = str(name).strip().title()
        self.phone = str(phone).strip()

    def to_dict(self):
        return {
            "passenger_id": self.passenger_id,
            "name": self.name,
            "phone": self.phone
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["passenger_id"],
            data["name"],
            data["phone"]
        )


class Ticket(Entity):
    def __init__(self, ticket_id, passenger_id, bus_id, route_id, travel_date, seat_number, status="CONFIRMED"):
        self.ticket_id = str(ticket_id).strip()
        self.passenger_id = str(passenger_id).strip()
        self.bus_id = str(bus_id).strip()
        self.route_id = str(route_id).strip()
        self.travel_date = str(travel_date).strip()
        self.seat_number = int(seat_number)
        self.status = str(status).strip().upper()

    def to_dict(self):
        return {
            "ticket_id": self.ticket_id,
            "passenger_id": self.passenger_id,
            "bus_id": self.bus_id,
            "route_id": self.route_id,
            "travel_date": self.travel_date,
            "seat_number": self.seat_number,
            "status": self.status
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["ticket_id"],
            data["passenger_id"],
            data["bus_id"],
            data["route_id"],
            data["travel_date"],
            data["seat_number"],
            data.get("status", "CONFIRMED")
        )
