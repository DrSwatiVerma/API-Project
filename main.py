from fastapi import FastAPI
from pydantic import BaseModel
import json
import os
from fastapi.responses import HTMLResponse

app = FastAPI()

FILE = "accounts.json"

# ------------------ MODEL ------------------
class Account(BaseModel):
    name: str
    age: int #New Parameter
    balance: float
    account_type: str

# ------------------ LOAD DATA ------------------
def load_data():
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            return json.load(f)
    return []

accounts = load_data()

# ------------------ SAVE DATA ------------------
def save_data():
    with open(FILE, "w") as f:
        json.dump(accounts, f, indent=4)

# ------------------ HOME ------------------
@app.get("/")
def home():
    return {"message": "Welcome Guest"}

# ------------------ GET ALL ------------------
@app.get("/accounts")
def get_accounts():
    return accounts

# ------------------ POST ------------------
@app.post("/accounts")
def create_account(acc: Account):
    accounts.append(acc.model_dump())
    save_data()   # 🔥 THIS IS CRITICAL

    return {"message": "Account created", "data": acc}

# Path Parameter (Get Single Account)
from fastapi import HTTPException
@app.get ("/accounts/{index}")
def get_account(index: int):                 ##Validate index
    if index < 0 or index >= len(accounts):
        raise HTTPException(status_code= 404, detail="Account not found")
    return accounts[index]

# PUT API (Update using Index)
from fastapi import HTTPException

from fastapi import HTTPException

@app.put("/accounts/{index}")
def update_account(index: int, update_acc: Account):
    
    # Validate index
    if index < 0 or index >= len(accounts):
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Update record
    accounts[index] = update_acc.model_dump()

    # Save data
    save_data()

    return {
        "message": "Account updated successfully",
        "data": accounts[index]
    }

# DELETE API (Using Index)
from fastapi import HTTPException

@app.delete("/accounts/{index}")
def delete_account(index : int):
    
    # Validate Index
    if index < 0 or index >= len(accounts):
        raise HTTPException(status_code= 404,detail= "Account not Found")
    
    # Remove Account
    deleted_account = accounts.pop(index)

    # Save updated file
    save_data()

    return {
        "message": "Account deleted successfully",
        "data": deleted_account
    }



# Creating Bank Transaction Model

class Transaction(BaseModel):
    amount:float

#Deposit API

@app.post("/accounts/{index}/deposit")
def deposit(index : int, txn : Transaction):

    if index < 0 or index >= len (accounts):
        raise HTTPException(status_code= 404, detail="Account not found")
    
    if txn.amount <= 0:
        raise HTTPException(status_code= 400, detail="Amount must be positive")
    
    accounts[index]["balance"] += txn.amount
    save_data()

    return {
        "message": "Amount deposited successfully",
        "balance": accounts[index]["balance"]
    }

# Withdraw API

@app.post("/accounts/{index}/withdraw")
def withdraw(index : int, txn : Transaction):

    if index < 0 or index >= len (accounts):
        raise HTTPException(status_code= 404, detail="Account not found")
    
    if txn.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    
    if txn.amount > accounts[index]["balance"]:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    accounts[index]["balance"] -= txn.amount
    save_data()

    return {
        "message" : "Amount withdrawn successfully",
        "balance" : accounts[index]["balance"]
    }



# Add Query parameter


@app.get("/search")
def search_accounts(age: int = None, account_type: str = None):
    result = accounts

    if age is not None:
        result = [acc for acc in result if acc["age"] == age]

    if account_type is not None:
        result = [
            acc for acc in result
            if acc["account_type"].lower() == account_type.lower()
        ]

    return result

# ADD UI API
@app.get("/ui/accounts", response_class=HTMLResponse)
def view_accounts():

    html = """
    <html>
        <head>
            <title>Accounts</title>
        </head>
        <body>
            <h2>Bank Accounts</h2>
            <button onclick="location.reload()">Refresh</button>
            <br><br>
            <table border="1" cellpadding="10">
                <tr>
                    <th>Index</th>
                    <th>Name</th>
                    <th>Age</th>
                    <th>Balance</th>
                    <th>Account Type</th>
                </tr>
    """

    for i, acc in enumerate(accounts):
        html += f"""
        <tr>
            <td>{i}</td>
            <td>{acc['name']}</td>
            <td>{acc['age']}</td>
            <td>{acc['balance']}</td>
            <td>{acc['account_type']}</td>
        </tr>
        """

    html += """
            </table>
        </body>
    </html>
    """

    return html

# Connecting with CLoud data using G-sheet

import pandas as pd

@app.get("/sheet-accounts")
def get_sheet_accounts():
    url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vSR_ztCEDomR_Y-Rc7sLL624LGrnamT2EjKYBWqLTMnjlNPB6FZJKdvf71jlgmDQWE-jMgWJjGu6vyy/pub?gid=0&single=true&output=csv"
    df = pd.read_csv(url)
    return df.to_dict(orient="records")


# Azure integration Endpoint

import requests

@app.get("/azure_demo")
def azure_demo():
    url = "https://jsonplaceholder.typicode.com/posts"  #Replace it with Azure API if available

    response = requests.get(url)
    try:
        response = requests.get(url, timeout=5)

        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="External API failed")

        return {
            "message": "Data fetched from cloud API",
            "status": response.status_code,
            "data": response.json()
        }
    
    except Exception as e:
        return {
            "message" : "External API not reachable",
            "error" : str(e)
        }