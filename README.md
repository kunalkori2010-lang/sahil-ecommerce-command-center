# E-Commerce Seller Command Center

A working MVP dashboard for online sellers (Amazon / Flipkart / Meesho / Zepto) to track orders, update status, and see profit/loss.

**Flow:** Add Order → Save in PostgreSQL → Update Status → Calculate Profit/Loss → Show Dashboard

## Tech Stack

- **Frontend:** HTML + CSS + JavaScript (`frontend/`)
- **Backend:** FastAPI (`backend/`)
- **Database:** PostgreSQL (`database/`)

## Project Structure

```
sahil-ecommerce-command-center/
├── backend/
│   ├── .env                  # Database connection
│   ├── requirements.txt
│   └── app/
│       ├── main.py           # FastAPI app (registers routers)
│       ├── database.py       # PostgreSQL connection
│       ├── models.py         # SQLAlchemy models
│       ├── schemas.py        # Pydantic schemas
│       ├── routers/
│       │   ├── customers.py
│       │   ├── products.py
│       │   ├── orders.py     # Add/Get/Update/Delete orders + status
│       │   └── dashboard.py  # Analytics summary
│       └── services/
│           └── analytics.py  # Profit/Loss calculation
├── database/
│   ├── schema.sql            # Tables + indexes + view
│   └── sample_data.sql       # 5 customers, 4 products, 30 orders
├── frontend/
│   ├── index.html            # Dashboard
│   ├── orders.html           # Orders table + status update
│   ├── add-order.html        # Add order form
│   ├── script.js
│   └── style.css
└── start.bat                 # One-click run
```

## API Endpoints

| Method | Endpoint               | Description                    |
|--------|------------------------|--------------------------------|
| GET    | `/dashboard`           | Dashboard stats                |
| GET    | `/orders`              | List orders with profit/loss   |
| POST   | `/orders`              | Create order                   |
| PUT    | `/orders/{id}/status`  | Update order status            |
| GET    | `/orders/{id}/history` | Order event history            |
| GET/POST | `/customers`        | List / create customers        |
| GET/POST | `/products`         | List / create products         |

API docs: http://127.0.0.1:8000/docs

## How to Run

### Option 1 — One-click
Double-click `start.bat`. It creates the venv, installs deps, creates the database, loads sample data, starts the backend, and opens the dashboard.

### Option 2 — Manual

1. **Setup database** (once):
   ```sql
   -- run in pgAdmin/psql as postgres user
   CREATE DATABASE ecommerce_command_center;
   -- then run database/schema.sql
   -- then run database/sample_data.sql
   ```

2. **Install backend deps:**
   ```bash
   py -3.11 -m venv backend/.venv
   backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
   ```

3. **Start backend:**
   ```bash
   backend/.venv/Scripts/python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
   ```

4. **Open frontend:** open `frontend/index.html` in a browser.

## Database Connection

`backend/.env`:
```
DATABASE_URL=postgresql://postgres:2502@localhost:5432/ecommerce_command_center
```
Update this file if your PostgreSQL password/port differs.

## Sample Data (30 orders)

| Status     | Count |
|------------|-------|
| DELIVERED  | 21    |
| RETURNED   | 3     |
| RTO        | 4     |
| CANCELLED  | 2     |

## Profit / Loss Logic

- **DELIVERED:** `selling_price - cost_price - shipping_cost - other_cost`
- **RTO / RETURNED:** `-(shipping_cost + rto_cost + other_cost)` (product cost not lost — assumed reusable)
- **CANCELLED:** `-other_cost`
- **Active orders:** `0`
