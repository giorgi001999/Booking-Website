"""Flask application for the Hotel Booking Agency project."""

from flask import Flask, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue

from models import CURRENT_SEASON, Customer, create_sample_hotel

app = Flask(__name__)

# The project uses in-memory data only, so this data resets when the app restarts.
hotel = create_sample_hotel()
customers: dict[str, Customer] = {}


def get_customer(name: str, budget: float) -> Customer:
    """Return an existing customer or create a new one for the supplied name."""
    customer_name = name.strip() or "Guest"
    customer = customers.get(customer_name)

    if customer is None:
        customer = Customer(customer_name, budget)
        customers[customer_name] = customer

    return customer


@app.route("/", methods=["GET"])
def index() -> ResponseReturnValue:
    """Show the homepage with rooms, forms, and current booking details."""
    message = request.args.get("message", "")
    status = request.args.get("status", "")

    return render_template(
        "index.html",
        hotel=hotel,
        rooms=hotel.rooms,
        customers=customers.values(),
        current_season=CURRENT_SEASON,
        message=message,
        status=status,
    )


@app.route("/book", methods=["POST"])
def book() -> ResponseReturnValue:
    """Process a booking request from the form."""
    try:
        budget = float(request.form.get("budget", "0"))
        room_number = int(request.form.get("room_number", "0"))
        nights = int(request.form.get("nights", "1"))
    except ValueError:
        return redirect(
            url_for(
                "index",
                message="Please enter valid numbers for budget, room, and nights.",
                status="error",
            )
        )

    if nights <= 0:
        return redirect(
            url_for(
                "index",
                message="Number of nights must be at least 1.",
                status="error",
            )
        )

    customer = get_customer(request.form.get("customer_name", "Guest"), budget)

    success = hotel.book_room_for_customer(customer, room_number, nights)
    message = hotel.last_message
    status = "success" if success else "error"

    return redirect(url_for("index", message=message, status=status))


@app.route("/cancel", methods=["POST"])
def cancel() -> ResponseReturnValue:
    """Process a booking cancellation request from the form."""
    customer_name = request.form.get("cancel_customer_name", "").strip()
    customer = customers.get(customer_name)

    if customer is None:
        return redirect(
            url_for(
                "index",
                message="Customer was not found.",
                status="error",
            )
        )

    try:
        room_number = int(request.form.get("cancel_room_number", "0"))
    except ValueError:
        return redirect(
            url_for(
                "index",
                message="Please enter a valid room number to cancel.",
                status="error",
            )
        )

    success = hotel.cancel_booking(customer, room_number)
    message = hotel.last_message
    status = "success" if success else "error"

    return redirect(url_for("index", message=message, status=status))


if __name__ == "__main__":
    app.run(debug=True)
