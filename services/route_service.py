from typing import List, Optional, Tuple
from datetime import date

from database import Database
from models import Route, RouteStatus
from utils.helpers import generate_id
from utils.calculator import calculate_fare


class RouteService:
    def __init__(self, db: Database):
        self.db = db
    
    def publish_route(
        self,
        driver_id: str,
        vehicle_id: str,
        start_location: str,
        end_location: str,
        departure_time: date,
        available_seats: int,
        price_per_seat: float,
        total_distance: float,
        estimated_duration: int,
        waypoints: List[str] = None,
        description: str = ""
    ) -> Route:
        route_id = generate_id("ROU")
        
        route = Route(
            route_id=route_id,
            driver_id=driver_id,
            vehicle_id=vehicle_id,
            start_location=start_location,
            end_location=end_location,
            departure_time=departure_time,
            available_seats=available_seats,
            price_per_seat=price_per_seat,
            total_distance=total_distance,
            estimated_duration=estimated_duration,
            waypoints=waypoints or [],
            description=description
        )
        
        self.db.save_route(route)
        return route
    
    def get_route(self, route_id: str) -> Optional[Route]:
        return self.db.get_route(route_id)
    
    def get_all_routes(self) -> List[Route]:
        return self.db.get_all_routes()
    
    def get_routes_by_driver(self, driver_id: str) -> List[Route]:
        return self.db.get_routes_by_driver(driver_id)
    
    def get_active_routes(self) -> List[Route]:
        routes = self.get_all_routes()
        return [r for r in routes if r.status == RouteStatus.PENDING]
    
    def update_route_status(self, route_id: str, new_status: RouteStatus) -> bool:
        route = self.get_route(route_id)
        if route:
            route.update_status(new_status)
            return self.db.update_route(route)
        return False
    
    def reserve_seats(self, route_id: str, seats: int = 1) -> bool:
        route = self.get_route(route_id)
        if route and route.reserve_seat(seats):
            return self.db.update_route(route)
        return False
    
    def cancel_reservation(self, route_id: str, seats: int = 1) -> bool:
        route = self.get_route(route_id)
        if route:
            route.cancel_reservation(seats)
            return self.db.update_route(route)
        return False
