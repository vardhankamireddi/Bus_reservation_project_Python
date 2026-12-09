from system import ReservationSystem


def print_menu():
    print("\n" + "=" * 54)
    print("     BUS TICKET RESERVATION MANAGEMENT SYSTEM")
    print("=" * 54)
    print("1. Add New Bus")
    print("2. Add New Route")
    print("3. Register Passenger")
    print("4. View All Buses, Routes & Passengers")
    print("5. Search Trips & Available Seats")
    print("6. Book a Ticket")
    print("7. Cancel a Ticket")
    print("8. View Passenger Ticket History")
    print("9. Trip Occupancy & Revenue Report")
    print("0. Exit")
    print("=" * 54)


def main():
    system = ReservationSystem()
    print("Welcome! Saved records loaded successfully (synced with Web UI).")

    while True:
        print_menu()
        choice = input("Enter your choice (0-9): ").strip()

        try:
            if choice == "1":
                b_id = input("Enter Bus ID (e.g., B103): ")
                reg = input("Enter Registration Number (e.g., AP39AB9999): ")
                cap = int(input("Enter Seat Capacity (4-60): "))
                b_type = input("Enter Bus Type (e.g., AC Sleeper): ")
                bus = system.add_bus(b_id, reg, cap, b_type)
                print(f"[SUCCESS] Bus '{bus.bus_id}' added and saved.")

            elif choice == "2":
                r_id = input("Enter Route ID (e.g., R103): ")
                src = input("Enter Source City: ")
                dst = input("Enter Destination City: ")
                dep = input("Enter Departure Time (HH:MM): ")
                fare = float(input("Enter Ticket Fare (INR): "))
                route = system.add_route(r_id, src, dst, dep, fare)
                print(f"[SUCCESS] Route '{route.route_id}' ({route.source} -> {route.destination}) added.")

            elif choice == "3":
                p_id = input("Enter Passenger ID (e.g., P103): ")
                name = input("Enter Passenger Name: ")
                phone = input("Enter 10-digit Phone Number: ")
                p = system.register_passenger(p_id, name, phone)
                print(f"[SUCCESS] Passenger '{p.name}' registered with ID '{p.passenger_id}'.")

            elif choice == "4":
                system.reload()
                print("\n--- BUSES ---")
                for b in system.buses.values():
                    print(f"{b.bus_id} | {b.registration_number} | {b.bus_type} | Seats: {b.seat_capacity}")
                print("\n--- ROUTES ---")
                for r in system.routes.values():
                    print(f"{r.route_id} | {r.source} -> {r.destination} | Dep: {r.departure_time} | Rs.{r.fare}")
                print("\n--- PASSENGERS ---")
                for p in system.passengers.values():
                    print(f"{p.passenger_id} | {p.name} | Phone: {p.phone}")

            elif choice == "5":
                src = input("Enter Source City: ")
                dst = input("Enter Destination City: ")
                t_date = input("Enter Travel Date (YYYY-MM-DD): ")
                trips = system.search_trips(src, dst, t_date)
                if not trips:
                    print("[INFO] No matching trips found.")
                else:
                    for item in trips:
                        r = item["route"]
                        b = item["bus"]
                        print(f"\nRoute: {r['route_id']} ({r['source']} -> {r['destination']}) @ {r['departure_time']} | Fare: Rs.{r['fare']}")
                        print(f"Bus: {b['bus_id']} ({b['bus_type']}) | Available Seats ({item['available_count']}): {item['available_seats']}")

            elif choice == "6":
                p_id = input("Enter Passenger ID: ").strip().upper()
                b_id = input("Enter Bus ID: ").strip().upper()
                r_id = input("Enter Route ID: ").strip().upper()
                t_date = input("Enter Travel Date (YYYY-MM-DD): ").strip()
                avail = system.get_available_seats(b_id, r_id, t_date)
                print(f"Available Seats: {avail}")
                seat = int(input("Enter Seat Number to book: "))
                ticket = system.book_ticket(p_id, b_id, r_id, t_date, seat)
                print(f"[SUCCESS] Ticket Booked! Ticket ID: {ticket.ticket_id} | Seat: {ticket.seat_number}")

            elif choice == "7":
                t_id = input("Enter Ticket ID to cancel: ")
                ticket = system.cancel_ticket(t_id)
                print(f"[SUCCESS] Ticket '{ticket.ticket_id}' cancelled. Seat {ticket.seat_number} is now released.")

            elif choice == "8":
                p_id = input("Enter Passenger ID: ")
                history = system.get_passenger_history(p_id)
                if not history:
                    print("[INFO] No tickets found for this passenger.")
                else:
                    for t in history:
                        print(f"Ticket: {t['ticket_id']} | Bus: {t['bus_id']} | Route: {t['route_id']} | Date: {t['travel_date']} | Seat: {t['seat_number']} | Status: {t['status']}")

            elif choice == "9":
                report = system.get_occupancy_report()
                if not report:
                    print("[INFO] No booking data available for report.")
                else:
                    print("\n--- TRIP OCCUPANCY & REVENUE REPORT ---")
                    for row in report:
                        print(
                            f"Date: {row['travel_date']} | {row['route_name']} ({row['bus_id']}) | "
                            f"Booked: {row['booked']}/{row['capacity']} ({row['occupancy_pct']}%) | "
                            f"Cancelled: {row['cancelled']} | Revenue: Rs.{row['revenue']}"
                        )

            elif choice == "0":
                print("Exiting system. Goodbye!")
                break

            else:
                print("[ERROR] Invalid choice. Please enter 0 to 9.")

        except ValueError as e:
            print(f"[ERROR] {e}")
        except Exception as e:
            print(f"[UNEXPECTED ERROR] {e}")


if __name__ == "__main__":
    main()
