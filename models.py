"""Object-oriented models for the Hotel Booking Agency project."""

from __future__ import annotations

from logger import get_booking_logger


# Change this value to update seasonal pricing across all rooms.
# Allowed values: "Summer", "Autumn", "Winter", "Spring"
CURRENT_SEASON = "Spring"

SEASONAL_PRICE_MULTIPLIERS = {
    "Summer": 1.20,
    "Autumn": 1.05,
    "Winter": 0.90,
    "Spring": 1.00,
}


class Room:
    """Represents one hotel room."""

    def __init__(
        self,
        room_number: int,
        room_type: str,
        price_per_night: float,
        is_available: bool,
        max_guests: int,
    ) -> None:
        self.room_number = room_number
        self.room_type = room_type
        self.price_per_night = price_per_night
        self.is_available = is_available
        self.max_guests = max_guests

    def book_room(self) -> None:
        """Mark this room as unavailable."""
        self.is_available = False

    def release_room(self) -> None:
        """Mark this room as available again."""
        self.is_available = True

    def calculate_price(self, nights: int) -> float:
        """Calculate the price for a number of nights with seasonal pricing."""
        multiplier = SEASONAL_PRICE_MULTIPLIERS.get(CURRENT_SEASON, 1.00)
        return round(self.price_per_night * nights * multiplier, 2)

    def __str__(self) -> str:
        availability = "Available" if self.is_available else "Booked"
        return (
            f"Room {self.room_number} - {self.room_type} "
            f"({availability}), {self.price_per_night} GEL/night"
        )


class Customer:
    """Represents a hotel customer."""

    def __init__(self, name: str, budget: float) -> None:
        self.name = name
        self.budget = budget
        self.booked_rooms: list[Room] = []
        self.reward_points = 0
        self.booking_totals: dict[int, float] = {}

    def add_room(self, room: Room) -> None:
        """Add a room to the customer's booking list."""
        self.booked_rooms.append(room)

    def remove_room(self, room: Room) -> None:
        """Remove a room from the customer's booking list."""
        if room in self.booked_rooms:
            self.booked_rooms.remove(room)
            self.booking_totals.pop(room.room_number, None)

    def pay_for_booking(self, total_price: float) -> bool:
        """
        Pay for a booking if the customer has enough budget.

        Returns True when payment succeeds and False when funds are insufficient.
        """
        if self.budget < total_price:
            return False

        self.budget = round(self.budget - total_price, 2)
        self.reward_points += int(total_price // 100) * 10
        return True

    def show_booking_summary(self) -> str:
        """Return booked rooms, total cost, budget, and reward points."""
        if not self.booked_rooms:
            return f"{self.name} has no booked rooms."

        room_numbers = [
            str(room.room_number)
            for room in self.booked_rooms
        ]
        total_cost = round(sum(self.booking_totals.values()), 2)

        return (
            f"{self.name} booked room(s): {', '.join(room_numbers)}. "
            f"Total booking cost: {total_cost} GEL. "
            f"Remaining budget: {self.budget} GEL. "
            f"Reward points: {self.reward_points}."
        )


class Hotel:
    """Represents the hotel and manages room bookings."""

    def __init__(self, name: str, rooms: list[Room]) -> None:
        self.name = name
        self.rooms = rooms
        self.bookings_log: list[str] = []
        self.last_message = ""
        self.logger = get_booking_logger()

    def show_available_rooms(self, room_type: str | None = None) -> list[Room]:
        """Return available rooms, optionally filtered by room type."""
        available_rooms = [
            room
            for room in self.rooms
            if room.is_available
        ]

        if room_type:
            available_rooms = [
                room
                for room in available_rooms
                if room.room_type.lower() == room_type.lower()
            ]

        return available_rooms

    def find_room(self, room_number: int) -> Room | None:
        """Find a room by room number."""
        for room in self.rooms:
            if room.room_number == room_number:
                return room
        return None

    def calculate_total_booking(self, room_number: int, nights: int) -> float:
        """Calculate the total price for a specific room and number of nights."""
        room = self.find_room(room_number)

        if room is None:
            raise ValueError("Room not found.")

        return room.calculate_price(nights)

    def book_room_for_customer(
        self,
        customer: Customer,
        room_number: int,
        nights: int,
    ) -> bool:
        """Book a room when it is available and the customer can pay."""
        room = self.find_room(room_number)

        if room is None:
            self.last_message = "Room was not found."
            return False

        if not room.is_available:
            self.last_message = "This room is already booked."
            return False

        total_price = room.calculate_price(nights)

        if not customer.pay_for_booking(total_price):
            self.last_message = "The customer does not have enough budget."
            return False

        room.book_room()
        customer.add_room(room)
        customer.booking_totals[room.room_number] = total_price
        self.log_booking(customer, room, total_price)

        self.last_message = (
            f"Room {room.room_number} booked successfully for {total_price} GEL."
        )
        return True

    def cancel_booking(
        self,
        customer: Customer,
        room_number: int,
    ) -> bool:
        """Cancel a booking and make the room available again."""
        room = self.find_room(room_number)

        if room is None:
            self.last_message = "Room was not found."
            return False

        if room not in customer.booked_rooms:
            self.last_message = "This customer has not booked that room."
            return False

        room.release_room()
        customer.remove_room(room)

        self.last_message = f"Booking for Room {room.room_number} was cancelled."
        return True

    def log_booking(
        self,
        customer: Customer,
        room: Room,
        total_price: float,
    ) -> None:
        """Save booking information in memory and in bookings.log."""
        message = (
            f"Customer {customer.name} booked Room {room.room_number}\n"
            f"Price: {total_price} GEL"
        )
        self.bookings_log.append(message)
        self.logger.info(message)


def create_sample_hotel() -> Hotel:
    """Create a hotel with sample rooms for the app and tests."""
    rooms = [
        Room(101, "Single", 90.00, True, 1),
        Room(102, "Single", 110.00, True, 1),
        Room(201, "Double", 160.00, True, 2),
        Room(202, "Double", 185.00, True, 2),
        Room(301, "Suite", 280.00, True, 4),
        Room(302, "Suite", 340.00, True, 5),
    ]
    return Hotel("Hotel Booking Agency", rooms)
