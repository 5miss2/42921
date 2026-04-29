from typing import List, Tuple, Dict, Any


BASE_FARE_PER_KM = 1.5
MIN_FARE = 10.0
SEAT_DISCOUNT_THRESHOLD = 3
MULTI_PASSENGER_DISCOUNT = 0.1


def calculate_distance(start_location: str, end_location: str) -> float:
    location_distances: Dict[str, Dict[str, float]] = {
        "北京": {"天津": 120.0, "上海": 1200.0, "广州": 2100.0, "深圳": 2200.0, "杭州": 1100.0, "南京": 900.0, "武汉": 1050.0, "成都": 1500.0, "重庆": 1700.0},
        "天津": {"北京": 120.0, "上海": 1100.0, "广州": 2000.0, "深圳": 2100.0},
        "上海": {"北京": 1200.0, "杭州": 180.0, "南京": 300.0, "广州": 1400.0, "深圳": 1500.0},
        "广州": {"北京": 2100.0, "上海": 1400.0, "深圳": 140.0, "武汉": 950.0, "成都": 1250.0, "长沙": 650.0},
        "深圳": {"北京": 2200.0, "上海": 1500.0, "广州": 140.0, "杭州": 1300.0},
        "杭州": {"北京": 1100.0, "上海": 180.0, "南京": 250.0, "深圳": 1300.0},
        "南京": {"北京": 900.0, "上海": 300.0, "杭州": 250.0, "武汉": 550.0},
        "武汉": {"北京": 1050.0, "广州": 950.0, "南京": 550.0, "成都": 1000.0, "长沙": 350.0},
        "成都": {"北京": 1500.0, "广州": 1250.0, "武汉": 1000.0, "重庆": 300.0},
        "重庆": {"北京": 1700.0, "成都": 300.0, "武汉": 850.0},
        "长沙": {"广州": 650.0, "武汉": 350.0},
    }
    
    start = start_location.strip()
    end = end_location.strip()
    
    if start == end:
        return 0.0
    
    if start in location_distances and end in location_distances[start]:
        return location_distances[start][end]
    
    if end in location_distances and start in location_distances[end]:
        return location_distances[end][start]
    
    return 100.0


def calculate_fare(
    distance: float,
    seats: int = 1,
    base_fare_per_km: float = BASE_FARE_PER_KM,
    min_fare: float = MIN_FARE
) -> float:
    if distance <= 0:
        return min_fare
    
    base_total = distance * base_fare_per_km
    
    if seats >= SEAT_DISCOUNT_THRESHOLD:
        base_total = base_total * (1 - MULTI_PASSENGER_DISCOUNT)
    
    return max(base_total, min_fare)


def split_cost(
    total_amount: float,
    passenger_ids: List[str],
    split_by_seats: bool = False,
    seat_counts: Dict[str, int] = None
) -> List[Tuple[str, float]]:
    if not passenger_ids:
        return []
    
    if split_by_seats and seat_counts:
        total_seats = sum(seat_counts.get(pid, 1) for pid in passenger_ids)
        if total_seats == 0:
            total_seats = len(passenger_ids)
        
        result = []
        for passenger_id in passenger_ids:
            seats = seat_counts.get(passenger_id, 1)
            share = (seats / total_seats) * total_amount
            result.append((passenger_id, round(share, 2)))
        return result
    else:
        share_per_passenger = total_amount / len(passenger_ids)
        return [(pid, round(share_per_passenger, 2)) for pid in passenger_ids]


def calculate_estimated_duration(
    distance: float,
    avg_speed_kmh: float = 80.0
) -> int:
    if distance <= 0:
        return 0
    
    hours = distance / avg_speed_kmh
    minutes = hours * 60
    
    return int(round(minutes, 0))


def calculate_price_per_seat(
    distance: float,
    total_seats: int,
    driver_cost_per_km: float = 1.0,
    profit_margin: float = 0.3
) -> float:
    if distance <= 0 or total_seats <= 0:
        return 0.0
    
    total_cost = distance * driver_cost_per_km
    total_with_profit = total_cost * (1 + profit_margin)
    price_per_seat = total_with_profit / total_seats
    
    return round(price_per_seat, 2)


def calculate_match_score(
    location_similarity: float,
    date_similarity: float,
    time_similarity: float = 1.0,
    weights: Dict[str, float] = None
) -> float:
    if weights is None:
        weights = {
            "location": 0.5,
            "date": 0.3,
            "time": 0.2
        }
    
    score = (
        location_similarity * weights.get("location", 0.5) +
        date_similarity * weights.get("date", 0.3) +
        time_similarity * weights.get("time", 0.2)
    )
    
    return round(score, 2)
