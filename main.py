from fastapi import FastAPI, Depends, File, UploadFile, Form, HTTPException
from sqlalchemy.orm import Session
from database import engine, Base, SessionLocal
import crud, models, schemas
import os

Base.metadata.create_all(bind=engine)
app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Users
@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    return crud.create_user(db=db, user=user)

@app.get("/users/", response_model=list[schemas.User])
def read_users(db: Session = Depends(get_db)):
    return crud.get_users(db)

# Schedules
@app.post("/schedules/", response_model=schemas.Schedule)
def create_schedule(schedule: schemas.ScheduleCreate, db: Session = Depends(get_db)):
    return crud.create_schedule(db=db, schedule=schedule)

@app.get("/schedules/", response_model=list[schemas.Schedule])
def read_schedules(db: Session = Depends(get_db)):
    return crud.get_schedules(db)

# Inspections
@app.post("/inspections/", response_model=schemas.InspectionResult)
def create_inspection(result: schemas.InspectionResultCreate, db: Session = Depends(get_db)):
    return crud.create_inspection_result(db, result)

@app.get("/inspections/", response_model=list[schemas.InspectionResult])
def read_inspections(db: Session = Depends(get_db)):
    return crud.get_inspection_results(db)

@app.post("/upload_photo/")
def upload_photo(
    inspection_id: int = Form(...),
    block: str = Form(...),
    item: str = Form(...),
    file: UploadFile = File(...),
    comment: str = Form(""),
    db: Session = Depends(get_db)
):
    # путь к файлу
    dir_path = f"photos/inspection_{inspection_id}/{block}/"
    os.makedirs(dir_path, exist_ok=True)
    file_path = os.path.join(dir_path, file.filename)
    with open(file_path, "wb") as f:
        f.write(file.file.read())
    
    # ищем блоковый пункт
    db_block_item = db.query(models.InspectionBlockItem).filter_by(
        inspection_id=inspection_id, block=block, item=item
    ).first()
    
    if not db_block_item:
        raise HTTPException(status_code=404, detail="Block item not found")
    
    # создаем фото
    photo = crud.create_photo(
        db, 
        block_item_id=db_block_item.id,
        file_path=file_path,
        comment=comment
    )
    return {"file_path": file_path, "id": photo.id}


@app.post("/checklists/", response_model=schemas.ChecklistTemplate)
def create_checklist(template: schemas.ChecklistTemplateCreate, db: Session = Depends(get_db)):
    return crud.create_checklist(db, template)

@app.get("/checklists/", response_model=list[schemas.ChecklistTemplate])
def get_checklists(db: Session = Depends(get_db)):
    return crud.get_checklists(db)