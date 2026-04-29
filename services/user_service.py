from typing import List, Optional
from datetime import date

from database import Database
from models import User, UserRole, Vehicle, Route
from utils.helpers import generate_id


class UserService:
    def __init__(self, db: Database):
        self.db = db
    
    def register_user(self, name: str, phone: str, role: UserRole = UserRole.PASSENGER) -> User:
        user_id = generate_id("USR")
        user = User(
            user_id=user_id,
            name=name,
            phone=phone,
            role=role
        )
        self.db.save_user(user)
        return user
    
    def get_user(self, user_id: str) -> Optional[User]:
        return self.db.get_user(user_id)
    
    def get_all_users(self) -> List[User]:
        return self.db.get_all_users()
    
    def update_user(self, user: User) -> bool:
        return self.db.update_user(user)
    
    def add_vehicle(self, user_id: str, vehicle: Vehicle) -> bool:
        user = self.get_user(user_id)
        if user and user.role == UserRole.DRIVER:
            user.vehicles.append(vehicle)
            return self.db.update_user(user)
        return False
    
    def get_user_by_phone(self, phone: str) -> Optional[User]:
        return self.db.get_user_by_phone(phone)
