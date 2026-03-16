from sqlalchemy import Column, Integer, String, Numeric, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Role(Base):
    __tablename__ = 'Roles'

    RoleId = Column(Integer, primary_key=True, autoincrement=True)
    RoleName = Column(String(50), nullable=False, unique=True)
    Description = Column(String(200))

    users = relationship('User', back_populates='role')

    def to_dict(self):
        return {
            'roleId': self.RoleId,
            'roleName': self.RoleName,
            'description': self.Description
        }


class User(Base):
    __tablename__ = 'Users'

    UserId = Column(Integer, primary_key=True, autoincrement=True)
    Email = Column(String(255), nullable=False, unique=True)
    Username = Column(String(100), nullable=False, unique=True)
    PasswordHash = Column(String(255), nullable=False)
    FirstName = Column(String(100), nullable=False)
    LastName = Column(String(100), nullable=False)
    RoleId = Column(Integer, ForeignKey('Roles.RoleId'), nullable=False)
    WalletBalance = Column(Numeric(18, 2), nullable=False, default=0)
    IsActive = Column(Boolean, nullable=False, default=True)
    CreatedAt = Column(DateTime, nullable=False)
    UpdatedAt = Column(DateTime, nullable=False)

    role = relationship('Role', back_populates='users')

    def to_dict(self, include_sensitive=False):
        data = {
            'userId': self.UserId,
            'email': self.Email,
            'username': self.Username,
            'firstName': self.FirstName,
            'lastName': self.LastName,
            'roleId': self.RoleId,
            'roleName': self.role.RoleName if self.role else None,
            'walletBalance': float(self.WalletBalance) if self.WalletBalance else 0,
            'isActive': self.IsActive,
            'createdAt': self.CreatedAt.isoformat() if self.CreatedAt else None,
            'updatedAt': self.UpdatedAt.isoformat() if self.UpdatedAt else None
        }
        if include_sensitive:
            data['passwordHash'] = self.PasswordHash
        return data
