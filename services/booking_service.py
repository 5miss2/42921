from typing import List, Optional
from datetime import date

from database import Database
from models import Booking, BookingStatus, Route, RouteStatus, Trip, TripStatus
from utils.helpers import generate_id


class BookingService:
    def __init__(self, db: Database):
        self.db = db
    
    def check_no_show_bookings(self, passenger_id: str) -> List[Booking]:
        """检查乘客是否有未履约的预约记录"""
        return self.db.get_no_show_bookings_by_passenger(passenger_id)
    
    def check_active_bookings(self, passenger_id: str) -> List[Booking]:
        """检查乘客是否有正在进行的预约"""
        return self.db.get_active_bookings_by_passenger(passenger_id)
    
    def create_booking(
        self,
        passenger_id: str,
        route_id: str,
        seats: int = 1
    ) -> Optional[Booking]:
        # 检查未履约记录
        no_show_bookings = self.check_no_show_bookings(passenger_id)
        if no_show_bookings:
            raise ValueError(f"您有 {len(no_show_bookings)} 条未履约记录，无法预约新的行程")
        
        # 检查是否有冲突的活跃预约
        active_bookings = self.check_active_bookings(passenger_id)
        route = self.db.get_route(route_id)
        
        if not route or route.available_seats < seats or route.status != RouteStatus.PENDING:
            return None
        
        # 检查时间冲突
        for booking in active_bookings:
            booked_route = self.db.get_route(booking.route_id)
            if booked_route and booked_route.departure_time == route.departure_time:
                raise ValueError(f"您已有同一时间的预约: {booked_route.start_location} -> {booked_route.end_location}")
        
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
    
    def mark_as_completed(self, booking_id: str) -> bool:
        """将预约标记为已完成"""
        from datetime import date
        booking = self.get_booking(booking_id)
        if not booking or booking.status != BookingStatus.CONFIRMED:
            return False
        
        booking.status = BookingStatus.COMPLETED
        booking.completed_at = date.today()
        return self.db.update_booking(booking)
    
    def mark_as_no_show(self, booking_id: str, reason: str = "乘客未按时上车") -> bool:
        """将预约标记为爽约"""
        from datetime import date
        booking = self.get_booking(booking_id)
        if not booking or booking.status != BookingStatus.CONFIRMED:
            return False
        
        booking.status = BookingStatus.NO_SHOW
        booking.reject_reason = reason
        booking.completed_at = date.today()
        return self.db.update_booking(booking)
    
    def get_bookings_status_summary(self, passenger_id: str) -> dict:
        """获取乘客预约状态统计"""
        bookings = self.get_bookings_by_passenger(passenger_id)
        status_count = {
            'pending': 0,
            'confirmed': 0,
            'completed': 0,
            'no_show': 0,
            'rejected': 0,
            'cancelled': 0,
            'total': len(bookings)
        }
        
        for booking in bookings:
            if booking.status == BookingStatus.PENDING:
                status_count['pending'] += 1
            elif booking.status == BookingStatus.CONFIRMED:
                status_count['confirmed'] += 1
            elif booking.status == BookingStatus.COMPLETED:
                status_count['completed'] += 1
            elif booking.status == BookingStatus.NO_SHOW:
                status_count['no_show'] += 1
            elif booking.status == BookingStatus.REJECTED:
                status_count['rejected'] += 1
            elif booking.status == BookingStatus.CANCELLED:
                status_count['cancelled'] += 1
        
        return status_count
