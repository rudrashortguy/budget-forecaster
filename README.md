# Budget Forecaster

Upload CSV transaction history, manage transactions via CRUD API, and get linear-regression spending forecasts.

## Forecasting Algorithm

Uses **ordinary least squares linear regression** (`sklearn.linear_model.LinearRegression`):

1. Transaction timestamps are converted to Unix timestamps (predictor `X`).
2. Transaction amounts become the target `y`.
3. `LinearRegression` fits `y = mx + b` where `x` = timestamp, `y` = predicted amount.
4. Future dates are fed into the model to produce predicted daily amounts.

**Limitation:** A single linear trend is naive — it does not capture seasonality or weekly cycles. For production use, consider ARIMA or Prophet.

## API

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/upload` | Upload CSV with `date,description,amount,category` columns |
| `GET` | `/api/forecast?days=30` | Get linear regression forecast |
| `GET` | `/api/transactions?category=housing` | List transactions (optional filter) |
| `POST` | `/api/transactions` | Create a transaction |
| `PUT` | `/api/transactions/{id}` | Update a transaction |
| `DELETE` | `/api/transactions/{id}` | Delete a transaction |

## Run

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8004
```
