from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from app.database import Base


class Notification(Base):
    __tablename__ = 'Notifications'

    NotificationId = Column(Integer, primary_key=True, autoincrement=True)
    UserId = Column(Integer, ForeignKey('Users.UserId'), nullable=False)
    Title = Column(String(200), nullable=False)
    Message = Column(String(1000), nullable=False)
    IsRead = Column(Boolean, nullable=False, default=False)
    CreatedAt = Column(DateTime, nullable=False)

    def to_dict(self):
        return {
            'notificationId': self.NotificationId,
            'userId': self.UserId,
            'title': self.Title,
            'message': self.Message,
            'isRead': self.IsRead,
            'createdAt': self.CreatedAt.isoformat() if self.CreatedAt else None
        }
