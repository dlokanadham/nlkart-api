from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class ProductReview(Base):
    __tablename__ = 'ProductReviews'

    ReviewId = Column(Integer, primary_key=True, autoincrement=True)
    ProductId = Column(Integer, ForeignKey('Products.ProductId'), nullable=False)
    UserId = Column(Integer, ForeignKey('Users.UserId'), nullable=False)
    Rating = Column(Integer, nullable=False)
    Comment = Column(String(1000))
    CreatedAt = Column(DateTime, nullable=False)

    product = relationship('Product')
    user = relationship('User')

    def to_dict(self):
        return {
            'reviewId': self.ReviewId,
            'productId': self.ProductId,
            'userId': self.UserId,
            'username': self.user.Username if self.user else None,
            'firstName': self.user.FirstName if self.user else None,
            'rating': self.Rating,
            'comment': self.Comment,
            'createdAt': self.CreatedAt.isoformat() if self.CreatedAt else None
        }
