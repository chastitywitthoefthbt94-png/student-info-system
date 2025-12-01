from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
import os
import logging
import fastapi_cdn_host
from app.database import get_db, engine, Base
from app.models.student import Student

# 创建FastAPI实例
app = FastAPI(
    title="学生信息管理系统",
    description="用于管理学生信息的API服务",
    version="1.0.0"
)

fastapi_cdn_host.patch_docs(app)
# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 定义请求模型
class StudentCreate(BaseModel):
    name: str
    student_id: str
    age: int
    gender: str
    class_name: str
    score: float

class StudentUpdate(BaseModel):
    name: str | None = None
    student_id: str | None = None
    age: int | None = None
    gender: str | None = None
    class_name: str | None = None
    score: float | None = None

# 初始化数据库表
@app.on_event("startup")
async def init_db():
    # 只创建表（如果不存在），保留现有数据
    async with engine.begin() as conn:
        # 创建所有表（如果不存在），不会删除现有表
        await conn.run_sync(Base.metadata.create_all)
    print("数据库表结构检查/创建完成，保留现有数据")

# 简单的根路径路由
@app.get("/")
async def root():
    return {"message": "学生信息管理系统API服务正在运行"}

# 健康检查路由
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# 使用数据库的学生路由
@app.post("/api/students")
async def create_student(student: StudentCreate, db: AsyncSession = Depends(get_db)):
    db_student = Student(**student.dict())
    db.add(db_student)
    await db.commit()
    await db.refresh(db_student)
    return db_student

@app.get("/api/students")
async def get_students(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Student))
    students = result.scalars().all()
    return students

@app.put("/api/students/{student_id}")
async def update_student(student_id: int, student: StudentUpdate, db: AsyncSession = Depends(get_db)):
    # 查询学生
    result = await db.execute(select(Student).where(Student.id == student_id))
    db_student = result.scalar_one_or_none()
    
    if not db_student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    # 更新学生信息
    update_data = student.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_student, field, value)
    
    await db.commit()
    await db.refresh(db_student)
    return db_student

@app.delete("/api/students/{student_id}")
async def delete_student(student_id: int, db: AsyncSession = Depends(get_db)):
    # 查询学生
    result = await db.execute(select(Student).where(Student.id == student_id))
    db_student = result.scalar_one_or_none()
    
    if not db_student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    # 删除学生
    await db.delete(db_student)
    await db.commit()
    return {"message": "删除成功"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)