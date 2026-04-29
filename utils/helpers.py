import uuid
import hashlib
from datetime import date, datetime, timedelta


def generate_id(prefix: str = "ID") -> str:
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_suffix = uuid.uuid4().hex[:6].upper()
    return f"{prefix}{timestamp}{random_suffix}"


def generate_hash(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()[:16]


def format_phone(phone: str) -> str:
    phone = phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    if phone.startswith("+86"):
        phone = phone[3:]
    elif phone.startswith("86"):
        phone = phone[2:]
    return phone.strip()


def validate_phone(phone: str) -> bool:
    phone = format_phone(phone)
    if len(phone) != 11:
        return False
    if not phone.isdigit():
        return False
    if not phone.startswith("1"):
        return False
    return True


def format_date(dt) -> str:
    if isinstance(dt, date):
        return dt.isoformat()
    if isinstance(dt, datetime):
        return dt.date().isoformat()
    return str(dt)


def parse_date(date_str: str) -> date:
    formats = [
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y%m%d",
        "%d-%m-%Y",
        "%d/%m/%Y",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(date_str.strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError(f"无法解析日期: {date_str}")


def get_date_range(start_date: date, days: int) -> list:
    dates = []
    for i in range(days):
        dates.append(start_date + timedelta(days=i))
    return dates
