from typing import List, Optional, Tuple
from datetime import date

from database import Database
from models import Trip, TripStatus, Booking, BookingStatus, Route, RouteStatus, User
from utils.helpers import generate_id
from utils.calculator import split_cost


class TripService:
    def __init__(self, db: Database):
        self.db = db
    
    def create_trip_from_bookings(
        self,
        route_id: str,
        booking_ids: List[str]
    ) -> Optional[Trip]:
        route = self.db.get_route(route_id)
        if not route:
            return None
        
        confirmed_bookings = []
        passenger_ids = []
        total_amount = 0.0
        
        for booking_id in booking_ids:
            booking = self.db.get_booking(booking_id)
            if booking and booking.status == BookingStatus.CONFIRMED and booking.route_id == route_id:
                confirmed_bookings.append(booking)
                passenger_ids.append(booking.passenger_id)
                total_amount += booking.total_amount
        
        if not confirmed_bookings:
            return None
        
        trip_id = generate_id("TRP")
        trip = Trip(
            trip_id=trip_id,
            route_id=route_id,
            driver_id=route.driver_id,
            passenger_ids=passenger_ids,
            total_amount=total_amount,
            start_time=date.today(),
            status=TripStatus.IN_PROGRESS
        )
        
        self.db.save_trip(trip)
        
        route.status = RouteStatus.ACTIVE
        self.db.update_route(route)
        
        return trip
    
    def get_trip(self, trip_id: str) -> Optional[Trip]:
        return self.db.get_trip(trip_id)
    
    def get_all_trips(self) -> List[Trip]:
        return self.db.get_all_trips()
    
    def get_trips_by_driver(self, driver_id: str) -> List[Trip]:
        return self.db.get_trips_by_driver(driver_id)
    
    def get_trips_by_passenger(self, passenger_id: str) -> List[Trip]:
        return self.db.get_trips_by_passenger(passenger_id)
    
    def get_in_progress_trips(self) -> List[Trip]:
        trips = self.get_all_trips()
        return [t for t in trips if t.status == TripStatus.IN_PROGRESS]
    
    def complete_trip(self, trip_id: str, actual_distance: float) -> bool:
        trip = self.get_trip(trip_id)
        if not trip or trip.status != TripStatus.IN_PROGRESS:
            return False
        
        trip.status = TripStatus.COMPLETED
        trip.actual_distance = actual_distance
        trip.end_time = date.today()
        
        self.db.update_trip(trip)
        
        route = self.db.get_route(trip.route_id)
        if route:
            route.status = RouteStatus.COMPLETED
            self.db.update_route(route)
        
        return True
    
    def cancel_trip(self, trip_id: str, reason: str) -> bool:
        trip = self.get_trip(trip_id)
        if not trip or trip.status != TripStatus.IN_PROGRESS:
            return False
        
        trip.status = TripStatus.CANCELLED
        self.db.update_trip(trip)
        
        route = self.db.get_route(trip.route_id)
        if route:
            route.status = RouteStatus.CANCELLED
            self.db.update_route(route)
        
        return True
    
    def split_trip_cost(self, trip_id: str) -> List[Tuple[str, float]]:
        trip = self.get_trip(trip_id)
        if not trip:
            return []
        
        return split_cost(trip.total_amount, trip.passenger_ids)
