import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.modules.students import crud, schemas
from app.modules.students.exceptions import StudentAlreadyExists

router = APIRouter()


@router.get("", response_model=schemas.StudentPagination)
async def read_students(
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
):
    students, total = await crud.get_students(db, skip=skip, limit=limit)
    return schemas.StudentPagination(
        items=students, total=total, skip=skip, limit=limit
    )


@router.post("", response_model=schemas.Student, status_code=status.HTTP_201_CREATED)
async def create_student(
    *,
    db: AsyncSession = Depends(get_db),
    student_in: schemas.StudentCreate,
):
    try:
        return await crud.create_student(db=db, student_in=student_in)
    except StudentAlreadyExists as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/{student_id}", response_model=schemas.Student)
async def read_student(*, db: AsyncSession = Depends(get_db), student_id: uuid.UUID):
    db_student = await crud.get_student(db=db, student_id=student_id)
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")
    return db_student


@router.patch("/{student_id}", response_model=schemas.Student)
async def update_student(
    *,
    db: AsyncSession = Depends(get_db),
    student_id: uuid.UUID,
    student_in: schemas.StudentUpdate,
):
    db_student = await crud.get_student(db=db, student_id=student_id)
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")

    try:
        return await crud.update_student(
            db=db, db_student=db_student, student_in=student_in
        )
    except StudentAlreadyExists as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/{student_id}", response_model=schemas.Student)
async def delete_student(
    *,
    db: AsyncSession = Depends(get_db),
    student_id: uuid.UUID,
):
    db_student = await crud.get_student(db=db, student_id=student_id)
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")
    return await crud.delete_student(db=db, student_id=student_id)
