from datetime import date
from typing import List, Optional
from dataclasses import dataclass, field
from enum import Enum


class UserRole(str, Enum):
    PASSENGER = "乘客"
    DRIVER = "车主"


class RouteStatus(str, Enum):
    PENDING = "待出发"
    ACTIVE = "进行中"
    COMPLETED = "已完成"
    CANCELLED = "已取消"


class BookingStatus(str, Enum):
    PENDING = "待确认"
    CONFIRMED = "已确认"
    REJECTED = "已拒绝"
    CANCELLED = "已取消"
    NO_SHOW = "爽约"
    COMPLETED = "已完成"


class TripStatus(str, Enum):
    IN_PROGRESS = "进行中"
    COMPLETED = "已完成"
    CANCELLED = "已取消"


@dataclass
class Vehicle:
    vehicle_id: str
    plate_number: str
    brand: str
    model: str
    color: str
    seats: int
    created_at: date = field(default_factory=date.today)
    
    def to_dict(self) -> dict:
        return {
            "vehicle_id": self.vehicle_id,
            "plate_number": self.plate_number,
            "brand": self.brand,
            "model": self.model,
            "color": self.color,
            "seats": self.seats,
            "created_at": self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Vehicle":
        return cls(
            vehicle_id=data["vehicle_id"],
            plate_number=data["plate_number"],
            brand=data["brand"],
            model=data["model"],
            color=data["color"],
            seats=data["seats"],
            created_at=date.fromisoformat(data.get("created_at", date.today().isoformat()))
        )


@dataclass
class User:
    user_id: str
    name: str
    phone: str
    role: UserRole
    id_number: str = ""
    credit_score: float = 5.0
    vehicles: List[Vehicle] = field(default_factory=list)
    created_at: date = field(default_factory=date.today)
    
    def __post_init__(self):
        if isinstance(self.role, str):
            try:
                self.role = UserRole(self.role)
            except ValueError:
                self.role = UserRole.PASSENGER
    
    def update_credit_score(self, rating: int) -> None:
        if 1 <= rating <= 5:
            self.credit_score = (self.credit_score + rating) / 2
            self.credit_score = round(self.credit_score, 1)
    
    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "name": self.name,
            "phone": self.phone,
            "id_number": self.id_number,
            "role": self.role.value,
            "credit_score": self.credit_score,
            "vehicles": [v.to_dict() for v in self.vehicles],
            "created_at": self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "User":
        vehicles = [Vehicle.from_dict(v) for v in data.get("vehicles", [])]
        return cls(
            user_id=data["user_id"],
            name=data["name"],
            phone=data["phone"],
            id_number=data.get("id_number", ""),
            role=UserRole(data["role"]),
            credit_score=data.get("credit_score", 5.0),
            vehicles=vehicles,
            created_at=date.fromisoformat(data.get("created_at", date.today().isoformat()))
        )


@dataclass
class Route:
    route_id: str
    driver_id: str
    vehicle_id: str
    start_location: str
    end_location: str
    departure_time: date
    available_seats: int
    price_per_seat: float
    total_distance: float
    estimated_duration: int
    status: RouteStatus = RouteStatus.PENDING
    waypoints: List[str] = field(default_factory=list)
    description: str = ""
    created_at: date = field(default_factory=date.today)
    
    def __post_init__(self):
        if isinstance(self.status, str):
            try:
                self.status = RouteStatus(self.status)
            except ValueError:
                self.status = RouteStatus.PENDING

    def update_status(self, new_status: RouteStatus) -> None:
        self.status = new_status
    
    def reserve_seat(self, seats: int = 1) -> bool:
        if self.available_seats >= seats:
            self.available_seats -= seats
            return True
        return False
    
    def cancel_reservation(self, seats: int = 1) -> None:
        self.available_seats += seats
    
    def to_dict(self) -> dict:
        return {
            "route_id": self.route_id,
            "driver_id": self.driver_id,
            "vehicle_id": self.vehicle_id,
            "start_location": self.start_location,
            "end_location": self.end_location,
            "departure_time": self.departure_time.isoformat(),
            "available_seats": self.available_seats,
            "price_per_seat": self.price_per_seat,
            "total_distance": self.total_distance,
            "estimated_duration": self.estimated_duration,
            "status": self.status.value,
            "waypoints": self.waypoints,
            "description": self.description,
            "created_at": self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Route":
        return cls(
            route_id=data["route_id"],
            driver_id=data["driver_id"],
            vehicle_id=data["vehicle_id"],
            start_location=data["start_location"],
            end_location=data["end_location"],
            departure_time=date.fromisoformat(data["departure_time"]),
            available_seats=data["available_seats"],
            price_per_seat=data["price_per_seat"],
            total_distance=data["total_distance"],
            estimated_duration=data["estimated_duration"],
            status=RouteStatus(data["status"]),
            waypoints=data.get("waypoints", []),
            description=data.get("description", ""),
            created_at=date.fromisoformat(data.get("created_at", date.today().isoformat()))
        )


@dataclass
class Booking:
    booking_id: str
    passenger_id: str
    route_id: str
    seats: int
    total_amount: float
    status: BookingStatus = BookingStatus.PENDING
    reject_reason: str = ""
    completed_at: Optional[date] = None
    created_at: date = field(default_factory=date.today)
    
    def __post_init__(self):
        if isinstance(self.status, str):
            try:
                self.status = BookingStatus(self.status)
            except ValueError:
                self.status = BookingStatus.PENDING
    
    def to_dict(self) -> dict:
        return {
            "booking_id": self.booking_id,
            "passenger_id": self.passenger_id,
            "route_id": self.route_id,
            "seats": self.seats,
            "total_amount": self.total_amount,
            "status": self.status.value,
            "reject_reason": self.reject_reason,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "created_at": self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Booking":
        completed_at = date.fromisoformat(data["completed_at"]) if data.get("completed_at") else None
        return cls(
            booking_id=data["booking_id"],
            passenger_id=data["passenger_id"],
            route_id=data["route_id"],
            seats=data["seats"],
            total_amount=data["total_amount"],
            status=BookingStatus(data["status"]),
            reject_reason=data.get("reject_reason", ""),
            completed_at=completed_at,
            created_at=date.fromisoformat(data.get("created_at", date.today().isoformat()))
        )


@dataclass
class Trip:
    trip_id: str
    route_id: str
    driver_id: str
    passenger_ids: List[str]
    total_amount: float
    start_time: date
    status: TripStatus = TripStatus.IN_PROGRESS
    actual_distance: float = 0.0
    end_time: Optional[date] = None
    created_at: date = field(default_factory=date.today)
    
    def __post_init__(self):
        if isinstance(self.status, str):
            try:
                self.status = TripStatus(self.status)
            except ValueError:
                self.status = TripStatus.IN_PROGRESS
    
    def to_dict(self) -> dict:
        return {
            "trip_id": self.trip_id,
            "route_id": self.route_id,
            "driver_id": self.driver_id,
            "passenger_ids": self.passenger_ids,
            "total_amount": self.total_amount,
            "start_time": self.start_time.isoformat(),
            "status": self.status.value,
            "actual_distance": self.actual_distance,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "created_at": self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Trip":
        return cls(
            trip_id=data["trip_id"],
            route_id=data["route_id"],
            driver_id=data["driver_id"],
            passenger_ids=data["passenger_ids"],
            total_amount=data["total_amount"],
            start_time=date.fromisoformat(data["start_time"]),
            status=TripStatus(data["status"]),
            actual_distance=data.get("actual_distance", 0.0),
            end_time=date.fromisoformat(data["end_time"]) if data.get("end_time") else None,
            created_at=date.fromisoformat(data.get("created_at", date.today().isoformat()))
        )


@dataclass
class Review:
    review_id: str
    reviewer_id: str
    target_id: str
    trip_id: str
    rating: int
    comment: str
    review_type: str
    created_at: date = field(default_factory=date.today)
    
    def __post_init__(self):
        if not (1 <= self.rating <= 5):
            self.rating = 5
    
    def to_dict(self) -> dict:
        return {
            "review_id": self.review_id,
            "reviewer_id": self.reviewer_id,
            "target_id": self.target_id,
            "trip_id": self.trip_id,
            "rating": self.rating,
            "comment": self.comment,
            "review_type": self.review_type,
            "created_at": self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Review":
        return cls(
            review_id=data["review_id"],
            reviewer_id=data["reviewer_id"],
            target_id=data["target_id"],
            trip_id=data["trip_id"],
            rating=data["rating"],
            comment=data["comment"],
            review_type=data["review_type"],
            created_at=date.fromisoformat(data.get("created_at", date.today().isoformat()))
        )
