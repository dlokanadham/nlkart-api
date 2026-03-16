from sqlalchemy import Column, Integer, String, Numeric, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Category(Base):
    __tablename__ = 'Categories'

    CategoryId = Column(Integer, primary_key=True, autoincrement=True)
    Name = Column(String(100), nullable=False, unique=True)
    Description = Column(String(500))
    ImageUrl = Column(String(500))
    IsActive = Column(Boolean, nullable=False, default=True)

    products = relationship('Product', back_populates='category')

    def to_dict(self):
        return {
            'categoryId': self.CategoryId,
            'name': self.Name,
            'description': self.Description,
            'imageUrl': self.ImageUrl,
            'isActive': self.IsActive
        }


class Product(Base):
    __tablename__ = 'Products'

    ProductId = Column(Integer, primary_key=True, autoincrement=True)
    DealerId = Column(Integer, ForeignKey('Users.UserId'), nullable=False)
    CategoryId = Column(Integer, ForeignKey('Categories.CategoryId'), nullable=False)
    Name = Column(String(200), nullable=False)
    Description = Column(String(2000))
    Price = Column(Numeric(18, 2), nullable=False)
    OriginalPrice = Column(Numeric(18, 2), nullable=False)
    ImageUrl = Column(String(500))
    Stock = Column(Integer, nullable=False, default=0)
    ApprovalStatus = Column(String(20), nullable=False, default='Pending')
    ReviewerNotes = Column(String(1000))
    ReviewedBy = Column(Integer, ForeignKey('Users.UserId'))
    ReviewedAt = Column(DateTime)
    AverageRating = Column(Numeric(3, 2), nullable=False, default=0)
    DiscountPercent = Column(Numeric(5, 2), nullable=False, default=0)
    CreatedAt = Column(DateTime, nullable=False)
    UpdatedAt = Column(DateTime, nullable=False)

    category = relationship('Category', back_populates='products')
    dealer = relationship('User', foreign_keys=[DealerId])
    reviewer = relationship('User', foreign_keys=[ReviewedBy])

    def to_dict(self):
        return {
            'productId': self.ProductId,
            'dealerId': self.DealerId,
            'dealerName': f"{self.dealer.FirstName} {self.dealer.LastName}" if self.dealer else None,
            'categoryId': self.CategoryId,
            'categoryName': self.category.Name if self.category else None,
            'name': self.Name,
            'description': self.Description,
            'price': float(self.Price) if self.Price else 0,
            'originalPrice': float(self.OriginalPrice) if self.OriginalPrice else 0,
            'imageUrl': self.ImageUrl,
            'stock': self.Stock,
            'approvalStatus': self.ApprovalStatus,
            'reviewerNotes': self.ReviewerNotes,
            'reviewedBy': self.ReviewedBy,
            'reviewedAt': self.ReviewedAt.isoformat() if self.ReviewedAt else None,
            'averageRating': float(self.AverageRating) if self.AverageRating else 0,
            'discountPercent': float(self.DiscountPercent) if self.DiscountPercent else 0,
            'createdAt': self.CreatedAt.isoformat() if self.CreatedAt else None,
            'updatedAt': self.UpdatedAt.isoformat() if self.UpdatedAt else None
        }
