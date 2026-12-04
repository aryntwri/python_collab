import csv
import os
from datetime import datetime

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bookings.csv")
FIELDS = ["room", "date", "start", "end", "club"]
MAX_DURATION = 120  


def to_minutes(time_str):
    try:
        t = datetime.strptime(time_str, "%H:%M")
        return t.hour * 60 + t.minute
    except ValueError:
        return None


def valid_date(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def load_bookings():
    try:
        with open(FILE, newline="") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        return []


def save_bookings(bookings):
    with open(FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(bookings)


def check_conflict(bookings, room, date, start, end):
    for b in bookings:
        if b["room"].lower() == room.lower() and b["date"] == date:
            if start < to_minutes(b["end"]) and end > to_minutes(b["start"]):
                return b
    return None


def add_booking(room, date, start_str, end_str, club):
    room, date, club = room.strip(), date.strip(), club.strip()
    start_str, end_str = start_str.strip(), end_str.strip()

    if not room or not club:
        print("Room and club names cannot be empty.")
        return False
    if not valid_date(date):
        print("Invalid date. Please use YYYY-MM-DD (e.g. 2026-10-05).")
        return False

    start, end = to_minutes(start_str), to_minutes(end_str)
    if start is None or end is None:
        print("Invalid time format. Please use HH:MM (e.g. 14:30).")
        return False
    if start >= end:
        print("Invalid time range: start time must be before end time.")
        return False
    if end - start > MAX_DURATION:
        print("Booking too long: a room can be booked for 2 hours at most.")
        return False

    bookings = load_bookings()
    clash = check_conflict(bookings, room, date, start, end)
    if clash:
        print(f"Conflict! {clash['room']} is already booked from {clash['start']} to "
              f"{clash['end']} by {clash['club']}.")
        print(f"Suggestion: try a slot starting at {clash['end']} or later.")
        return False

    write_header = not os.path.exists(FILE) or os.path.getsize(FILE) == 0
    with open(FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow({"room": room, "date": date, "start": start_str,
                         "end": end_str, "club": club})
    print(f"Booking confirmed: {room} on {date}, {start_str}-{end_str} ({club}).")
    return True


def list_bookings():
    bookings = load_bookings()
    if not bookings:
        print("No bookings found.")
        return
    for b in bookings:
        print(f"{b['room']} | {b['date']} | {b['start']}-{b['end']} | {b['club']}")


def cancel_booking(room, date, start_str):
    room, date, start_str = room.strip(), date.strip(), start_str.strip()
    bookings = load_bookings()
    for i, b in enumerate(bookings):
        if (b["room"].lower() == room.lower() and b["date"] == date
                and b["start"] == start_str):
            removed = bookings.pop(i)
            save_bookings(bookings)
            print(f"Cancelled: {removed['room']} on {removed['date']}, "
                  f"{removed['start']}-{removed['end']} ({removed['club']}).")
            return True
    print("No matching booking.")
    return False


MENU = """
SlotSync
1) Book a room
2) List bookings
3) Cancel a booking
4) Quit"""


def main():
    try:
        while True:
            print(MENU)
            choice = input("> ").strip()
            if choice == "1":
                add_booking(input("Room: "), input("Date (YYYY-MM-DD): "),
                            input("Start (HH:MM): "), input("End (HH:MM): "),
                            input("Club: "))
            elif choice == "2":
                list_bookings()
            elif choice == "3":
                cancel_booking(input("Room: "), input("Date (YYYY-MM-DD): "),
                               input("Start time (HH:MM): "))
            elif choice == "4":
                print("Goodbye.")
                break
            else:
                print("Please choose 1-4.")
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye.")


if __name__ == "__main__":
    main()


#testing git commits and pr
