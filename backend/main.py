import csv
import io
from datetime import datetime, timedelta
from typing import Optional
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import numpy as np

app = FastAPI(title="budget-forecaster")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

transactions: list[dict] = []


@app.get("/health")
async def health():
    return {"status": "ok", "project": "budget-forecaster"}


class Transaction(BaseModel):
    id: Optional[int] = None
    date: str
    description: str
    amount: float
    category: str


@app.post("/api/upload")
async def upload_csv(file: UploadFile = File(...)):
    content = (await file.read()).decode()
    reader = csv.DictReader(io.StringIO(content))
    required = {"date", "description", "amount", "category"}
    if not required.issubset(reader.fieldnames or []):
        raise HTTPException(400, f"CSV must have columns: {required}")
    count = 0
    for row in reader:
        transactions.append({
            "id": len(transactions),
            "date": row["date"],
            "description": row["description"],
            "amount": float(row["amount"]),
            "category": row["category"],
        })
        count += 1
    return {"uploaded": count, "total": len(transactions)}


@app.get("/api/forecast")
async def forecast(days: int = 30):
    if len(transactions) < 2:
        raise HTTPException(400, "Need at least 2 transactions for a forecast")

    dates = []
    amounts = []
    for t in transactions:
        try:
            dt = datetime.strptime(t["date"], "%Y-%m-%d").timestamp()
            dates.append(dt)
            amounts.append(t["amount"])
        except ValueError:
            continue

    if len(dates) < 2:
        raise HTTPException(400, "Need at least 2 valid date-parsed transactions")

    X = np.array(dates).reshape(-1, 1)
    y = np.array(amounts)

    from sklearn.linear_model import LinearRegression
    model = LinearRegression()
    model.fit(X, y)

    last_date = datetime.fromtimestamp(max(dates))
    future_dates = [last_date + timedelta(days=i) for i in range(1, days + 1)]
    future_ts = np.array([d.timestamp() for d in future_dates]).reshape(-1, 1)
    predictions = model.predict(future_ts)

    result = []
    for d, p in zip(future_dates, predictions):
        result.append({"date": d.strftime("%Y-%m-%d"), "predicted_amount": round(float(p), 2)})

    return {
        "forecast": result,
        "model": {"slope": round(float(model.coef_[0]), 4), "intercept": round(float(model.intercept_), 4)},
        "total_transactions": len(transactions),
    }


@app.get("/api/transactions")
async def list_transactions(category: Optional[str] = None):
    if category:
        return [t for t in transactions if t["category"] == category]
    return transactions


@app.post("/api/transactions")
async def create_transaction(tx: Transaction):
    tx.id = len(transactions)
    transactions.append(tx.model_dump())
    return tx


@app.put("/api/transactions/{tx_id}")
async def update_transaction(tx_id: int, tx: Transaction):
    for i, t in enumerate(transactions):
        if t["id"] == tx_id:
            transactions[i] = tx.model_dump()
            transactions[i]["id"] = tx_id
            return transactions[i]
    raise HTTPException(404, "Transaction not found")


@app.delete("/api/transactions/{tx_id}")
async def delete_transaction(tx_id: int):
    for i, t in enumerate(transactions):
        if t["id"] == tx_id:
            return {"deleted": transactions.pop(i)}
    raise HTTPException(404, "Transaction not found")
