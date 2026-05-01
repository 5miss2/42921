from typing import List, Tuple
from datetime import date, timedelta

from database import Database
from models import Route, RouteStatus
from config.settings import DISTANCE_MATCH_THRESHOLD, TIME_MATCH_THRESHOLD_MINUTES
from utils.calculator import calculate_distance


class MatchingService:
    def __init__(self, db: Database):
        self.db = db
    
    def find_matching_routes(
        self,
        start_location: str,
        end_location: str,
        departure_date: date,
        max_matches: int = 10
    ) -> List[Tuple[Route, float]]:
        active_routes = self._get_active_routes()
        
        matches = []
        for route in active_routes:
            match_score = self._calculate_match_score(
                route,
                start_location,
                end_location,
                departure_date
            )
            
            if match_score > 0:
                matches.append((route, match_score))
        
        matches.sort(key=lambda x: x[1], reverse=True)
        
        return matches[:max_matches]
    
    def _get_active_routes(self) -> List[Route]:
        all_routes = self.db.get_all_routes()
        today = date.today()
        
        active_routes = []
        for route in all_routes:
            if (route.status == RouteStatus.PENDING and 
                route.departure_time >= today and 
                route.available_seats > 0):
                active_routes.append(route)
        
        return active_routes
    
    def _calculate_match_score(
        self,
        route: Route,
        user_start: str,
        user_end: str,
        user_date: date
    ) -> float:
        score = 0.0
        
        location_match = self._calculate_location_match(
            route.start_location,
            route.end_location,
            user_start,
            user_end,
            route.waypoints
        )
        
        if location_match == 0:
            return 0.0
        
        date_match = self._calculate_date_match(
            route.departure_time,
            user_date
        )
        
        if date_match == 0:
            return 0.0
        
        score = (location_match * 0.6) + (date_match * 0.4)
        
        return score
    
    def _calculate_location_match(
        self,
        route_start: str,
        route_end: str,
        user_start: str,
        user_end: str,
        waypoints: List[str]
    ) -> float:
        all_locations = [route_start] + (waypoints or []) + [route_end]
        
        start_match = self._location_similarity(user_start, all_locations)
        if start_match == 0:
            return 0.0
        
        end_match = self._location_similarity(user_end, all_locations)
        if end_match == 0:
            return 0.0
        
        start_index = self._find_location_index(user_start, all_locations)
        end_index = self._find_location_index(user_end, all_locations)
        
        if start_index >= end_index:
            return 0.0
        
        return (start_match + end_match) / 2
    
    def _location_similarity(self, location: str, location_list: List[str]) -> float:
        location_lower = location.lower()
        
        for loc in location_list:
            loc_lower = loc.lower()
            
            if location_lower == loc_lower:
                return 1.0
            
            if location_lower in loc_lower or loc_lower in location_lower:
                return 0.7
            
            common_chars = set(location_lower) & set(loc_lower)
            if len(common_chars) >= 2:
                return 0.3
        
        return 0.0
    
    def _find_location_index(self, location: str, location_list: List[str]) -> int:
        location_lower = location.lower()
        
        for i, loc in enumerate(location_list):
            if location_lower == loc.lower():
                return i
        
        for i, loc in enumerate(location_list):
            if location_lower in loc.lower() or loc.lower() in location_lower:
                return i
        
        return -1
    
    def _calculate_date_match(
        self,
        route_date: date,
        user_date: date
    ) -> float:
        days_diff = abs((route_date - user_date).days)
        
        if days_diff == 0:
            return 1.0
        elif days_diff == 1:
            return 0.8
        elif days_diff <= 3:
            return 0.5
        elif days_diff <= 7:
            return 0.3
        else:
            return 0.0
    
    def suggest_routes_for_passenger(
        self,
        passenger_id: str,
        limit: int = 5
    ) -> List[Tuple[Route, float]]:
        passenger = self.db.get_user(passenger_id)
        if not passenger:
            return []
        
        bookings = self.db.get_bookings_by_passenger(passenger_id)
        
        recent_routes = []
        for booking in bookings:
            route = self.db.get_route(booking.route_id)
            if route:
                recent_routes.append(route)
        
        if not recent_routes:
            return self.find_matching_routes(
                "北京",
                "上海",
                date.today(),
                limit
            )
        
        all_matches = []
        seen_route_ids = set()
        
        for route in recent_routes[:3]:
            matches = self.find_matching_routes(
                route.start_location,
                route.end_location,
                date.today() + timedelta(days=1),
                limit
            )
            
            for matched_route, score in matches:
                if matched_route.route_id not in seen_route_ids:
                    seen_route_ids.add(matched_route.route_id)
                    all_matches.append((matched_route, score))
        
        all_matches.sort(key=lambda x: x[1], reverse=True)
        
        return all_matches[:limit]
