from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Float
from pydantic import BaseModel
from typing import Optional , Any

Base = declarative_base()

class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    dish_code = Column(String(50), unique=True, nullable=False, index=True)
    dish_name = Column(String(100), nullable=False)
    calorie_count = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    status = Column(String(30), default="AVAILABLE", nullable=False)
    
# clss repoint 
class ApiRepoint(BaseModel):
    status_code : int 
    message : str 
    data : Optional[Any] = None 
    error : Optional[Any] = None 
    timestamp : str 
    path : str                                                          
    
# format dữ liệu trả về 
class RepointItem(BaseModel):
    dish_code : str 
    dish_name : str
    calorie_count : int 
    price : float
    status : str
    
    class Config : 
        from_attributes = True 