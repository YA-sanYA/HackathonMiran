from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

# Пользователи
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String, nullable=False)  # admin, manager, inspector, supervisor

    # связи
    schedules = relationship("Schedule", back_populates="inspector", cascade="all, delete-orphan")
    inspections = relationship("InspectionResult", back_populates="inspector", cascade="all, delete-orphan")


# Расписание проверок
class Schedule(Base):
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, index=True)
    inspector_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(Date, nullable=False)
    area = Column(String, nullable=False)

    inspector = relationship("User", back_populates="schedules")


# Результаты проверок
class InspectionResult(Base):
    __tablename__ = "inspection_results"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    inspector_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    location = Column(String, nullable=False)
    final_score = Column(Integer, nullable=False)
    final_comment = Column(String, nullable=True)

    inspector = relationship("User", back_populates="inspections")
    blocks = relationship("InspectionBlockItem", back_populates="inspection", cascade="all, delete-orphan")

# Пункты чек-листа
class InspectionBlockItem(Base):
    __tablename__ = "inspection_block_items"

    id = Column(Integer, primary_key=True, index=True)
    inspection_id = Column(Integer, ForeignKey("inspection_results.id"))
    block = Column(String, nullable=False)
    item = Column(String, nullable=False)
    passed = Column(Boolean, nullable=False)
    comment = Column(String, nullable=True)

    inspection = relationship("InspectionResult", back_populates="blocks")
    photos = relationship("Photo", back_populates="block_item", cascade="all, delete-orphan")

class Photo(Base):
    __tablename__ = "photos"

    id = Column(Integer, primary_key=True, index=True)
    block_item_id = Column(Integer, ForeignKey("inspection_block_items.id"), nullable=False)
    file_path = Column(String, nullable=False)
    comment = Column(String, nullable=True)

    block_item = relationship("InspectionBlockItem", back_populates="photos")

class ChecklistTemplate(Base):
    __tablename__ = "checklist_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(String, nullable=True)

    blocks = relationship("ChecklistBlock", back_populates="template", cascade="all, delete-orphan")


class ChecklistBlock(Base):
    __tablename__ = "checklist_blocks"

    id = Column(Integer, primary_key=True, index=True)
    template_id = Column(Integer, ForeignKey("checklist_templates.id"), nullable=False)
    name = Column(String, nullable=False)

    template = relationship("ChecklistTemplate", back_populates="blocks")
    items = relationship("ChecklistItem", back_populates="block", cascade="all, delete-orphan")


class ChecklistItem(Base):
    __tablename__ = "checklist_items"

    id = Column(Integer, primary_key=True, index=True)
    block_id = Column(Integer, ForeignKey("checklist_blocks.id"), nullable=False)
    text = Column(String, nullable=False)
    is_required = Column(Boolean, default=True)
    weight = Column(Integer, default=1)

    block = relationship("ChecklistBlock", back_populates="items")