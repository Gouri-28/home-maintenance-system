from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime, timezone
from enum import Enum


class UserRole(str, Enum):
    CUSTOMER = "customer"
    PROVIDER = "provider"
    ADMIN = "admin"


class BookingStatus(str, Enum):
    BOOKED = "BOOKED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


# ==================== USER SCHEMAS ====================

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: UserRole = UserRole.CUSTOMER


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: UserRole
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


# ==================== SERVICE SCHEMAS ====================

class ServiceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    price: float = Field(..., gt=0)


class ServiceUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)


class ServiceResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: float
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== BOOKING SCHEMAS ====================

class BookingCreate(BaseModel):
    service_id: int
    provider_id: Optional[int] = None
    start_time: datetime
    end_time: datetime
    address: str = Field(..., min_length=5)
    notes: Optional[str] = None
    @validator('start_time')
    def start_time_must_be_future(cls, v):
        # Normalize to naive UTC for consistent comparisons/storage
        if v.tzinfo:
            v = v.astimezone(timezone.utc).replace(tzinfo=None)
        now = datetime.utcnow()

        if v < now:
            raise ValueError('start_time must be in the future')
        return v

    @validator('end_time')
    def end_time_must_be_after_start_time(cls, v, values):
        start = values.get('start_time')
        end = v
        # Remove timezone for comparison
        if start and start.tzinfo:
            start = start.astimezone(timezone.utc).replace(tzinfo=None)
        if end.tzinfo:
            end = end.astimezone(timezone.utc).replace(tzinfo=None)
        
        if start and end <= start:
            raise ValueError('end_time must be after start_time')
        return v


class BookingStatusUpdate(BaseModel):
    status: BookingStatus


class BookingResponse(BaseModel):
    id: int
    customer_id: int
    service_id: int
    provider_id: Optional[int]
    start_time: datetime
    end_time: datetime
    status: BookingStatus
    address: str
    notes: Optional[str]
    created_at: datetime
    
    # Nested relationships
    customer: UserResponse
    service: ServiceResponse
    provider: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True
