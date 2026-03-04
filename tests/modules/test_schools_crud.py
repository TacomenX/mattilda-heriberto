import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.schools import crud, schemas
from app.modules.schools.exceptions import SchoolAlreadyExists
from tests.factories import SchoolFactory


@pytest.mark.asyncio
async def test_create_school_crud(db_session: AsyncSession):
    school_in = schemas.SchoolCreate(
        name="CRUD School",
        address="123 CRUD St",
        email="crud@school.com",
        phone="555-0000",
    )
    db_school = await crud.create_school(db=db_session, school_in=school_in)
    assert db_school.name == school_in.name
    assert db_school.id is not None


@pytest.mark.asyncio
async def test_get_school_crud(db_session: AsyncSession):
    school = SchoolFactory()
    db_session.add(school)
    await db_session.commit()
    await db_session.refresh(school)

    db_school = await crud.get_school(db=db_session, school_id=school.id)
    assert db_school is not None
    assert db_school.id == school.id
    assert db_school.name == school.name


@pytest.mark.asyncio
async def test_get_schools_crud(db_session: AsyncSession):
    school1 = SchoolFactory()
    school2 = SchoolFactory()
    db_session.add_all([school1, school2])
    await db_session.commit()

    schools = await crud.get_schools(db=db_session)
    assert len(schools) >= 2


@pytest.mark.asyncio
async def test_update_school_crud(db_session: AsyncSession):
    school = SchoolFactory()
    db_session.add(school)
    await db_session.commit()
    await db_session.refresh(school)

    new_name = "Updated Name"
    school_update = schemas.SchoolUpdate(name=new_name)
    updated_school = await crud.update_school(
        db=db_session, db_school=school, school_in=school_update
    )
    assert updated_school.name == new_name
    assert updated_school.id == school.id


@pytest.mark.asyncio
async def test_delete_school_crud(db_session: AsyncSession):
    school = SchoolFactory()
    db_session.add(school)
    await db_session.commit()
    await db_session.refresh(school)

    deleted_school = await crud.delete_school(db=db_session, school_id=school.id)
    assert deleted_school is not None
    assert deleted_school.id == school.id

    db_school = await crud.get_school(db=db_session, school_id=school.id)
    assert db_school is None


@pytest.mark.asyncio
async def test_create_school_duplicate_email(db_session: AsyncSession):
    email = "duplicate@school.com"
    school1_in = schemas.SchoolCreate(
        name="School 1", address="Address 1", email=email, phone="555-1111"
    )
    await crud.create_school(db=db_session, school_in=school1_in)

    school2_in = schemas.SchoolCreate(
        name="School 2", address="Address 2", email=email, phone="555-2222"
    )
    with pytest.raises(SchoolAlreadyExists) as excinfo:
        await crud.create_school(db=db_session, school_in=school2_in)
    assert "A school with this email already exists." in str(excinfo.value)


@pytest.mark.asyncio
async def test_update_school_duplicate_email(db_session: AsyncSession):
    email1 = "school1@email.com"
    email2 = "school2@email.com"

    school1_in = schemas.SchoolCreate(
        name="School 1", address="Address 1", email=email1, phone="555-1111"
    )
    await crud.create_school(db=db_session, school_in=school1_in)

    school2_in = schemas.SchoolCreate(
        name="School 2", address="Address 2", email=email2, phone="555-2222"
    )
    db_school2 = await crud.create_school(db=db_session, school_in=school2_in)

    # Try to update school 2 with school 1's email
    school_update = schemas.SchoolUpdate(email=email1)
    with pytest.raises(SchoolAlreadyExists) as excinfo:
        await crud.update_school(
            db=db_session, db_school=db_school2, school_in=school_update
        )
    assert "A school with this email already exists." in str(excinfo.value)
