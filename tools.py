
import json
import os
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)


def save_record(filename, record):
    path = DATA_DIR / filename

    if path.exists():
        with open(path, "r", encoding="utf-8") as file:
            records = json.load(file)
    else:
        records = []

    records.append(record)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=4, ensure_ascii=False)

    return record


def place_order(customer_name: str, item_name: str, quantity: int):
    """Record a customer's food order."""

    if quantity <= 0:
        return {"error": "Quantity must be greater than zero."}

    with open(BASE_DIR / "knowledge_base.json", "r", encoding="utf-8") as file:
        restaurant = json.load(file)

    item = next(
        (x for x in restaurant["menu"]
         if x["name"].lower() == item_name.lower()),
        None
    )

    if item is None:
        return {"error": "This food item is not available."}

    order = {
        "customer_name": customer_name,
        "item": item["name"],
        "quantity": quantity,
        "total": item["price"] * quantity,
        "created_at": datetime.now().isoformat()
    }

    save_record("orders.json", order)
    return {"message": "Order recorded successfully!", "order": order}


def book_table(customer_name: str, date: str, time: str, guests: int):
    """Record a customer's table reservation."""

    if guests <= 0:
        return {"error": "Number of guests must be greater than zero."}

    try:
        reservation_date = datetime.strptime(date, "%Y-%m-%d").date()
        if reservation_date < datetime.now().date():
            return {"error": "Please select a future date or today."}
    except ValueError:
        return {"error": "Date must be in YYYY-MM-DD format."}

    reservation = {
        "customer_name": customer_name,
        "date": date,
        "time": time,
        "guests": guests,
        "created_at": datetime.now().isoformat()
    }

    save_record("reservations.json", reservation)

    return {
        "message": "Reservation request recorded!",
        "reservation": reservation
    }


def submit_complaint(customer_name: str, complaint: str):
    """Record a customer's complaint."""

    if not complaint.strip():
        return {"error": "Please describe your complaint."}

    record = {
        "customer_name": customer_name,
        "complaint": complaint,
        "status": "Pending",
        "created_at": datetime.now().isoformat()
    }

    save_record("complaints.json", record)

    return {
        "message": "Complaint recorded successfully!",
        "complaint": record
    }
