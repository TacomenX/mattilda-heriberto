import uuid
from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.schools.exceptions import SchoolAlreadyExists
from app.modules.schools.models import School
from app.modules.schools.schemas import SchoolCreate, SchoolUpdate


async def get_school_by_email(db: AsyncSession, email: str) -> Optional[School]:
    result = await db.execute(select(School).where(School.email == email))
    return result.scalars().first()


async def get_school(db: AsyncSession, school_id: uuid.UUID) -> Optional[School]:
    result = await db.execute(select(School).where(School.id == school_id))
    return result.scalars().first()


async def get_schools(
    db: AsyncSession, skip: int = 0, limit: int = 100
) -> Tuple[List[School], int]:
    total = await db.scalar(select(func.count()).select_from(School))
    result = await db.execute(select(School).offset(skip).limit(limit))
    return list(result.scalars().all()), total or 0


async def create_school(db: AsyncSession, school_in: SchoolCreate) -> School:
    if school_in.email:
        db_school = await get_school_by_email(db, email=school_in.email)
        if db_school:
            raise SchoolAlreadyExists("A school with this email already exists.")
    db_school = School(**school_in.model_dump())
    db.add(db_school)
    await db.commit()
    await db.refresh(db_school)
    return db_school


async def update_school(
    db: AsyncSession, db_school: School, school_in: SchoolUpdate
) -> School:
    update_data = school_in.model_dump(exclude_unset=True)
    if "email" in update_data and update_data["email"] != db_school.email:
        email_exists = await get_school_by_email(db, email=update_data["email"])
        if email_exists:
            raise SchoolAlreadyExists("A school with this email already exists.")
    for field, value in update_data.items():
        setattr(db_school, field, value)
    db.add(db_school)
    await db.commit()
    await db.refresh(db_school)
    return db_school


async def delete_school(db: AsyncSession, school_id: uuid.UUID) -> Optional[School]:
    db_school = await get_school(db, school_id)
    if db_school:
        await db.delete(db_school)
        await db.commit()
    return db_school
