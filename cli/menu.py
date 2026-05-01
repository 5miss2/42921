import sys
import os
from typing import Optional
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


from database import Database
from services import (
    UserService, RouteService, BookingService, 
    TripService, ReviewService, MatchingService
)
from models import UserRole, User, Vehicle
from utils.helpers import generate_id


class CarpoolCLI:
    def __init__(self):
        self.db = Database()
        self.user_service = UserService(self.db)
        self.route_service = RouteService(self.db)
        self.booking_service = BookingService(self.db)
        self.trip_service = TripService(self.db)
        self.review_service = ReviewService(self.db)
        self.matching_service = MatchingService(self.db)
        
        self.current_user: Optional[User] = None
    
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self, title: str):
        print("=" * 60)
        print(f"{' ' * 20}{title}")
        print("=" * 60)
        print()
    
    def print_menu(self, options: list):
        for i, option in enumerate(options, 1):
            print(f"  {i}. {option}")
        print(f"  0. 返回/退出")
        print()
    
    def get_input(self, prompt: str, required: bool = True) -> str:
        while True:
            value = input(prompt).strip()
            if not required and not value:
                return value
            if value:
                return value
            print("输入不能为空，请重新输入。")
    
    def get_number(self, prompt: str, min_value: float = 0, max_value: float = None) -> float:
        while True:
            try:
                value = float(input(prompt))
                if value < min_value:
                    print(f"数值不能小于 {min_value}")
                    continue
                if max_value is not None and value > max_value:
                    print(f"数值不能大于 {max_value}")
                    continue
                return value
            except ValueError:
                print("请输入有效的数字。")
    
    def get_date(self, prompt: str) -> date:
        while True:
            date_str = self.get_input(prompt)
            try:
                year, month, day = map(int, date_str.split('-'))
                return date(year, month, day)
            except ValueError:
                print("日期格式错误，请使用 YYYY-MM-DD 格式。")
    
    def login_menu(self):
        while True:
            self.clear_screen()
            self.print_header("顺风车拼车系统")
            if self.current_user:
                print(f"当前用户: {self.current_user.name} ({self.current_user.role.value})")
            print()
            self.print_menu(["用户登录", "用户注册"])
            
            choice = self.get_input("请选择操作: ")
            
            if choice == "0":
                print("感谢使用，再见！")
                sys.exit(0)
            elif choice == "1":
                self.login()
            elif choice == "2":
                self.register()
            else:
                input("无效选择，请按回车继续...")
    
    def login(self):
        self.clear_screen()
        self.print_header("用户登录")
        
        phone = self.get_input("请输入手机号: ")
        user = self.user_service.get_user_by_phone(phone)
        
        if user:
            self.current_user = user
            print(f"登录成功！欢迎回来，{user.name}")
            input("按回车继续...")
            self.main_menu()
        else:
            print("未找到该用户，请先注册。")
            input("按回车继续...")
    
    def register(self):
        self.clear_screen()
        self.print_header("用户注册")
        
        name = self.get_input("请输入姓名: ")
        phone = self.get_input("请输入手机号: ")
        id_number = self.get_input("请输入身份证号(可选，直接回车跳过): ", required=False)
        
        existing = self.user_service.get_user_by_phone(phone)
        if existing:
            print("该手机号已被注册，请直接登录。")
            input("按回车继续...")
            return
        
        if id_number:
            existing_id = self.user_service.get_user_by_id_number(id_number)
            if existing_id:
                print("该身份证号已被注册，请使用其他身份证号或直接登录。")
                input("按回车继续...")
                return
        
        print("\n请选择用户角色:")
        print("  1. 乘客")
        print("  2. 车主")
        
        role_choice = self.get_input("请选择: ")
        role = UserRole.DRIVER if role_choice == "2" else UserRole.PASSENGER
        
        user = self.user_service.register_user(name, phone, id_number, role)
        print(f"注册成功！您的用户ID: {user.user_id}")
        self.current_user = user
        input("按回车继续...")
        self.main_menu()
    
    def main_menu(self):
        while True:
            self.clear_screen()
            self.print_header("顺风车拼车系统 - 主菜单")
            print(f"当前用户: {self.current_user.name} ({self.current_user.role.value})")
            print(f"信用评分: {self.current_user.credit_score}/5.0")
            print()
            
            if self.current_user.role == UserRole.DRIVER:
                self.print_menu([
                    "发布路线",
                    "查看我的路线",
                    "管理预约请求",
                    "查看我的行程",
                    "车辆管理",
                    "信用评价"
                ])
            else:
                self.print_menu([
                    "搜索并预约路线",
                    "查看我的预约",
                    "查看我的行程",
                    "信用评价"
                ])
            
            choice = self.get_input("请选择操作: ")
            
            if choice == "0":
                self.current_user = None
                break
            elif self.current_user.role == UserRole.DRIVER:
                if choice == "1":
                    self.driver_publish_route()
                elif choice == "2":
                    self.driver_view_routes()
                elif choice == "3":
                    self.driver_manage_bookings()
                elif choice == "4":
                    self.view_my_trips()
                elif choice == "5":
                    self.driver_vehicle_management()
                elif choice == "6":
                    self.view_reviews()
                else:
                    input("无效选择，请按回车继续...")
            else:
                if choice == "1":
                    self.passenger_search_route()
                elif choice == "2":
                    self.passenger_view_bookings()
                elif choice == "3":
                    self.view_my_trips()
                elif choice == "4":
                    self.view_reviews()
                else:
                    input("无效选择，请按回车继续...")
    
    def driver_publish_route(self):
        self.clear_screen()
        self.print_header("发布路线")
        
        if not self.current_user.vehicles:
            print("您还没有添加车辆，请先添加车辆。")
            input("按回车继续...")
            return
        
        print("\n选择使用的车辆:")
        for i, vehicle_data in enumerate(self.current_user.vehicles, 1):
            vehicle = Vehicle.from_dict(vehicle_data) if isinstance(vehicle_data, dict) else vehicle_data
            print(f"  {i}. {vehicle.plate_number} - {vehicle.brand} {vehicle.model} ({vehicle.seats}座)")
        
        vehicle_idx = int(self.get_number("请选择车辆: ", min_value=1, max_value=len(self.current_user.vehicles)))
        vehicle_data = self.current_user.vehicles[vehicle_idx - 1]
        vehicle = Vehicle.from_dict(vehicle_data) if isinstance(vehicle_data, dict) else vehicle_data
        
        start_location = self.get_input("出发地: ")
        end_location = self.get_input("目的地: ")
        departure_date = self.get_date("出发日期 (YYYY-MM-DD): ")
        
        waypoints_input = self.get_input("途经点 (用逗号分隔，可选): ", required=False)
        waypoints = [w.strip() for w in waypoints_input.split(",")] if waypoints_input else []
        
        available_seats = int(self.get_number("可用座位数: ", min_value=1, max_value=vehicle.seats))
        price_per_seat = self.get_number("单价 (元/座): ", min_value=0)
        total_distance = self.get_number("总距离 (公里): ", min_value=0)
        estimated_duration = int(self.get_number("预计时长 (分钟): ", min_value=0))
        
        description = self.get_input("路线描述 (可选): ", required=False)
        
        route = self.route_service.publish_route(
            driver_id=self.current_user.user_id,
            vehicle_id=vehicle.vehicle_id,
            start_location=start_location,
            end_location=end_location,
            departure_time=departure_date,
            available_seats=available_seats,
            price_per_seat=price_per_seat,
            total_distance=total_distance,
            estimated_duration=estimated_duration,
            waypoints=waypoints,
            description=description
        )
        
        print(f"\n路线发布成功！路线ID: {route.route_id}")
        input("按回车继续...")
    
    def driver_view_routes(self):
        self.clear_screen()
        self.print_header("我的路线")
        
        routes = self.route_service.get_routes_by_driver(self.current_user.user_id)
        
        if not routes:
            print("您还没有发布任何路线。")
            input("按回车继续...")
            return
        
        for i, route in enumerate(routes, 1):
            print(f"\n路线 {i}:")
            print(f"  路线ID: {route.route_id}")
            print(f"  路线: {route.start_location} → {route.end_location}")
            print(f"  出发日期: {route.departure_time}")
            print(f"  可用座位: {route.available_seats}")
            print(f"  单价: {route.price_per_seat}元/座")
            print(f"  状态: {route.status.value}")
        
        input("\n按回车继续...")
    
    def driver_manage_bookings(self):
        while True:
            self.clear_screen()
            self.print_header("管理预约")
            
            # 获取所有预约
            all_bookings = []
            routes = self.route_service.get_routes_by_driver(self.current_user.user_id)
            for route in routes:
                bookings = self.booking_service.get_bookings_by_route(route.route_id)
                all_bookings.extend(bookings)
            
            if not all_bookings:
                print("暂无预约记录。")
                input("按回车继续...")
                return
            
            # 显示所有预约
            print(f"\n共有 {len(all_bookings)} 条预约记录:\n")
            for i, booking in enumerate(all_bookings, 1):
                passenger = self.user_service.get_user(booking.passenger_id)
                route = self.route_service.get_route(booking.route_id)
                status_text = f"[{booking.status.value}]"
                print(f"\n预约 {i} {status_text}:")
                print(f"  预约ID: {booking.booking_id}")
                print(f"  乘客: {passenger.name if passenger else '未知'}")
                print(f"  路线: {route.start_location if route else '未知'} → {route.end_location if route else '未知'}")
                print(f"  预约座位: {booking.seats}")
                print(f"  总金额: {booking.total_amount}元")
            
            booking_idx = int(self.get_number("\n请选择要处理的预约 (输入0返回): ", min_value=0, max_value=len(all_bookings)))
            
            if booking_idx == 0:
                break
            
            booking = all_bookings[booking_idx - 1]
            
            # 根据预约状态显示不同的操作选项
            print(f"\n当前预约状态: {booking.status.value}")
            
            if booking.status == BookingStatus.PENDING:
                print("\n  1. 确认预约")
                print("  2. 拒绝预约")
                action = self.get_input("请选择操作: ")
                
                if action == "1":
                    if self.booking_service.confirm_booking(booking.booking_id):
                        print("预约已确认！")
                    else:
                        print("确认失败，座位可能不足。")
                elif action == "2":
                    reason = self.get_input("拒绝原因: ")
                    if self.booking_service.reject_booking(booking.booking_id, reason):
                        print("预约已拒绝。")
            
            elif booking.status == BookingStatus.CONFIRMED:
                print("\n  1. 标记为完成(乘客已上车)")
                print("  2. 标记为爽约(乘客未上车)")
                action = self.get_input("请选择操作: ")
                
                if action == "1":
                    if self.booking_service.mark_as_completed(booking.booking_id):
                        print("预约已标记为完成！")
                elif action == "2":
                    reason = self.get_input("爽约原因(默认:乘客未按时上车): ", required=False)
                    if not reason:
                        reason = "乘客未按时上车"
                    if self.booking_service.mark_as_no_show(booking.booking_id, reason):
                        print("预约已标记为爽约！")
            
            else:
                print(f"该预约状态为{booking.status.value}，无需处理")
            
            input("\n按回车继续...")
    
    def driver_vehicle_management(self):
        while True:
            self.clear_screen()
            self.print_header("车辆管理")
            
            if self.current_user.vehicles:
                print("\n我的车辆:")
                for i, vehicle_data in enumerate(self.current_user.vehicles, 1):
                    vehicle = Vehicle.from_dict(vehicle_data) if isinstance(vehicle_data, dict) else vehicle_data
                    print(f"\n车辆 {i}:")
                    print(f"  车牌: {vehicle.plate_number}")
                    print(f"  车型: {vehicle.brand} {vehicle.model}")
                    print(f"  颜色: {vehicle.color}")
                    print(f"  座位数: {vehicle.seats}座")
            else:
                print("\n您还没有添加车辆。")
            
            print()
            self.print_menu(["添加车辆"])
            choice = self.get_input("请选择操作: ")
            
            if choice == "0":
                break
            elif choice == "1":
                self.add_vehicle()
            else:
                input("无效选择，请按回车继续...")
    
    def add_vehicle(self):
        self.clear_screen()
        self.print_header("添加车辆")
        
        plate_number = self.get_input("车牌号: ")
        brand = self.get_input("品牌: ")
        model = self.get_input("型号: ")
        color = self.get_input("颜色: ")
        seats = int(self.get_number("座位数: ", min_value=2, max_value=10))
        
        vehicle = Vehicle(
            vehicle_id=generate_id("VHC"),
            plate_number=plate_number,
            brand=brand,
            model=model,
            color=color,
            seats=seats
        )
        
        if self.user_service.add_vehicle(self.current_user.user_id, vehicle):
            self.current_user = self.user_service.get_user(self.current_user.user_id)
            print("车辆添加成功！")
        else:
            print("添加失败。")
        
        input("按回车继续...")
    
    def passenger_search_route(self):
        self.clear_screen()
        self.print_header("搜索路线")
        
        # 检查未履约记录
        no_show_bookings = self.booking_service.check_no_show_bookings(self.current_user.user_id)
        if no_show_bookings:
            print(f"⚠️  警告: 您有 {len(no_show_bookings)} 条未履约记录")
            print("未履约记录可能会影响您的预约权限和信用评分\n")
            for i, booking in enumerate(no_show_bookings, 1):
                route = self.route_service.get_route(booking.route_id)
                print(f"{i}. {route.start_location if route else '未知'} → {route.end_location if route else '未知'} ({booking.completed_at})")
            print()
        
        start_location = self.get_input("出发地: ")
        end_location = self.get_input("目的地: ")
        departure_date = self.get_date("出发日期 (YYYY-MM-DD): ")
        
        routes = self.matching_service.find_matching_routes(
            start_location, end_location, departure_date
        )
        
        if not routes:
            print("未找到匹配的路线。")
            input("按回车继续...")
            return
        
        print(f"\n找到 {len(routes)} 条匹配路线:")
        for i, (route, match_score) in enumerate(routes, 1):
            driver = self.user_service.get_user(route.driver_id)
            print(f"\n路线 {i}:")
            print(f"  路线ID: {route.route_id}")
            print(f"  车主: {driver.name if driver else '未知'}")
            print(f"  路线: {route.start_location} → {route.end_location}")
            print(f"  出发日期: {route.departure_time}")
            print(f"  可用座位: {route.available_seats}")
            print(f"  单价: {route.price_per_seat}元/座")
            print(f"  匹配度: {match_score:.0%}")
        
        route_idx = int(self.get_number("\n请选择要预约的路线 (输入0返回): ", min_value=0, max_value=len(routes)))
        
        if route_idx == 0:
            return
        
        selected_route = routes[route_idx - 1][0]
        seats = int(self.get_number("预约座位数: ", min_value=1, max_value=selected_route.available_seats))
        
        try:
            booking = self.booking_service.create_booking(
                passenger_id=self.current_user.user_id,
                route_id=selected_route.route_id,
                seats=seats
            )
            
            if booking:
                print(f"\n预约成功！预约ID: {booking.booking_id}")
                print(f"总金额: {booking.total_amount}元")
                print(f"状态: {booking.status.value}")
            else:
                print("预约失败。")
        except ValueError as e:
            print(f"\n预约失败: {e}")
        
        input("按回车继续...")
    
    def passenger_view_bookings(self):
        self.clear_screen()
        self.print_header("我的预约")
        
        # 显示统计信息
        stats = self.booking_service.get_bookings_status_summary(self.current_user.user_id)
        print(f"预约统计: 待确认 {stats['pending']} | 已确认 {stats['confirmed']} | 已完成 {stats['completed']} | 爽约 {stats['no_show']}\n")
        
        bookings = self.booking_service.get_bookings_by_passenger(self.current_user.user_id)
        
        if not bookings:
            print("您还没有任何预约记录。")
            input("按回车继续...")
            return
        
        for i, booking in enumerate(bookings, 1):
            route = self.route_service.get_route(booking.route_id)
            print(f"\n预约 {i}:")
            print(f"  预约ID: {booking.booking_id}")
            print(f"  路线: {route.start_location if route else '未知'} → {route.end_location if route else '未知'}")
            if route:
                print(f"  出发日期: {route.departure_time}")
            print(f"  预约座位: {booking.seats}")
            print(f"  总金额: {booking.total_amount}元")
            print(f"  状态: {booking.status.value}")
            if booking.reject_reason:
                print(f"  备注: {booking.reject_reason}")
            if booking.completed_at:
                print(f"  完成日期: {booking.completed_at}")
        
        input("\n按回车继续...")
    
    def view_my_trips(self):
        self.clear_screen()
        self.print_header("我的行程")
        
        if self.current_user.role == UserRole.DRIVER:
            trips = self.trip_service.get_trips_by_driver(self.current_user.user_id)
        else:
            trips = self.trip_service.get_trips_by_passenger(self.current_user.user_id)
        
        if not trips:
            print("您还没有任何行程记录。")
            input("按回车继续...")
            return
        
        for i, trip in enumerate(trips, 1):
            route = self.route_service.get_route(trip.route_id)
            print(f"\n行程 {i}:")
            print(f"  行程ID: {trip.trip_id}")
            print(f"  路线: {route.start_location if route else '未知'} → {route.end_location if route else '未知'}")
            print(f"  出发日期: {trip.start_time}")
            print(f"  乘客数: {len(trip.passenger_ids)}")
            print(f"  总金额: {trip.total_amount}元")
            print(f"  状态: {trip.status.value}")
        
        input("\n按回车继续...")
    
    def view_reviews(self):
        self.clear_screen()
        self.print_header("信用评价")
        
        reviews = self.review_service.get_reviews_by_target(self.current_user.user_id)
        
        if reviews:
            print(f"\n收到的评价 ({len(reviews)} 条):")
            for i, review in enumerate(reviews, 1):
                reviewer = self.user_service.get_user(review.reviewer_id)
                print(f"\n评价 {i}:")
                print(f"  评价者: {reviewer.name if reviewer else '未知'}")
                print(f"  评分: {'★' * review.rating}{'☆' * (5 - review.rating)}")
                print(f"  评论: {review.comment}")
                print(f"  时间: {review.created_at}")
        else:
            print("\n暂无收到的评价。")
        
        print()
        input("按回车继续...")
    
    def run(self):
        while True:
            try:
                self.login_menu()
            except KeyboardInterrupt:
                print("\n\n感谢使用，再见！")
                sys.exit(0)


if __name__ == "__main__":
    cli = CarpoolCLI()
    cli.run()
