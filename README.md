# Bus Ticket Reservation Management System (Project 14)

## 1. Project Overview
A modular Object-Oriented Python application built for a bus operator to manage fleets, routes, passenger registrations, trip searches, interactive seat bookings, ticket cancellations, and occupancy/revenue reports. It provides both a **menu-driven Terminal CLI (`main.py`)** and a **zero-dependency Web Frontend (`app.py` + `index.html`)** synchronized in real time via persistent JSON storage.

---

## 2. Project Architecture & Modules
- **`models.py`**: Defines the base `Entity` class and concrete domain models (`Bus`, `Route`, `Passenger`, `Ticket`).
- **`storage.py`**: Implements `StorageManager` to read/write persistent records in JSON format inside the `data/` folder and initializes sample records on first startup.
- **`system.py`**: Implements `ReservationSystem` containing core business logic, input validations, double-booking prevention, soft cancellation (retaining cancelled history), and occupancy reporting.
- **`main.py`**: Terminal menu-driven CLI interface (Options `0`–`9`) with continuous loop and exception handling.
- **`app.py` & `index.html`**: Core Python `http.server` web backend and responsive light-themed frontend featuring a 2+2 visual bus seat layout.

---

## 3. OOP Concepts & Design
- **Encapsulation**: Each class (`Bus`, `Route`, `Passenger`, `Ticket`, `ReservationSystem`, `StorageManager`) manages its own attributes, data formatting, and responsibilities without relying on global state.
- **Inheritance & Polymorphism**: `Bus`, `Route`, `Passenger`, and `Ticket` inherit from the base `Entity` class in `models.py` and override the polymorphic `to_dict()` method for uniform JSON serialization.

---

## 4. File Formats & Persistence
All records are stored persistently inside the `data/` directory in **JSON** format:
- `data/buses.json` — Bus fleet records (`bus_id`, `registration_number`, `seat_capacity`, `bus_type`)
- `data/routes.json` — Route schedules (`route_id`, `source`, `destination`, `departure_time`, `fare`)
- `data/passengers.json` — Registered passengers (`passenger_id`, `name`, `phone`)
- `data/tickets.json` — Booking records (`ticket_id`, `passenger_id`, `bus_id`, `route_id`, `travel_date`, `seat_number`, `status` as `CONFIRMED` or `CANCELLED`)

*Note: Cancelled tickets are retained with `status: "CANCELLED"` for audit and reporting while immediately releasing the seat for future bookings.*

---

## 5. How to Run
Ensure **Python 3.x** is installed (uses Core Python standard library only—no `pip install` required).

1. **Run the Web Frontend:**
   ```bash
   python app.py
