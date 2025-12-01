from pydantic import BaseModel
from typing import Optional

# 基础模式，包含所有学生信息的字段
class StudentBase(BaseModel):
    name: str
    student_id: str
    age: int
    gender: str
    class_name: str
    score: float

# 创建学生时使用的模式
class StudentCreate(StudentBase):
    pass

# 更新学生时使用的模式，所有字段可选
class StudentUpdate(BaseModel):
    name: Optional[str] = None
    student_id: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    class_name: Optional[str] = None
    score: Optional[float] = None

# 完整的学生信息模式，包含ID
class Student(StudentBase):
    id: int

    class Config:
        orm_mode = True