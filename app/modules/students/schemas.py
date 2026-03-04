import uuid
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.modules.students.models import StudentStatus
from app.schemas.pagination import PaginatedResponse


class StudentBase(BaseModel):
    school_id: uuid.UUID
    first_name: str
    last_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    enrollment_date: Optional[date] = None
    status: Optional[StudentStatus] = StudentStatus.ACTIVE


class StudentCreate(StudentBase):
    pass


class StudentUpdate(BaseModel):
    school_id: Optional[uuid.UUID] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    enrollment_date: Optional[date] = None
    status: Optional[StudentStatus] = None


class StudentInDBBase(StudentBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Student(StudentInDBBase):
    pass


class StudentPagination(PaginatedResponse[Student]):
    pass
