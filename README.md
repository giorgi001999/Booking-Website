# Hotel Booking Agency

Hotel Booking Agency is a beginner-friendly Python Flask project for a programming course. It demonstrates object-oriented programming with separate classes for rooms, customers, and the hotel.

The app keeps all data in memory. It does not use a database, so bookings reset when the Flask server restarts.

## Project Structure

```text
hotel_booking/
├── app.py
├── models.py
├── logger.py
├── requirements.txt
├── bookings.log
├── tests.py
├── templates/
│   └── index.html
├── static/
│   └── style.css
└── README.md
```

## Features

- View six sample hotel rooms
- Book a room by entering a customer name, budget, room number, and number of nights
- Cancel a booked room
- Calculate room prices with seasonal pricing
- Track customer reward points
- Log successful bookings to `bookings.log`
- Test important business logic with pytest

## Seasonal Pricing

The current season is stored in `models.py`:

```python
CURRENT_SEASON = "Spring"
```

Change this value to one of the following:

- `Summer` adds 20%
- `Autumn` adds 5%
- `Winter` subtracts 10%
- `Spring` keeps the normal price

## Installation

Open a terminal inside the `hotel_booking` folder and install the dependencies:

```bash
pip install -r requirements.txt
```

## Running Flask

Start the Flask app:

```bash
python app.py
```

Then open the local URL shown in the terminal, usually:

```text
http://127.0.0.1:5000
```

## Running Tests

Run the pytest test suite from inside the `hotel_booking` folder:

```bash
pytest tests.py
```

## Notes for Students

- `models.py` contains the main OOP classes.
- `app.py` connects the classes to Flask routes.
- `templates/index.html` uses Jinja2 to show Python data in HTML.
- `static/style.css` styles the page with modern responsive CSS.
- `logger.py` configures Python logging for successful bookings.
