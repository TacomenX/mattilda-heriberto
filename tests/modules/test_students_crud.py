import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.students import crud, schemas
from app.modules.students.exceptions import StudentAlreadyExists
from tests.factories import SchoolFactory, StudentFactory


@pytest.mark.asyncio
async def test_create_student_crud(db_session: AsyncSession):
    school = SchoolFactory()
    db_session.add(school)
    await db_session.commit()
    await db_session.refresh(school)

    student_in = schemas.StudentCreate(
        first_name="CRUD",
        last_name="Student",
        email="crud@student.com",
        phone="555-0000",
        school_id=school.id,
    )
    db_student = await crud.create_student(db=db_session, student_in=student_in)
    assert db_student.first_name == student_in.first_name
    assert db_student.id is not None


@pytest.mark.asyncio
async def test_get_student_crud(db_session: AsyncSession):
    student = StudentFactory()
    db_session.add(student)
    await db_session.commit()
    await db_session.refresh(student)

    db_student = await crud.get_student(db=db_session, student_id=student.id)
    assert db_student is not None
    assert db_student.id == student.id
    assert db_student.first_name == student.first_name


@pytest.mark.asyncio
async def test_create_student_duplicate_email(db_session: AsyncSession):
    school = SchoolFactory()
    db_session.add(school)
    await db_session.commit()
    await db_session.refresh(school)

    email = "duplicate@student.com"
    student1_in = schemas.StudentCreate(
        first_name="Student",
        last_name="1",
        email=email,
        phone="555-1111",
        school_id=school.id,
    )
    await crud.create_student(db=db_session, student_in=student1_in)

    student2_in = schemas.StudentCreate(
        first_name="Student",
        last_name="2",
        email=email,
        phone="555-2222",
        school_id=school.id,
    )
    with pytest.raises(StudentAlreadyExists) as excinfo:
        await crud.create_student(db=db_session, student_in=student2_in)
    assert "A student with this email already exists." in str(excinfo.value)


@pytest.mark.asyncio
async def test_update_student_duplicate_email(db_session: AsyncSession):
    school = SchoolFactory()
    db_session.add(school)
    await db_session.commit()
    await db_session.refresh(school)

    email1 = "student1@email.com"
    email2 = "student2@email.com"

    student1_in = schemas.StudentCreate(
        first_name="Student",
        last_name="1",
        email=email1,
        phone="555-1111",
        school_id=school.id,
    )
    await crud.create_student(db=db_session, student_in=student1_in)

    student2_in = schemas.StudentCreate(
        first_name="Student",
        last_name="2",
        email=email2,
        phone="555-2222",
        school_id=school.id,
    )
    db_student2 = await crud.create_student(db=db_session, student_in=student2_in)

    # Try to update student 2 with student 1's email
    student_update = schemas.StudentUpdate(email=email1)
    with pytest.raises(StudentAlreadyExists) as excinfo:
        await crud.update_student(
            db=db_session, db_student=db_student2, student_in=student_update
        )
    assert "A student with this email already exists." in str(excinfo.value)
