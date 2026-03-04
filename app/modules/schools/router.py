import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.db.session import get_db
from app.modules.schools import crud, schemas
from app.modules.schools.exceptions import SchoolAlreadyExists

router = APIRouter()


@router.get("", response_model=schemas.SchoolPagination)
async def read_schools(
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
):
    schools, total = await crud.get_schools(db, skip=skip, limit=limit)
    return schemas.SchoolPagination(items=schools, total=total, skip=skip, limit=limit)


@router.post("", response_model=schemas.School, status_code=status.HTTP_201_CREATED)
async def create_school(
    *,
    db: AsyncSession = Depends(get_db),
    school_in: schemas.SchoolCreate,
    current_user: str = Depends(get_current_user),
):
    try:
        return await crud.create_school(db=db, school_in=school_in)
    except SchoolAlreadyExists as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/{school_id}", response_model=schemas.School)
async def read_school(*, db: AsyncSession = Depends(get_db), school_id: uuid.UUID):
    db_school = await crud.get_school(db=db, school_id=school_id)
    if not db_school:
        raise HTTPException(status_code=404, detail="School not found")
    return db_school


@router.patch("/{school_id}", response_model=schemas.School)
async def update_school(
    *,
    db: AsyncSession = Depends(get_db),
    school_id: uuid.UUID,
    school_in: schemas.SchoolUpdate,
    current_user: str = Depends(get_current_user),
):
    db_school = await crud.get_school(db=db, school_id=school_id)
    if not db_school:
        raise HTTPException(status_code=404, detail="School not found")

    try:
        return await crud.update_school(db=db, db_school=db_school, school_in=school_in)
    except SchoolAlreadyExists as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/{school_id}", response_model=schemas.School)
async def delete_school(
    *,
    db: AsyncSession = Depends(get_db),
    school_id: uuid.UUID,
    current_user: str = Depends(get_current_user),
):
    db_school = await crud.get_school(db=db, school_id=school_id)
    if not db_school:
        raise HTTPException(status_code=404, detail="School not found")
    return await crud.delete_school(db=db, school_id=school_id)
