from database import Base
import uuid
from sqlalchemy import Column,Integer,String

class Employee(Base):
    __tablename__="employee"

    id=Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    name=Column(String(50))
    age=Column(Integer)
    salary=Column(Integer)
    password=Column(String(100))
    role=Column(String(5))