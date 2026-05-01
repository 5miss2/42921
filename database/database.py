import json
import os
from datetime import date
from typing import Dict, List, Optional

from models import User, Vehicle, Route, Booking, Trip, Review
from config.settings import DATA_DIR


class Database:
    def __init__(self):
        self.data_dir = DATA_DIR
        os.makedirs(self.data_dir, exist_ok=True)
        
        self.users_file = os.path.join(self.data_dir, "users.json")
        self.routes_file = os.path.join(self.data_dir, "routes.json")
        self.bookings_file = os.path.join(self.data_dir, "bookings.json")
        self.trips_file = os.path.join(self.data_dir, "trips.json")
        self.reviews_file = os.path.join(self.data_dir, "reviews.json")
        
        self._init_files()
    
    def _init_files(self):
        for file_path in [
            self.users_file, self.routes_file, self.bookings_file,
            self.trips_file, self.reviews_file
        ]:
            if not os.path.exists(file_path):
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump([], f)
    
    def _load_json(self, file_path: str) -> List[Dict]:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_json(self, file_path: str, data: List[Dict]) -> bool:
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception:
            return False
    
    def save_user(self, user: User) -> bool:
        users = self._load_json(self.users_file)
        users.append(user.to_dict())
        return self._save_json(self.users_file, users)
    
    def get_user(self, user_id: str) -> Optional[User]:
        users = self._load_json(self.users_file)
        for user_data in users:
            if user_data["user_id"] == user_id:
                return User.from_dict(user_data)
        return None
    
    def get_user_by_phone(self, phone: str) -> Optional[User]:
        users = self._load_json(self.users_file)
        for user_data in users:
            if user_data["phone"] == phone:
                return User.from_dict(user_data)
        return None
    
    def get_user_by_id_number(self, id_number: str) -> Optional[User]:
        users = self._load_json(self.users_file)
        for user_data in users:
            if user_data.get("id_number") == id_number:
                return User.from_dict(user_data)
        return None
    
    def get_all_users(self) -> List[User]:
        users_data = self._load_json(self.users_file)
        return [User.from_dict(data) for data in users_data]
    
    def update_user(self, user: User) -> bool:
        users = self._load_json(self.users_file)
        for i, user_data in enumerate(users):
            if user_data["user_id"] == user.user_id:
                users[i] = user.to_dict()
                return self._save_json(self.users_file, users)
        return False
    
    def save_route(self, route: Route) -> bool:
        routes = self._load_json(self.routes_file)
        routes.append(route.to_dict())
        return self._save_json(self.routes_file, routes)
    
    def get_route(self, route_id: str) -> Optional[Route]:
        routes = self._load_json(self.routes_file)
        for route_data in routes:
            if route_data["route_id"] == route_id:
                return Route.from_dict(route_data)
        return None
    
    def get_all_routes(self) -> List[Route]:
        routes_data = self._load_json(self.routes_file)
        return [Route.from_dict(data) for data in routes_data]
    
    def get_routes_by_driver(self, driver_id: str) -> List[Route]:
        routes = self.get_all_routes()
        return [r for r in routes if r.driver_id == driver_id]
    
    def update_route(self, route: Route) -> bool:
        routes = self._load_json(self.routes_file)
        for i, route_data in enumerate(routes):
            if route_data["route_id"] == route.route_id:
                routes[i] = route.to_dict()
                return self._save_json(self.routes_file, routes)
        return False
    
    def save_booking(self, booking: Booking) -> bool:
        bookings = self._load_json(self.bookings_file)
        bookings.append(booking.to_dict())
        return self._save_json(self.bookings_file, bookings)
    
    def get_booking(self, booking_id: str) -> Optional[Booking]:
        bookings = self._load_json(self.bookings_file)
        for booking_data in bookings:
            if booking_data["booking_id"] == booking_id:
                return Booking.from_dict(booking_data)
        return None
    
    def get_all_bookings(self) -> List[Booking]:
        bookings_data = self._load_json(self.bookings_file)
        return [Booking.from_dict(data) for data in bookings_data]
    
    def get_bookings_by_passenger(self, passenger_id: str) -> List[Booking]:
        bookings = self.get_all_bookings()
        return [b for b in bookings if b.passenger_id == passenger_id]
    
    def get_active_bookings_by_passenger(self, passenger_id: str) -> List[Booking]:
        from models import BookingStatus
        bookings = self.get_bookings_by_passenger(passenger_id)
        return [b for b in bookings if b.status in [BookingStatus.PENDING, BookingStatus.CONFIRMED]]
    
    def get_no_show_bookings_by_passenger(self, passenger_id: str) -> List[Booking]:
        from models import BookingStatus
        bookings = self.get_bookings_by_passenger(passenger_id)
        return [b for b in bookings if b.status == BookingStatus.NO_SHOW]
    
    def get_bookings_by_route(self, route_id: str) -> List[Booking]:
        bookings = self.get_all_bookings()
        return [b for b in bookings if b.route_id == route_id]
    
    def update_booking(self, booking: Booking) -> bool:
        bookings = self._load_json(self.bookings_file)
        for i, booking_data in enumerate(bookings):
            if booking_data["booking_id"] == booking.booking_id:
                bookings[i] = booking.to_dict()
                return self._save_json(self.bookings_file, bookings)
        return False
    
    def save_trip(self, trip: Trip) -> bool:
        trips = self._load_json(self.trips_file)
        trips.append(trip.to_dict())
        return self._save_json(self.trips_file, trips)
    
    def get_trip(self, trip_id: str) -> Optional[Trip]:
        trips = self._load_json(self.trips_file)
        for trip_data in trips:
            if trip_data["trip_id"] == trip_id:
                return Trip.from_dict(trip_data)
        return None
    
    def get_all_trips(self) -> List[Trip]:
        trips_data = self._load_json(self.trips_file)
        return [Trip.from_dict(data) for data in trips_data]
    
    def get_trips_by_driver(self, driver_id: str) -> List[Trip]:
        trips = self.get_all_trips()
        return [t for t in trips if t.driver_id == driver_id]
    
    def get_trips_by_passenger(self, passenger_id: str) -> List[Trip]:
        trips = self.get_all_trips()
        return [t for t in trips if passenger_id in t.passenger_ids]
    
    def update_trip(self, trip: Trip) -> bool:
        trips = self._load_json(self.trips_file)
        for i, trip_data in enumerate(trips):
            if trip_data["trip_id"] == trip.trip_id:
                trips[i] = trip.to_dict()
                return self._save_json(self.trips_file, trips)
        return False
    
    def save_review(self, review: Review) -> bool:
        reviews = self._load_json(self.reviews_file)
        reviews.append(review.to_dict())
        return self._save_json(self.reviews_file, reviews)
    
    def get_review(self, review_id: str) -> Optional[Review]:
        reviews = self._load_json(self.reviews_file)
        for review_data in reviews:
            if review_data["review_id"] == review_id:
                return Review.from_dict(review_data)
        return None
    
    def get_all_reviews(self) -> List[Review]:
        reviews_data = self._load_json(self.reviews_file)
        return [Review.from_dict(data) for data in reviews_data]
    
    def get_reviews_by_target(self, target_id: str) -> List[Review]:
        reviews = self.get_all_reviews()
        return [r for r in reviews if r.target_id == target_id]
    
    def get_reviews_by_reviewer(self, reviewer_id: str) -> List[Review]:
        reviews = self.get_all_reviews()
        return [r for r in reviews if r.reviewer_id == reviewer_id]
