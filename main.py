from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from database import engine
from models import Base
Base.metadata.create_all(bind=engine)
from models import Employee
from database import SessionLocal
from models import Item

app = FastAPI()


class EmployeeSignupDetails(BaseModel):
    employee_name : str
    employee_gmail : str
    employee_code : int
    password : str

class EmployeeLoginDetail(BaseModel):
    employee_gmail : str
    password : str

class Items(BaseModel):
    item_id : int
    item_code : str
    item_name : str
    item_type : str
    item_quantity : int
    item_location : str

#Showing message to enter IMS succssfully
@app.get("/")
def home():
    return {"message": "Inventory Management System"}


# Signup Api
@app.post("/employee_info")
def signup_info(employee: EmployeeSignupDetails):

    db = SessionLocal()
    existing_employee = db.query(Employee).filter(
        (Employee.employee_code == employee.employee_code) |
        (Employee.employee_gmail == employee.employee_gmail)
    ).first()

    if existing_employee:
        return {"message": "Employee already registered"}
    
    try:
        new_employee = Employee(
            employee_name=employee.employee_name,
            employee_gmail=employee.employee_gmail,
            employee_code=employee.employee_code,
            password=employee.password
        )

        db.add(new_employee)
        db.commit()

    except IntegrityError:
        db.rollback()
        return {"message": "Duplicate entry error"}

    finally:
        db.close()

    return {"message": "Employee added successfully"}



#Login Api
@app.post("/login")
def login_info(employee: EmployeeLoginDetail):

    db = SessionLocal()

    user = db.query(Employee).filter(
        Employee.employee_gmail == employee.employee_gmail,
        Employee.password == employee.password
    ).first()

    db.close()

    if user:
        return {"message": "Employee login successfully"}
    
    return {"message": "You entered wrong email or password"}



#Add Item Api
@app.post("/items")
def item_add(item : Items):
  
  db = SessionLocal()
  existing_item = db.query(Item).filter(
      (Item.item_code == item.item_code) |
    (Item.item_name == item.item_name)
    ).first()
  
  if existing_item:
    return {"message": "This item is already exist"}
  try:
        new_item = Item(
            item_id=item.item_id,
            item_code=item.item_code,
            item_name=item.item_name,
            item_type=item.item_type,
            item_quantity=item.item_quantity,
            item_location=item.item_location
        )

        db.add(new_item)
        db.commit()
  except IntegrityError:
    db.rollback()
    return {"message": "Duplicate entry error"}
  
  finally:
    db.close()
  return {"message": "Item added successfully"}
  

#Get all the Items Api
@app.get("/items")
def get_all_items():

    db = SessionLocal()
    items = db.query(Item).all()
    db.close()

    return items


#Get specific Item Api
@app.get("/items/name/{item_name}")
def find_item(item_name: str):

    db = SessionLocal()
    item = db.query(Item).filter(
        Item.item_name == item_name).first()

    db.close()

    if item:
        return item
    else:
        return {"message": "Item not found"}

class IssueItem(BaseModel):
    item_name : str
    item_code: str
    quantity: int

#APi for issue the item
@app.post("/items/issue")
def issue_item(data: IssueItem):

    db = SessionLocal()
    item = db.query(Item).filter(Item.item_code == data.item_code).first()

    if not item:
        db.close()
        return {"message": "Item not found"}

    if item.item_quantity >= data.quantity:
        item.item_quantity -= data.quantity
        db.commit()
        db.close()
        return {"message": "Item issued successfully"}

    db.close()
    return {"message": "Not enough stock"}

#APi for update the item
@app.put("/items/{item_code}")
def update_item(item_code: str, quantity: int):

    db = SessionLocal()
    item = db.query(Item).filter(Item.item_code == item_code).first()

    if item:
        item.item_quantity = quantity
        db.commit()
        db.close()
        return {"message": "Item updated successfully"}

    db.close()
    return {"message": "Item not found"}

@app.get("/items/low-stock")
def low_stock():

    db = SessionLocal()
    low_items = db.query(Item).filter(Item.item_quantity <= 5).all()
    db.close()
    return low_items




