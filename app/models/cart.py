from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class CartItem(Base):
    __tablename__ = 'CartItems'

    CartItemId = Column(Integer, primary_key=True, autoincrement=True)
    UserId = Column(Integer, ForeignKey('Users.UserId'), nullable=False)
    ProductId = Column(Integer, ForeignKey('Products.ProductId'), nullable=False)
    Quantity = Column(Integer, nullable=False, default=1)
    AddedAt = Column(DateTime, nullable=False)

    product = relationship('Product')

    def to_dict(self):
        return {
            'cartItemId': self.CartItemId,
            'userId': self.UserId,
            'productId': self.ProductId,
            'productName': self.product.Name if self.product else None,
            'productImage': self.product.ImageUrl if self.product else None,
            'productPrice': float(self.product.Price) if self.product else 0,
            'originalPrice': float(self.product.OriginalPrice) if self.product else 0,
            'stock': self.product.Stock if self.product else 0,
            'quantity': self.Quantity,
            'addedAt': self.AddedAt.isoformat() if self.AddedAt else None
        }
