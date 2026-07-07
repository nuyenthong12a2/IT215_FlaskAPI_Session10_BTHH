from fastapi import FastAPI,HTTPException , status,Depends 
from pydantic import BaseModel 
from sqlalchemy import create_engine ,Column,Integer,String 
from sqlalchemy.orm import declarative_base,sessionmaker,Session 

DB_URL = "mysql+pymysql://root:123456@localhost:3306/ecommerce_db"
engine= create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base = declarative_base()

class ShipmentModel(Base):
    __tablename__="shipments"
    id= Column(Integer,primary_key=True)
    tracking_number = Column(String(50),unique=True,nullable=True)
    status = Column(String(50),default="PREPARING")
    
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Bài tập tổng hợp Session 10")

def get_db():
    db = SessionLocal()
    try:
        yield db 
    finally:
        db.close()
class ShipmentCreate(BaseModel):
    tracking_number :str 

@app.post("/shipments",status_code=status.HTTP_201_CREATED)
def create_shipment(shipment_in:ShipmentCreate,db:Session=Depends(get_db)):
    check_shipment = db.query(ShipmentModel).filter(
        ShipmentModel.tracking_number == shipment_in.tracking_number
    ).first()
    new_shipment = ShipmentModel(tracking_number = shipment_in.tracking_number)
    db.add(new_shipment)
    db.commit()
    db.refresh(new_shipment)
    return{
        "message":"Đăng ký vận đơn thành công",
        "data":{
            "id":new_shipment.id,
            "tracking_number":new_shipment.tracking_number,
            "status":new_shipment.status
        }
    }
@app.get("/shipments",status_code=status.HTTP_200_OK)
def get_all_shipments(db:Session=Depends(get_db)):
    shipments = db.query(ShipmentModel).all()
    return{
        "total":len(shipments),
        "shipments":shipments
    }   