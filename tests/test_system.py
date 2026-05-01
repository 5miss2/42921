import unittest
import os
import shutil
from datetime import date, timedelta

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Database
from models import User, UserRole, Vehicle, Route, RouteStatus, Booking, BookingStatus, Trip, TripStatus, Review
from services import (
    UserService, RouteService, BookingService, 
    TripService, ReviewService, MatchingService
)
from utils.helpers import generate_id
from utils.calculator import calculate_distance, calculate_fare, split_cost


TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), "test_data")


class TestDatabase(unittest.TestCase):
    def setUp(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
        os.makedirs(TEST_DATA_DIR)
        
        original_data_dir = os.environ.get('DATA_DIR')
        os.environ['DATA_DIR'] = TEST_DATA_DIR
        
        self.db = Database()
        self.db.data_dir = TEST_DATA_DIR
        self.db.users_file = os.path.join(TEST_DATA_DIR, "users.json")
        self.db.routes_file = os.path.join(TEST_DATA_DIR, "routes.json")
        self.db.bookings_file = os.path.join(TEST_DATA_DIR, "bookings.json")
        self.db.trips_file = os.path.join(TEST_DATA_DIR, "trips.json")
        self.db.reviews_file = os.path.join(TEST_DATA_DIR, "reviews.json")
        self.db._init_files()
    
    def tearDown(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
    
    def test_save_and_get_user(self):
        user = User(
            user_id=generate_id("USR"),
            name="测试用户",
            phone="13800138000",
            role=UserRole.PASSENGER
        )
        
        self.assertTrue(self.db.save_user(user))
        
        retrieved = self.db.get_user(user.user_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "测试用户")
        self.assertEqual(retrieved.phone, "13800138000")
    
    def test_get_all_users(self):
        for i in range(3):
            user = User(
                user_id=generate_id("USR"),
                name=f"用户{i+1}",
                phone=f"1380000000{i+1}",
                role=UserRole.PASSENGER
            )
            self.db.save_user(user)
        
        users = self.db.get_all_users()
        self.assertEqual(len(users), 3)
    
    def test_update_user(self):
        user = User(
            user_id=generate_id("USR"),
            name="旧名字",
            phone="13800138000",
            role=UserRole.PASSENGER
        )
        self.db.save_user(user)
        
        user.name = "新名字"
        self.assertTrue(self.db.update_user(user))
        
        retrieved = self.db.get_user(user.user_id)
        self.assertEqual(retrieved.name, "新名字")
    
    def test_save_and_get_user_with_id_number(self):
        user = User(
            user_id=generate_id("USR"),
            name="测试用户",
            phone="13800138000",
            id_number="110101199001011234",
            role=UserRole.PASSENGER
        )
        
        self.assertTrue(self.db.save_user(user))
        
        retrieved = self.db.get_user_by_id_number("110101199001011234")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "测试用户")
        self.assertEqual(retrieved.id_number, "110101199001011234")
    
    def test_save_and_get_route(self):
        route = Route(
            route_id=generate_id("ROU"),
            driver_id="DRV001",
            vehicle_id="VHC001",
            start_location="北京",
            end_location="天津",
            departure_time=date.today() + timedelta(days=1),
            available_seats=3,
            price_per_seat=50.0,
            total_distance=120.0,
            estimated_duration=90
        )
        
        self.assertTrue(self.db.save_route(route))
        
        retrieved = self.db.get_route(route.route_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.start_location, "北京")
        self.assertEqual(retrieved.end_location, "天津")


class TestUserService(unittest.TestCase):
    def setUp(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
        os.makedirs(TEST_DATA_DIR)
        
        self.db = Database()
        self.db.data_dir = TEST_DATA_DIR
        self.db.users_file = os.path.join(TEST_DATA_DIR, "users.json")
        self.db.routes_file = os.path.join(TEST_DATA_DIR, "routes.json")
        self.db.bookings_file = os.path.join(TEST_DATA_DIR, "bookings.json")
        self.db.trips_file = os.path.join(TEST_DATA_DIR, "trips.json")
        self.db.reviews_file = os.path.join(TEST_DATA_DIR, "reviews.json")
        self.db._init_files()
        
        self.user_service = UserService(self.db)
    
    def tearDown(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
    
    def test_register_user(self):
        user = self.user_service.register_user("张三", "13900139000", id_number="", role=UserRole.DRIVER)
        
        self.assertIsNotNone(user)
        self.assertTrue(user.user_id.startswith("USR"))
        self.assertEqual(user.name, "张三")
        self.assertEqual(user.role, UserRole.DRIVER)
        self.assertEqual(user.credit_score, 5.0)
    
    def test_register_user_with_id_number(self):
        user = self.user_service.register_user("张三", "13900139000", id_number="110101199001011234", role=UserRole.PASSENGER)
        
        self.assertIsNotNone(user)
        self.assertEqual(user.id_number, "110101199001011234")
        
        # 测试身份证号唯一性检查
        with self.assertRaises(ValueError):
            self.user_service.register_user("李四", "13800138000", id_number="110101199001011234", role=UserRole.PASSENGER)
    
    def test_register_user_with_duplicate_phone(self):
        self.user_service.register_user("张三", "13900139000", id_number="", role=UserRole.PASSENGER)
        
        with self.assertRaises(ValueError):
            self.user_service.register_user("李四", "13900139000", id_number="", role=UserRole.PASSENGER)
    
    def test_get_user_by_phone(self):
        self.user_service.register_user("李四", "13700137000", id_number="", role=UserRole.PASSENGER)
        
        user = self.user_service.get_user_by_phone("13700137000")
        self.assertIsNotNone(user)
        self.assertEqual(user.name, "李四")
    
    def test_get_user_by_id_number(self):
        self.user_service.register_user("李四", "13700137000", id_number="110101199001015678", role=UserRole.PASSENGER)
        
        user = self.user_service.get_user_by_id_number("110101199001015678")
        self.assertIsNotNone(user)
        self.assertEqual(user.name, "李四")
    
    def test_verify_user_identity(self):
        user = self.user_service.register_user("张三", "13900139000", id_number="110101199001011234", role=UserRole.PASSENGER)
        
        # 通过手机号验证
        found_by_phone = self.user_service.verify_user_identity(phone="13900139000")
        self.assertEqual(found_by_phone.user_id, user.user_id)
        
        # 通过身份证号验证
        found_by_id = self.user_service.verify_user_identity(id_number="110101199001011234")
        self.assertEqual(found_by_id.user_id, user.user_id)
    
    def test_add_vehicle(self):
        driver = self.user_service.register_user("王车主", "13600136000", id_number="", role=UserRole.DRIVER)
        
        vehicle = Vehicle(
            vehicle_id=generate_id("VHC"),
            plate_number="京A12345",
            brand="丰田",
            model="凯美瑞",
            color="黑色",
            seats=5
        )
        
        self.assertTrue(self.user_service.add_vehicle(driver.user_id, vehicle))
        
        updated_driver = self.user_service.get_user(driver.user_id)
        self.assertEqual(len(updated_driver.vehicles), 1)
        self.assertEqual(updated_driver.vehicles[0].plate_number, "京A12345")


class TestRouteService(unittest.TestCase):
    def setUp(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
        os.makedirs(TEST_DATA_DIR)
        
        self.db = Database()
        self.db.data_dir = TEST_DATA_DIR
        self.db.users_file = os.path.join(TEST_DATA_DIR, "users.json")
        self.db.routes_file = os.path.join(TEST_DATA_DIR, "routes.json")
        self.db.bookings_file = os.path.join(TEST_DATA_DIR, "bookings.json")
        self.db.trips_file = os.path.join(TEST_DATA_DIR, "trips.json")
        self.db.reviews_file = os.path.join(TEST_DATA_DIR, "reviews.json")
        self.db._init_files()
        
        self.user_service = UserService(self.db)
        self.route_service = RouteService(self.db)
        
        self.driver = self.user_service.register_user("测试车主", "13500135000", id_number="", role=UserRole.DRIVER)
        self.vehicle = Vehicle(
            vehicle_id=generate_id("VHC"),
            plate_number="京B67890",
            brand="大众",
            model="迈腾",
            color="白色",
            seats=5
        )
        self.user_service.add_vehicle(self.driver.user_id, self.vehicle)
    
    def tearDown(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
    
    def test_publish_route(self):
        departure_date = date.today() + timedelta(days=2)
        
        route = self.route_service.publish_route(
            driver_id=self.driver.user_id,
            vehicle_id=self.vehicle.vehicle_id,
            start_location="上海",
            end_location="杭州",
            departure_time=departure_date,
            available_seats=3,
            price_per_seat=80.0,
            total_distance=180.0,
            estimated_duration=120
        )
        
        self.assertIsNotNone(route)
        self.assertTrue(route.route_id.startswith("ROU"))
        self.assertEqual(route.status, RouteStatus.PENDING)
        self.assertEqual(route.available_seats, 3)
    
    def test_get_routes_by_driver(self):
        departure_date = date.today() + timedelta(days=3)
        
        for i in range(2):
            self.route_service.publish_route(
                driver_id=self.driver.user_id,
                vehicle_id=self.vehicle.vehicle_id,
                start_location=f"城市{i+1}A",
                end_location=f"城市{i+1}B",
                departure_time=departure_date,
                available_seats=3,
                price_per_seat=50.0,
                total_distance=100.0,
                estimated_duration=60
            )
        
        routes = self.route_service.get_routes_by_driver(self.driver.user_id)
        self.assertEqual(len(routes), 2)
    
    def test_update_route_status(self):
        departure_date = date.today() + timedelta(days=1)
        
        route = self.route_service.publish_route(
            driver_id=self.driver.user_id,
            vehicle_id=self.vehicle.vehicle_id,
            start_location="广州",
            end_location="深圳",
            departure_time=departure_date,
            available_seats=3,
            price_per_seat=60.0,
            total_distance=140.0,
            estimated_duration=90
        )
        
        self.assertTrue(self.route_service.update_route_status(route.route_id, RouteStatus.ACTIVE))
        
        updated_route = self.route_service.get_route(route.route_id)
        self.assertEqual(updated_route.status, RouteStatus.ACTIVE)


class TestBookingService(unittest.TestCase):
    def setUp(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
        os.makedirs(TEST_DATA_DIR)
        
        self.db = Database()
        self.db.data_dir = TEST_DATA_DIR
        self.db.users_file = os.path.join(TEST_DATA_DIR, "users.json")
        self.db.routes_file = os.path.join(TEST_DATA_DIR, "routes.json")
        self.db.bookings_file = os.path.join(TEST_DATA_DIR, "bookings.json")
        self.db.trips_file = os.path.join(TEST_DATA_DIR, "trips.json")
        self.db.reviews_file = os.path.join(TEST_DATA_DIR, "reviews.json")
        self.db._init_files()
        
        self.user_service = UserService(self.db)
        self.route_service = RouteService(self.db)
        self.booking_service = BookingService(self.db)
        
        self.driver = self.user_service.register_user("测试车主", "13400134000", id_number="", role=UserRole.DRIVER)
        self.passenger = self.user_service.register_user("测试乘客", "13300133000", id_number="", role=UserRole.PASSENGER)
        
        self.vehicle = Vehicle(
            vehicle_id=generate_id("VHC"),
            plate_number="京C11111",
            brand="本田",
            model="雅阁",
            color="银色",
            seats=5
        )
        self.user_service.add_vehicle(self.driver.user_id, self.vehicle)
        
        departure_date = date.today() + timedelta(days=3)
        self.route = self.route_service.publish_route(
            driver_id=self.driver.user_id,
            vehicle_id=self.vehicle.vehicle_id,
            start_location="成都",
            end_location="重庆",
            departure_time=departure_date,
            available_seats=3,
            price_per_seat=70.0,
            total_distance=300.0,
            estimated_duration=180
        )
    
    def tearDown(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
    
    def test_create_booking(self):
        booking = self.booking_service.create_booking(
            passenger_id=self.passenger.user_id,
            route_id=self.route.route_id,
            seats=2
        )
        
        self.assertIsNotNone(booking)
        self.assertTrue(booking.booking_id.startswith("BOK"))
        self.assertEqual(booking.status, BookingStatus.PENDING)
        self.assertEqual(booking.total_amount, 140.0)
    
    def test_confirm_booking(self):
        booking = self.booking_service.create_booking(
            passenger_id=self.passenger.user_id,
            route_id=self.route.route_id,
            seats=2
        )
        
        self.assertTrue(self.booking_service.confirm_booking(booking.booking_id))
        
        updated_booking = self.booking_service.get_booking(booking.booking_id)
        self.assertEqual(updated_booking.status, BookingStatus.CONFIRMED)
        
        updated_route = self.route_service.get_route(self.route.route_id)
        self.assertEqual(updated_route.available_seats, 1)
    
    def test_reject_booking(self):
        booking = self.booking_service.create_booking(
            passenger_id=self.passenger.user_id,
            route_id=self.route.route_id,
            seats=1
        )
        
        self.assertTrue(self.booking_service.reject_booking(booking.booking_id, "座位已满"))
        
        updated_booking = self.booking_service.get_booking(booking.booking_id)
        self.assertEqual(updated_booking.status, BookingStatus.REJECTED)
        self.assertEqual(updated_booking.reject_reason, "座位已满")
    
    def test_mark_booking_completed(self):
        booking = self.booking_service.create_booking(
            passenger_id=self.passenger.user_id,
            route_id=self.route.route_id,
            seats=1
        )
        self.booking_service.confirm_booking(booking.booking_id)
        
        self.assertTrue(self.booking_service.mark_as_completed(booking.booking_id))
        
        updated_booking = self.booking_service.get_booking(booking.booking_id)
        self.assertEqual(updated_booking.status, BookingStatus.COMPLETED)
        self.assertIsNotNone(updated_booking.completed_at)
    
    def test_mark_booking_no_show(self):
        booking = self.booking_service.create_booking(
            passenger_id=self.passenger.user_id,
            route_id=self.route.route_id,
            seats=1
        )
        self.booking_service.confirm_booking(booking.booking_id)
        
        self.assertTrue(self.booking_service.mark_as_no_show(booking.booking_id, "乘客未按时上车"))
        
        updated_booking = self.booking_service.get_booking(booking.booking_id)
        self.assertEqual(updated_booking.status, BookingStatus.NO_SHOW)
        self.assertEqual(updated_booking.reject_reason, "乘客未按时上车")
        self.assertIsNotNone(updated_booking.completed_at)
    
    def test_no_show_blocks_new_booking(self):
        # 创建一个爽约记录
        booking = self.booking_service.create_booking(
            passenger_id=self.passenger.user_id,
            route_id=self.route.route_id,
            seats=1
        )
        self.booking_service.confirm_booking(booking.booking_id)
        self.booking_service.mark_as_no_show(booking.booking_id)
        
        # 尝试创建新预约应该失败
        with self.assertRaises(ValueError):
            self.booking_service.create_booking(
                passenger_id=self.passenger.user_id,
                route_id=self.route.route_id,
                seats=1
            )
    
    def test_booking_status_summary(self):
        # 创建几个不同状态的预约
        booking1 = self.booking_service.create_booking(
            passenger_id=self.passenger.user_id,
            route_id=self.route.route_id,
            seats=1
        )
        self.booking_service.confirm_booking(booking1.booking_id)
        
        # 创建第二个不同时间的路线
        departure_date2 = date.today() + timedelta(days=4)
        route2 = self.route_service.publish_route(
            driver_id=self.driver.user_id,
            vehicle_id=self.vehicle.vehicle_id,
            start_location="成都",
            end_location="绵阳",
            departure_time=departure_date2,
            available_seats=3,
            price_per_seat=40.0,
            total_distance=100.0,
            estimated_duration=60
        )
        
        booking2 = self.booking_service.create_booking(
            passenger_id=self.passenger.user_id,
            route_id=route2.route_id,
            seats=1
        )
        
        summary = self.booking_service.get_bookings_status_summary(self.passenger.user_id)
        
        self.assertIn('pending', summary)
        self.assertIn('confirmed', summary)
        self.assertIn('total', summary)
        self.assertEqual(summary['total'], 2)


class TestTripService(unittest.TestCase):
    def setUp(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
        os.makedirs(TEST_DATA_DIR)
        
        self.db = Database()
        self.db.data_dir = TEST_DATA_DIR
        self.db.users_file = os.path.join(TEST_DATA_DIR, "users.json")
        self.db.routes_file = os.path.join(TEST_DATA_DIR, "routes.json")
        self.db.bookings_file = os.path.join(TEST_DATA_DIR, "bookings.json")
        self.db.trips_file = os.path.join(TEST_DATA_DIR, "trips.json")
        self.db.reviews_file = os.path.join(TEST_DATA_DIR, "reviews.json")
        self.db._init_files()
        
        self.user_service = UserService(self.db)
        self.route_service = RouteService(self.db)
        self.booking_service = BookingService(self.db)
        self.trip_service = TripService(self.db)
        
        self.driver = self.user_service.register_user("测试车主", "13200132000", id_number="", role=UserRole.DRIVER)
        self.passenger1 = self.user_service.register_user("乘客1", "13100131000", id_number="", role=UserRole.PASSENGER)
        self.passenger2 = self.user_service.register_user("乘客2", "13000130000", id_number="", role=UserRole.PASSENGER)
        
        self.vehicle = Vehicle(
            vehicle_id=generate_id("VHC"),
            plate_number="京D22222",
            brand="奥迪",
            model="A6L",
            color="黑色",
            seats=5
        )
        self.user_service.add_vehicle(self.driver.user_id, self.vehicle)
        
        departure_date = date.today() + timedelta(days=1)
        self.route = self.route_service.publish_route(
            driver_id=self.driver.user_id,
            vehicle_id=self.vehicle.vehicle_id,
            start_location="南京",
            end_location="苏州",
            departure_time=departure_date,
            available_seats=3,
            price_per_seat=45.0,
            total_distance=200.0,
            estimated_duration=120
        )
    
    def tearDown(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
    
    def test_create_trip_from_bookings(self):
        booking1 = self.booking_service.create_booking(
            passenger_id=self.passenger1.user_id,
            route_id=self.route.route_id,
            seats=1
        )
        booking2 = self.booking_service.create_booking(
            passenger_id=self.passenger2.user_id,
            route_id=self.route.route_id,
            seats=2
        )
        
        self.booking_service.confirm_booking(booking1.booking_id)
        self.booking_service.confirm_booking(booking2.booking_id)
        
        trip = self.trip_service.create_trip_from_bookings(
            route_id=self.route.route_id,
            booking_ids=[booking1.booking_id, booking2.booking_id]
        )
        
        self.assertIsNotNone(trip)
        self.assertTrue(trip.trip_id.startswith("TRP"))
        self.assertEqual(trip.status, TripStatus.IN_PROGRESS)
        self.assertEqual(len(trip.passenger_ids), 2)
        self.assertEqual(trip.total_amount, 135.0)
    
    def test_complete_trip(self):
        booking = self.booking_service.create_booking(
            passenger_id=self.passenger1.user_id,
            route_id=self.route.route_id,
            seats=1
        )
        self.booking_service.confirm_booking(booking.booking_id)
        
        trip = self.trip_service.create_trip_from_bookings(
            route_id=self.route.route_id,
            booking_ids=[booking.booking_id]
        )
        
        self.assertTrue(self.trip_service.complete_trip(trip.trip_id, 210.0))
        
        updated_trip = self.trip_service.get_trip(trip.trip_id)
        self.assertEqual(updated_trip.status, TripStatus.COMPLETED)
        self.assertEqual(updated_trip.actual_distance, 210.0)


class TestReviewService(unittest.TestCase):
    def setUp(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
        os.makedirs(TEST_DATA_DIR)
        
        self.db = Database()
        self.db.data_dir = TEST_DATA_DIR
        self.db.users_file = os.path.join(TEST_DATA_DIR, "users.json")
        self.db.routes_file = os.path.join(TEST_DATA_DIR, "routes.json")
        self.db.bookings_file = os.path.join(TEST_DATA_DIR, "bookings.json")
        self.db.trips_file = os.path.join(TEST_DATA_DIR, "trips.json")
        self.db.reviews_file = os.path.join(TEST_DATA_DIR, "reviews.json")
        self.db._init_files()
        
        self.user_service = UserService(self.db)
        self.route_service = RouteService(self.db)
        self.booking_service = BookingService(self.db)
        self.trip_service = TripService(self.db)
        self.review_service = ReviewService(self.db)
        
        self.driver = self.user_service.register_user("测试车主", "12900129000", id_number="", role=UserRole.DRIVER)
        self.passenger = self.user_service.register_user("测试乘客", "12800128000", id_number="", role=UserRole.PASSENGER)
        
        self.vehicle = Vehicle(
            vehicle_id=generate_id("VHC"),
            plate_number="京E33333",
            brand="奔驰",
            model="E级",
            color="黑色",
            seats=5
        )
        self.user_service.add_vehicle(self.driver.user_id, self.vehicle)
        
        departure_date = date.today() - timedelta(days=1)
        self.route = self.route_service.publish_route(
            driver_id=self.driver.user_id,
            vehicle_id=self.vehicle.vehicle_id,
            start_location="武汉",
            end_location="长沙",
            departure_time=departure_date,
            available_seats=3,
            price_per_seat=85.0,
            total_distance=350.0,
            estimated_duration=210
        )
        
        self.booking = self.booking_service.create_booking(
            passenger_id=self.passenger.user_id,
            route_id=self.route.route_id,
            seats=1
        )
        self.booking_service.confirm_booking(self.booking.booking_id)
        
        self.trip = self.trip_service.create_trip_from_bookings(
            route_id=self.route.route_id,
            booking_ids=[self.booking.booking_id]
        )
        self.trip_service.complete_trip(self.trip.trip_id, 360.0)
    
    def tearDown(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
    
    def test_create_review(self):
        review = self.review_service.create_review(
            reviewer_id=self.passenger.user_id,
            target_id=self.driver.user_id,
            trip_id=self.trip.trip_id,
            rating=5,
            comment="车主服务很好，驾驶平稳",
            review_type="driver"
        )
        
        self.assertIsNotNone(review)
        self.assertTrue(review.review_id.startswith("REV"))
        self.assertEqual(review.rating, 5)
    
    def test_get_average_rating(self):
        for i in range(3):
            self.review_service.create_review(
                reviewer_id=f"PASS{i}",
                target_id=self.driver.user_id,
                trip_id=f"TRP{i}",
                rating=4 + i,
                comment=f"评价{i+1}",
                review_type="driver"
            )
        
        avg_rating = self.review_service.get_average_rating(self.driver.user_id)
        self.assertAlmostEqual(avg_rating, 5.0)
    
    def test_update_user_credit_score(self):
        from models import Review, Trip, TripStatus
        from datetime import date
        
        for i in range(5):
            trip = Trip(
                trip_id=f"TRP{i}",
                route_id="ROU_TEST",
                driver_id=self.driver.user_id,
                passenger_ids=[f"PASS{i}"],
                total_amount=100.0,
                start_time=date.today(),
                status=TripStatus.COMPLETED
            )
            self.db.save_trip(trip)
            
            review = Review(
                review_id=f"REV{i}",
                reviewer_id=f"PASS{i}",
                target_id=self.driver.user_id,
                trip_id=f"TRP{i}",
                rating=4,
                comment=f"不错的体验",
                review_type="driver"
            )
            self.db.save_review(review)
        
        self.review_service.update_user_credit_score(self.driver.user_id)
        
        updated_driver = self.user_service.get_user(self.driver.user_id)
        self.assertEqual(updated_driver.credit_score, 4.0)


class TestMatchingService(unittest.TestCase):
    def setUp(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
        os.makedirs(TEST_DATA_DIR)
        
        self.db = Database()
        self.db.data_dir = TEST_DATA_DIR
        self.db.users_file = os.path.join(TEST_DATA_DIR, "users.json")
        self.db.routes_file = os.path.join(TEST_DATA_DIR, "routes.json")
        self.db.bookings_file = os.path.join(TEST_DATA_DIR, "bookings.json")
        self.db.trips_file = os.path.join(TEST_DATA_DIR, "trips.json")
        self.db.reviews_file = os.path.join(TEST_DATA_DIR, "reviews.json")
        self.db._init_files()
        
        self.user_service = UserService(self.db)
        self.route_service = RouteService(self.db)
        self.matching_service = MatchingService(self.db)
        
        self.driver = self.user_service.register_user("测试车主", "12700127000", id_number="", role=UserRole.DRIVER)
        
        self.vehicle = Vehicle(
            vehicle_id=generate_id("VHC"),
            plate_number="京F44444",
            brand="宝马",
            model="5系",
            color="白色",
            seats=5
        )
        self.user_service.add_vehicle(self.driver.user_id, self.vehicle)
        
        self.departure_date = date.today() + timedelta(days=5)
    
    def tearDown(self):
        if os.path.exists(TEST_DATA_DIR):
            shutil.rmtree(TEST_DATA_DIR)
    
    def test_find_matching_routes(self):
        self.route_service.publish_route(
            driver_id=self.driver.user_id,
            vehicle_id=self.vehicle.vehicle_id,
            start_location="北京",
            end_location="天津",
            departure_time=self.departure_date,
            available_seats=3,
            price_per_seat=50.0,
            total_distance=120.0,
            estimated_duration=90
        )
        
        self.route_service.publish_route(
            driver_id=self.driver.user_id,
            vehicle_id=self.vehicle.vehicle_id,
            start_location="上海",
            end_location="杭州",
            departure_time=self.departure_date,
            available_seats=2,
            price_per_seat=80.0,
            total_distance=180.0,
            estimated_duration=120
        )
        
        matches = self.matching_service.find_matching_routes(
            start_location="北京",
            end_location="天津",
            departure_date=self.departure_date
        )
        
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0][0].start_location, "北京")
        self.assertEqual(matches[0][0].end_location, "天津")


class TestCalculator(unittest.TestCase):
    def test_calculate_distance(self):
        distance = calculate_distance("北京", "天津")
        self.assertGreater(distance, 0)
    
    def test_calculate_fare(self):
        fare = calculate_fare(100.0, 2)
        self.assertGreater(fare, 0)
    
    def test_split_cost(self):
        passengers = ["乘客1", "乘客2", "乘客3"]
        splits = split_cost(150.0, passengers)
        
        self.assertEqual(len(splits), 3)
        for passenger, amount in splits:
            self.assertEqual(amount, 50.0)


def run_tests():
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestDatabase))
    suite.addTests(loader.loadTestsFromTestCase(TestUserService))
    suite.addTests(loader.loadTestsFromTestCase(TestRouteService))
    suite.addTests(loader.loadTestsFromTestCase(TestBookingService))
    suite.addTests(loader.loadTestsFromTestCase(TestTripService))
    suite.addTests(loader.loadTestsFromTestCase(TestReviewService))
    suite.addTests(loader.loadTestsFromTestCase(TestMatchingService))
    suite.addTests(loader.loadTestsFromTestCase(TestCalculator))
    
    runner = unittest.TextTestRunner(verbosity=2)
    return runner.run(suite)


if __name__ == "__main__":
    run_tests()
