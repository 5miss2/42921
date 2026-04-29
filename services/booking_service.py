from typing import List, Optional
from datetime import date

from database import Database
from models import Booking, BookingStatus, Route, RouteStatus, Trip, TripStatus
from utils.helpers import generate_id


class BookingService:
    def __init__(self, db: Database):
        self.db = db
    
    def create_booking(
        self,
        passenger_id: str,
        route_id: str,
        seats: int = 1
    ) -> Optional[Booking]:
        route = self.db.get_route(route_id)
        if not route or route.available_seats < seats or route.status != RouteStatus.PENDING:
            return None
        
        total_amount = route.price_per_seat * seats
        
        booking_id = generate_id("BOK")
        booking = Booking(
            booking_id=booking_id,
            passenger_id=passenger_id,
            route_id=route_id,
            seats=seats,
            total_amount=total_amount
        )
        
        self.db.save_booking(booking)
        return booking
    
    def get_booking(self, booking_id: str) -> Optional[Booking]:
        return self.db.get_booking(booking_id)
    
    def get_all_bookings(self) -> List[Booking]:
        return self.db.get_all_bookings()
    
    def get_bookings_by_passenger(self, passenger_id: str) -> List[Booking]:
        return self.db.get_bookings_by_passenger(passenger_id)
    
    def get_bookings_by_route(self, route_id: str) -> List[Booking]:
        return self.db.get_bookings_by_route(route_id)
    
    def get_pending_bookings_by_route(self, route_id: str) -> List[Booking]:
        bookings = self.get_bookings_by_route(route_id)
        return [b for b in bookings if b.status == BookingStatus.PENDING]
    
    def get_pending_bookings_by_driver(self, driver_id: str) -> List[Booking]:
        routes = self.db.get_routes_by_driver(driver_id)
        pending_bookings = []
        for route in routes:
            pending_bookings.extend(self.get_pending_bookings_by_route(route.route_id))
        return pending_bookings
    
    def confirm_booking(self, booking_id: str) -> bool:
        booking = self.get_booking(booking_id)
        if not booking or booking.status != BookingStatus.PENDING:
            return False
        
        route = self.db.get_route(booking.route_id)
        if not route or route.available_seats < booking.seats:
            return False
        
        route.reserve_seat(booking.seats)
        self.db.update_route(route)
        
        booking.status = BookingStatus.CONFIRMED
        return self.db.update_booking(booking)
    
    def reject_booking(self, booking_id: str, reason: str) -> bool:
        booking = self.get_booking(booking_id)
        if not booking or booking.status != BookingStatus.PENDING:
            return False
        
        booking.status = BookingStatus.REJECTED
        booking.reject_reason = reason
        return self.db.update_booking(booking)
    
    def cancel_booking(self, booking_id: str, reason: str) -> bool:
        booking = self.get_booking(booking_id)
        if not booking or booking.status != BookingStatus.PENDING:
            return False
        
        booking.status = BookingStatus.CANCELLED
        booking.reject_reason = reason
        return self.db.update_booking(booking)
