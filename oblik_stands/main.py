from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

# Налаштування БД
SQLALCHEMY_DATABASE_URL = "sqlite:///./stands.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Модель БД (з новими полями по ТЗ)
class StandDB(Base):
    __tablename__ = "stands"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    purpose = Column(Text)
    components = Column(Text)         # НОВЕ: складові компоненти
    instruction = Column(Text)        # НОВЕ: інструкція
    theme = Column(String)
    condition = Column(String)
    availability = Column(String)     # НОВЕ: статус доступності
    responsible = Column(String)

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic моделі
class StandCreate(BaseModel):
    title: str
    purpose: str
    components: str
    instruction: str
    theme: str
    condition: str
    availability: str
    responsible: str

class StandResponse(StandCreate):
    id: int
    class Config:
        orm_mode = True

# Ендпоінти
@app.get("/stands/", response_model=list[StandResponse])
def get_stands(theme: str = None):
    db = SessionLocal()
    if theme:
        stands = db.query(StandDB).filter(StandDB.theme == theme).all()
    else:
        stands = db.query(StandDB).all()
    db.close()
    return stands

@app.post("/stands/", response_model=StandResponse)
def create_stand(stand: StandCreate):
    db = SessionLocal()
    new_stand = StandDB(**stand.dict())
    db.add(new_stand)
    db.commit()
    db.refresh(new_stand)
    db.close()
    return new_stand

# НОВЕ: Ендпоінт для редагування
@app.put("/stands/{stand_id}", response_model=StandResponse)
def update_stand(stand_id: int, stand: StandCreate):
    db = SessionLocal()
    db_stand = db.query(StandDB).filter(StandDB.id == stand_id).first()
    if not db_stand:
        db.close()
        raise HTTPException(status_code=404, detail="Стенд не знайдено")
    
    for key, value in stand.dict().items():
        setattr(db_stand, key, value)
    
    db.commit()
    db.refresh(db_stand)
    db.close()
    return db_stand

@app.delete("/stands/{stand_id}")
def delete_stand(stand_id: int):
    db = SessionLocal()
    stand = db.query(StandDB).filter(StandDB.id == stand_id).first()
    if stand:
        db.delete(stand)
        db.commit()
    db.close()
    return {"message": "Видалено"}