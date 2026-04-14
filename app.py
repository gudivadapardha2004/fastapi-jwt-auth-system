from fastapi import FastAPI,HTTPException,Depends
from auth import create_access_token, get_current_user
from database import session,engine
import database_models
from models import Employee,CreateEmployee,Login
from utils import hash_password,verify_password
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
import uuid

id=str(uuid.uuid4())
app=FastAPI()

database_models.Base.metadata.create_all(bind=engine)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_db():
    db=session()
    try:
        yield db
    finally:
        db.close()

def require_admin(user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user

# @app.post("/login")
# def login(form_data:OAuth2PasswordRequestForm = Depends(),
#     db: Session = Depends(get_db)):
#     db_user=db.query(database_models.Employee).filter(database_models.Employee.name==form_data.name).first()

#     if not db_user:
#         raise HTTPException(status_code=404,detail="Employee Not Found")
    
#     if not verify_password(form_data.password,db_user.password):
#         raise HTTPException(status_code=401,detail="Invalid Password")
    
#     token=create_access_token({"sub": db_user.id,"role": db_user.role})

#     return {
#         "access_token": token,
#         "token_type": "bearer"
#     }
@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    try:
        user = db.query(database_models.Employee).filter(
            database_models.Employee.name == form_data.username
        ).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if not verify_password(form_data.password, user.password):
            raise HTTPException(status_code=401, detail="Invalid password")

        token = create_access_token({
            "sub": user.id,
            "role": user.role
        })

        return {
            "access_token": token,
            "token_type": "bearer"
        }

    except Exception as e:
        print("LOGIN ERROR:", e)   # 🔥 VERY IMPORTANT
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/protected")
def protected(user_id: str = Depends(get_current_user)):
    return {
        "message": "Authorized",
        "user_id": user_id
    }

@app.get("/")
def greet():
    return "Welcome Employee"

@app.get("/employees")
def get_all_employees(db:Session=Depends(get_db),user=Depends(get_current_user)):
    if user["role"]!="admin":
        raise HTTPException(status_code=403,detail="Only Admin can access")
    db_users=db.query(database_models.Employee).all()
    return db_users

@app.get("/employee/{id}")
def get_employee_by_id(id:str,db:Session=Depends(get_db),user=Depends(get_current_user)):
    if user["role"]!="admin":
        raise HTTPException(status_code=403,detail="Only Admin Can Access")
    
    db_user=db.query(database_models.Employee).filter(database_models.Employee.id==id).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="Student Not Found")
    
    return db_user



# @app.post("/employee")
# def create_employee(employee:CreateEmployee,db:Session=Depends(get_db)):
#     hashed=hash_password(employee.password)
#     new_employee=database_models.Employee(
#         name=employee.name,
#         age=employee.age,
#         salary=employee.salary,
#         password=hashed,
#         role=employee.role
#     )
#     db.add(new_employee)
#     db.commit()
#     db.refresh(new_employee)

#     return new_employee

# @app.post("/employee")
# def create_employee(emp: CreateEmployee, db: Session = Depends(get_db)):
#     print(hash_password("test"))
#     new_emp = database_models.Employee(
#         name=emp.name,
#         age=emp.age,
#         salary=emp.salary,
#         password=hash_password(emp.password),  # 🔐
#         role=emp.role   # 👑
#     )

#     db.add(new_emp)
#     db.commit()
#     db.refresh(new_emp)

#     return new_emp

@app.post("/employee")
def create_employee(emp: CreateEmployee, db: Session = Depends(get_db)):
    try:
        new_emp = database_models.Employee(
            name=emp.name,
            age=emp.age,
            salary=emp.salary,
            password=hash_password(emp.password),
            role=emp.role
        )

        db.add(new_emp)
        db.commit()
        db.refresh(new_emp)

        return new_emp

    except Exception as e:
        print("ERROR:", e)   # 🔥 IMPORTANT
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/employee/{id}")
def update_employee(id: str, employee: CreateEmployee, db: Session = Depends(get_db),user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Only Admin Can Access")
    
    db_employee = db.query(database_models.Employee).filter(database_models.Employee.id == id).first()
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    hashed = hash_password(employee.password)
    db_employee.name = employee.name
    db_employee.age = employee.age
    db_employee.salary = employee.salary
    db_employee.password = hashed
    db_employee.role = employee.role

    db.commit()
    db.refresh(db_employee)
    return db_employee

# @app.patch("/employee/{id}")
# def patch_employee(id:str,employee:CreateEmployee,db:Session=Depends(get_db),user=Depends(get_current_user)):
#     if user["role"]!="admin":
#         raise HTTPException(status_code=403,detail="Only Admin Can Access")
    
#     db_employee=db.query(database_models.Employee).filter(database_models.Employee.id==id).first()
#     if not db_employee:
#         raise HTTPException(status_code=404,detail="Employee Not Found")
    
#     if employee.name:
#         db_employee.name=employee.name
#     if employee.age:
#         db_employee.age=employee.age
#     if employee.salary:
#         db_employee.salary=employee.salary
#     if employee.password:
#         hashed=hash_password(employee.password)
#         db_employee.password=hashed
#     if employee.role:
#         db_employee.role=employee.role

#     db.commit()
#     db.refresh(db_employee)
#     return db_employee

@app.patch("/employee/{id}")
def patch_employee(
    id: str,
    name: str = None,
    age: int = None,
    salary: int = None,
    password: str = None,
    db: Session = Depends(get_db)
):
    db_user = db.query(database_models.Employee).filter(database_models.Employee.id == id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Employee Not Found")
    if name is not None:
        db_user.name = name
    if age is not None:
        db_user.age = age
    if salary is not None:
        db_user.salary = salary
    if password is not None:
        hashed = hash_password(password)
        db_user.password = hashed

    db.commit()
    db.refresh(db_user)
    return db_user

@app.delete("/employee/{id}")
def delete_employee(id:str,db:Session=Depends(get_db)):
    db_employee=db.query(database_models.Employee).filter(database_models.Employee.id==id).first()
    if not db_employee:
        raise HTTPException(status_code=404,detail="Employee Not Found")
    
    db.delete(db_employee)
    db.commit()

    return {"message": "Employee Deleted"}

