from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import List, Optional

from app.database import get_db
from app.models.student import Student
from app.schemas.student import Student as StudentSchema, StudentCreate, StudentUpdate

router = APIRouter()

@router.post("/", response_model=StudentSchema)
async def create_student(student: StudentCreate, db: AsyncSession = Depends(get_db)):
    # 检查学号是否已存在
    result = await db.execute(
        select(Student).where(Student.student_id == student.student_id)
    )
    db_student = result.scalar_one_or_none()
    
    if db_student:
        raise HTTPException(status_code=400, detail="学号已存在")
    
    # 创建新学生
    db_student = Student(**student.dict())
    db.add(db_student)
    await db.commit()
    await db.refresh(db_student)
    return db_student

@router.get("/", response_model=List[StudentSchema])
async def get_students(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(Student)
    
    # 如果提供了搜索条件，添加搜索过滤
    if search:
        search_filter = or_(
            Student.name.contains(search),
            Student.student_id.contains(search),
            Student.class_name.contains(search)
        )
        query = query.where(search_filter)
    
    # 添加分页
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    students = result.scalars().all()
    return students

@router.get("/{student_id}", response_model=StudentSchema)
async def get_student(student_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Student).where(Student.id == student_id)
    )
    db_student = result.scalar_one_or_none()
    
    if not db_student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    return db_student

@router.put("/{student_id}", response_model=StudentSchema)
async def update_student(
    student_id: int,
    student: StudentUpdate,
    db: AsyncSession = Depends(get_db)
):
    # 查找学生
    result = await db.execute(
        select(Student).where(Student.id == student_id)
    )
    db_student = result.scalar_one_or_none()
    
    if not db_student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    # 检查更新的学号是否与其他学生重复
    if student.student_id and student.student_id != db_student.student_id:
        check_result = await db.execute(
            select(Student).where(Student.student_id == student.student_id)
        )
        if check_result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="学号已被使用")
    
    # 更新学生信息
    update_data = student.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_student, field, value)
    
    await db.commit()
    await db.refresh(db_student)
    return db_student

@router.delete("/{student_id}")
async def delete_student(student_id: int, db: AsyncSession = Depends(get_db)):
    # 查找学生
    result = await db.execute(
        select(Student).where(Student.id == student_id)
    )
    db_student = result.scalar_one_or_none()
    
    if not db_student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    # 删除学生
    await db.delete(db_student)
    await db.commit()
    
    return {"message": "学生已删除"}