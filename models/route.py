from datetime import date
from typing import List
from dataclasses import dataclass, field
from enum import Enum


class UserRole(str, Enum):
    PASSENGER = "乘客"
    DRIVER = "车主"


@dataclass
class User:
    user_id: str
    name: str
    phone: str
    role: UserRole
    credit_score: float = 5.0
    vehicles: List[dict] = field(default_factory=list)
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
            "role": self.role.value,
            "credit_score": self.credit_score,
            "vehicles": self.vehicles,
            "created_at": self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(
            user_id=data["user_id"],
            name=data["name"],
            phone=data["phone"],
            role=UserRole(data["role"]),
            credit_score=data.get("credit_score", 5.0),
            vehicles=data.get("vehicles", []),
            created_at=date.fromisoformat(data.get("created_at", date.today().isoformat()))
        )
