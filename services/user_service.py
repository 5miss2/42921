from typing import List, Optional
from datetime import date

from database import Database
from models import User, UserRole, Vehicle, Route
from utils.helpers import generate_id


class UserService:
    def __init__(self, db: Database):
        self.db = db
    
    def register_user(self, name: str, phone: str, id_number: str = "", role: UserRole = UserRole.PASSENGER) -> User:
        # 检查手机号唯一性
        if self.get_user_by_phone(phone):
            raise ValueError(f"手机号 {phone} 已被注册")
        
        # 检查身份证号唯一性
        if id_number and self.get_user_by_id_number(id_number):
            raise ValueError(f"身份证号 {id_number} 已被注册")
        
        user_id = generate_id("USR")
        user = User(
            user_id=user_id,
            name=name,
            phone=phone,
            id_number=id_number,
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
    
    def get_user_by_id_number(self, id_number: str) -> Optional[User]:
        if not id_number:
            return None
        return self.db.get_user_by_id_number(id_number)
    
    def verify_user_identity(self, phone: str = "", id_number: str = "") -> Optional[User]:
        """通过手机号或身份证号验证用户身份"""
        if phone:
            user = self.get_user_by_phone(phone)
            if user:
                return user
        if id_number:
            user = self.get_user_by_id_number(id_number)
            if user:
                return user
        return None
