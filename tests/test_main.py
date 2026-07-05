import pytest
from httpx import AsyncClient, ASGITransport
import sys
sys.path.insert(0, "backend")
from main import app, transactions


@pytest.mark.asyncio
async def test_health():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_upload_csv():
    transactions.clear()
    csv_content = "date,description,amount,category\n2024-01-01,Salary,5000,income\n2024-01-02,Rent,-1500,housing\n"
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.post("/api/upload", files={"file": ("data.csv", csv_content, "text/csv")})
    assert r.status_code == 200
    data = r.json()
    assert data["uploaded"] == 2
    assert data["total"] == 2


@pytest.mark.asyncio
async def test_crud():
    transactions.clear()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.post("/api/transactions", json={"date": "2024-01-01", "description": "Test", "amount": 100.0, "category": "misc"})
    assert r.status_code == 200
    assert r.json()["id"] == 0

    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.get("/api/transactions")
    assert len(r.json()) == 1

    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.put("/api/transactions/0", json={"date": "2024-01-01", "description": "Updated", "amount": 200.0, "category": "misc"})
    assert r.json()["description"] == "Updated"

    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.delete("/api/transactions/0")
    assert r.json()["deleted"]["id"] == 0

    transactions.clear()


@pytest.mark.asyncio
async def test_forecast_needs_data():
    transactions.clear()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.get("/api/forecast")
    assert r.status_code == 400
