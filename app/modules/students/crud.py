import uuid
from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.students.exceptions import StudentAlreadyExists
from app.modules.students.models import Student
from app.modules.students.schemas import StudentCreate, StudentUpdate


async def get_student_by_email(db: AsyncSession, email: str) -> Optional[Student]:
    result = await db.execute(select(Student).where(Student.email == email))
    return result.scalars().first()


async def get_student(db: AsyncSession, student_id: uuid.UUID) -> Optional[Student]:
    result = await db.execute(select(Student).where(Student.id == student_id))
    return result.scalars().first()


async def get_students(
    db: AsyncSession, skip: int = 0, limit: int = 100
) -> Tuple[List[Student], int]:
    total = await db.scalar(select(func.count()).select_from(Student))
    result = await db.execute(select(Student).offset(skip).limit(limit))
    return list(result.scalars().all()), total or 0


async def create_student(db: AsyncSession, student_in: StudentCreate) -> Student:
    if student_in.email:
        db_student = await get_student_by_email(db, email=student_in.email)
        if db_student:
            raise StudentAlreadyExists("A student with this email already exists.")
    db_student = Student(**student_in.model_dump())
    db.add(db_student)
    await db.commit()
    await db.refresh(db_student)
    return db_student


async def update_student(
    db: AsyncSession, db_student: Student, student_in: StudentUpdate
) -> Student:
    update_data = student_in.model_dump(exclude_unset=True)
    if "email" in update_data and update_data["email"] != db_student.email:
        email_exists = await get_student_by_email(db, email=update_data["email"])
        if email_exists:
            raise StudentAlreadyExists("A student with this email already exists.")
    for field, value in update_data.items():
        setattr(db_student, field, value)
    db.add(db_student)
    await db.commit()
    await db.refresh(db_student)
    return db_student


async def delete_student(db: AsyncSession, student_id: uuid.UUID) -> Optional[Student]:
    db_student = await get_student(db, student_id)
    if db_student:
        await db.delete(db_student)
        await db.commit()
    return db_student
