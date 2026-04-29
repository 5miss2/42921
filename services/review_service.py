from typing import List, Optional, Tuple
from datetime import date

from database import Database
from models import Review, User, Trip, TripStatus
from utils.helpers import generate_id


class ReviewService:
    def __init__(self, db: Database):
        self.db = db
    
    def create_review(
        self,
        reviewer_id: str,
        target_id: str,
        trip_id: str,
        rating: int,
        comment: str,
        review_type: str
    ) -> Optional[Review]:
        if not (1 <= rating <= 5):
            return None
        
        trip = self.db.get_trip(trip_id)
        if not trip or trip.status != TripStatus.COMPLETED:
            return None
        
        review_id = generate_id("REV")
        review = Review(
            review_id=review_id,
            reviewer_id=reviewer_id,
            target_id=target_id,
            trip_id=trip_id,
            rating=rating,
            comment=comment,
            review_type=review_type
        )
        
        self.db.save_review(review)
        self.update_user_credit_score(target_id)
        
        return review
    
    def get_review(self, review_id: str) -> Optional[Review]:
        return self.db.get_review(review_id)
    
    def get_all_reviews(self) -> List[Review]:
        return self.db.get_all_reviews()
    
    def get_reviews_by_target(self, target_id: str) -> List[Review]:
        return self.db.get_reviews_by_target(target_id)
    
    def get_reviews_by_reviewer(self, reviewer_id: str) -> List[Review]:
        return self.db.get_reviews_by_reviewer(reviewer_id)
    
    def get_reviews_by_trip(self, trip_id: str) -> List[Review]:
        reviews = self.get_all_reviews()
        return [r for r in reviews if r.trip_id == trip_id]
    
    def get_average_rating(self, target_id: str) -> float:
        reviews = self.get_reviews_by_target(target_id)
        if not reviews:
            return 5.0
        
        total_rating = sum(r.rating for r in reviews)
        return round(total_rating / len(reviews), 1)
    
    def update_user_credit_score(self, user_id: str) -> bool:
        user = self.db.get_user(user_id)
        if not user:
            return False
        
        avg_rating = self.get_average_rating(user_id)
        user.credit_score = avg_rating
        
        return self.db.update_user(user)
