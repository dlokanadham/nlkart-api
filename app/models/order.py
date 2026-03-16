from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Order(Base):
    __tablename__ = 'Orders'

    OrderId = Column(Integer, primary_key=True, autoincrement=True)
    UserId = Column(Integer, ForeignKey('Users.UserId'), nullable=False)
    TotalAmount = Column(Numeric(18, 2), nullable=False)
    DiscountAmount = Column(Numeric(18, 2), nullable=False, default=0)
    OrderStatus = Column(String(20), nullable=False, default='Placed')
    ShippingAddress = Column(String(500))
    CreatedAt = Column(DateTime, nullable=False)

    user = relationship('User')
    items = relationship('OrderItem', back_populates='order')

    def to_dict(self):
        return {
            'orderId': self.OrderId,
            'userId': self.UserId,
            'totalAmount': float(self.TotalAmount) if self.TotalAmount else 0,
            'discountAmount': float(self.DiscountAmount) if self.DiscountAmount else 0,
            'orderStatus': self.OrderStatus,
            'shippingAddress': self.ShippingAddress,
            'createdAt': self.CreatedAt.isoformat() if self.CreatedAt else None,
            'items': [item.to_dict() for item in self.items] if self.items else []
        }


class OrderItem(Base):
    __tablename__ = 'OrderItems'

    OrderItemId = Column(Integer, primary_key=True, autoincrement=True)
    OrderId = Column(Integer, ForeignKey('Orders.OrderId'), nullable=False)
    ProductId = Column(Integer, ForeignKey('Products.ProductId'), nullable=False)
    Quantity = Column(Integer, nullable=False)
    UnitPrice = Column(Numeric(18, 2), nullable=False)

    order = relationship('Order', back_populates='items')
    product = relationship('Product')

    def to_dict(self):
        return {
            'orderItemId': self.OrderItemId,
            'orderId': self.OrderId,
            'productId': self.ProductId,
            'productName': self.product.Name if self.product else None,
            'productImage': self.product.ImageUrl if self.product else None,
            'quantity': self.Quantity,
            'unitPrice': float(self.UnitPrice) if self.UnitPrice else 0
        }
