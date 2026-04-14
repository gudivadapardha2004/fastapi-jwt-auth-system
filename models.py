from typing import Optional

from pydantic import BaseModel

class Employee(BaseModel):
    id:str
    name:str
    age:Optional[int]
    salary:int
    password:str
    role:Optional[str]="user"

class CreateEmployee(BaseModel):
    name:str
    age:Optional[int]
    salary:int
    password:str
    role:Optional[str]="user"

class Login(BaseModel):
    name:str
    password:str
    role:str

