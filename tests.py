"""Tests for the Hotel Booking Agency project."""

from app import app, customers, hotel
from models import Customer, Room, create_sample_hotel


def test_booking_different_names_creates_separate_customers() -> None:
    customers.clear()
    for room in hotel.rooms:
        room.release_room()

    client = app.test_client()
    client.post(
        "/book",
        data={"customer_name": "User1", "budget": "1000", "room_number": "101", "nights": "1"},
    )
    client.post(
        "/book",
        data={"customer_name": "User2", "budget": "1000", "room_number": "102", "nights": "1"},
    )

    assert set(customers) == {"User1", "User2"}
    assert [room.room_number for room in customers["User1"].booked_rooms] == [101]
    assert [room.room_number for room in customers["User2"].booked_rooms] == [102]


def test_customer_pay_for_booking_successful_payment() -> None:
    customer = Customer("John", 500.00)

    result = customer.pay_for_booking(320.00)

    assert result is True
    assert customer.budget == 180.00
    assert customer.reward_points == 30


def test_customer_pay_for_booking_insufficient_funds() -> None:
    customer = Customer("Ana", 100.00)

    result = customer.pay_for_booking(150.00)

    assert result is False
    assert customer.budget == 100.00
    assert customer.reward_points == 0


def test_hotel_book_room_for_customer_available_room() -> None:
    hotel = create_sample_hotel()
    customer = Customer("Mariam", 1000.00)

    success = hotel.book_room_for_customer(customer, 101, 2)
    room = hotel.find_room(101)

    assert success is True
    assert "booked successfully" in hotel.last_message
    assert room is not None
    assert room.is_available is False
    assert room in customer.booked_rooms
    assert customer.booking_totals[101] == 180.00


def test_hotel_book_room_for_customer_unavailable_room() -> None:
    hotel = create_sample_hotel()
    first_customer = Customer("Nino", 1000.00)
    second_customer = Customer("Giorgi", 1000.00)

    hotel.book_room_for_customer(first_customer, 201, 1)
    success = hotel.book_room_for_customer(second_customer, 201, 1)

    assert success is False
    assert hotel.last_message == "This room is already booked."
    assert len(second_customer.booked_rooms) == 0


def test_room_can_calculate_price_with_default_spring_season() -> None:
    room = Room(401, "Suite", 200.00, True, 3)

    assert room.calculate_price(2) == 400.00
