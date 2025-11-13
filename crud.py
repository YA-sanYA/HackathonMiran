from sqlalchemy.orm import Session
from models import User, Schedule, InspectionResult, InspectionBlockItem, Photo
from schemas import UserCreate, ScheduleCreate, InspectionResultCreate, InspectionBlockItemCreate
import models, schemas

# Пользователи
def create_user(db: Session, user: UserCreate):
    db_user = User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_users(db: Session):
    return db.query(User).all()

# Расписание
def create_schedule(db: Session, schedule: ScheduleCreate):
    db_schedule = Schedule(**schedule.dict())
    db.add(db_schedule)
    db.commit()
    db.refresh(db_schedule)
    return db_schedule

def get_schedules(db: Session):
    return db.query(Schedule).all()

# Результаты проверок
def create_inspection_result(db: Session, result: InspectionResultCreate):
    db_result = InspectionResult(
        inspector_id=result.inspector_id,
        location=result.location,
        final_score=result.final_score,
        final_comment=result.final_comment
    )
    db.add(db_result)
    db.commit()
    db.refresh(db_result)

    for block_item in result.blocks:
        db_block = InspectionBlockItem(
            inspection_id=db_result.id,
            block=block_item.block,
            item=block_item.item,
            passed=block_item.passed,
            comment=block_item.comment
        )
        db.add(db_block)
        db.commit()
        db.refresh(db_block)

        if block_item.photos:
            for photo in block_item.photos:
                db_photo = Photo(
                    block_item_id=db_block.id,
                    file_path=photo.file_path,
                    comment=photo.comment
                )
                db.add(db_photo)
    db.commit()
    db.refresh(db_result)
    return db_result

def get_inspection_results(db: Session):
    return db.query(InspectionResult).all()

def create_checklist(db, template: schemas.ChecklistTemplateCreate):
    db_template = models.ChecklistTemplate(
        name=template.name,
        description=template.description
    )
    for block in template.blocks:
        db_block = models.ChecklistBlock(name=block.name)
        for item in block.items:
            db_item = models.ChecklistItem(
                text=item.text,
                is_required=item.is_required,
                weight=item.weight
            )
            db_block.items.append(db_item)
        db_template.blocks.append(db_block)
    db.add(db_template)
    db.commit()
    db.refresh(db_template)
    return db_template


def get_checklists(db):
    return db.query(models.ChecklistTemplate).all()

def create_photo(db: Session, block_item_id: int, file_path: str, comment: str | None = None):
    photo = models.Photo(
        block_item_id=block_item_id,
        file_path=file_path,
        comment=comment
    )
    db.add(photo)
    db.commit()
    db.refresh(photo)
    return photo

def attach_photo_to_inspection_item(db: Session, inspection_id: int, block: str, item: str, photo: models.Photo):
    inspection = db.query(models.InspectionResult).filter(models.InspectionResult.id == inspection_id).first()
    if not inspection:
        return None

    for block_item in inspection.blocks:
        if block_item.block == block and block_item.item == item:
            block_item.photos.append(photo)
            break

    db.commit()
    return inspection
