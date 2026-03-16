from sqlalchemy import Column, Integer, String, Numeric, Boolean, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class OfferRule(Base):
    __tablename__ = 'OfferRules'

    OfferId = Column(Integer, primary_key=True, autoincrement=True)
    Name = Column(String(200), nullable=False)
    DiscountPercent = Column(Numeric(5, 2), nullable=False)
    CategoryId = Column(Integer, ForeignKey('Categories.CategoryId'))
    SeasonTag = Column(String(50))
    MinPrice = Column(Numeric(18, 2))
    MaxPrice = Column(Numeric(18, 2))
    IsActive = Column(Boolean, nullable=False, default=True)
    StartDate = Column(Date)
    EndDate = Column(Date)

    category = relationship('Category')

    def to_dict(self):
        return {
            'offerId': self.OfferId,
            'name': self.Name,
            'discountPercent': float(self.DiscountPercent) if self.DiscountPercent else 0,
            'categoryId': self.CategoryId,
            'categoryName': self.category.Name if self.category else None,
            'seasonTag': self.SeasonTag,
            'minPrice': float(self.MinPrice) if self.MinPrice else None,
            'maxPrice': float(self.MaxPrice) if self.MaxPrice else None,
            'isActive': self.IsActive,
            'startDate': self.StartDate.isoformat() if self.StartDate else None,
            'endDate': self.EndDate.isoformat() if self.EndDate else None
        }
