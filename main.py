from fastapi import FastAPI
from pydantic import BaseModel
import json
import os


app = FastAPI()

# File Storage
FILE = "employees.json"

# Request Body-model
class Employee(BaseModel):
    name : str
    age : int
    designation : str

# Load existing Data on Start-up
def load_data():
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            return json.load(f)
    return []

employees = load_data()


#Post API using Request Body

@app.post("/employee")
def create_employee(emp : Employee):
    employees.append(emp.model_dump())

    with open(FILE, "w") as f:
        json.dump(employees, f)

    return {
        "message" : "Employee added successfully",
        "data" : emp
    }

@app.get("/employee")
def get_employees():
    return employees

@app.put("/employee/{name}")
def update_employee(name : str, updated_emp: Employee):
    for i in range (len(employees)):
        if employees[i]["name"].lower() == name.lower():
                employees[i] = updated_emp.model_dump()

        # Save updated list to file

        with open (FILE, "w") as f:
            json.dump(employees, f, indent=4)
        
        return{ 
            "message" : "Employee updated Successfully",
            "data" : employees[i]
              }
    return {
        "message" : "Employee not found"
    }