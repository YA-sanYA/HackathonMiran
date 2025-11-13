from pydantic import BaseModel
from datetime import date, datetime
from typing import List, Optional

# Пользователи
class UserBase(BaseModel):
    first_name: str
    last_name: str
    role: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int

    class Config:
        orm_mode = True

# Расписание
class ScheduleBase(BaseModel):
    date: date
    area: str

class ScheduleCreate(ScheduleBase):
    inspector_id: int

class Schedule(ScheduleBase):
    id: int
    inspector: User

    class Config:
        orm_mode = True

class PhotoBase(BaseModel):
    file_path: str
    comment: Optional[str] = None

class PhotoCreate(PhotoBase):
    pass

class Photo(PhotoBase):
    id: int
    class Config:
        orm_mode = True

# Пункты чек-листа
class InspectionBlockItemBase(BaseModel):
    block: str
    item: str
    passed: bool
    comment: Optional[str] = None

class InspectionBlockItemCreate(InspectionBlockItemBase):
    photos: Optional[List[PhotoCreate]] = None  # только если passed=False

class InspectionBlockItem(InspectionBlockItemBase):
    id: int
    photos: List[Photo] = []
    class Config:
        orm_mode = True

# Результаты проверок
class InspectionResultBase(BaseModel):
    location: str
    final_score: int
    final_comment: Optional[str] = None

class InspectionResultCreate(InspectionResultBase):
    inspector_id: int
    blocks: List[InspectionBlockItemCreate]

class InspectionResult(InspectionResultBase):
    id: int
    timestamp: datetime
    inspector: User
    blocks: List[InspectionBlockItem]

    class Config:
        orm_mode = True

class ChecklistItemBase(BaseModel):
    text: str
    is_required: bool = True
    weight: int = 1

class ChecklistItemCreate(ChecklistItemBase):
    pass

class ChecklistItem(ChecklistItemBase):
    id: int
    class Config:
        orm_mode = True

class ChecklistBlockBase(BaseModel):
    name: str

class ChecklistBlockCreate(ChecklistBlockBase):
    items: List[ChecklistItemCreate]

class ChecklistBlock(ChecklistBlockBase):
    id: int
    items: List[ChecklistItem]
    class Config:
        orm_mode = True

class ChecklistTemplateBase(BaseModel):
    name: str
    description: Optional[str] = None

class ChecklistTemplateCreate(ChecklistTemplateBase):
    blocks: List[ChecklistBlockCreate]

class ChecklistTemplate(ChecklistTemplateBase):
    id: int
    blocks: List[ChecklistBlock]
    class Config:
        orm_mode = True