# 📦 Inventory & Order Management System

A production-ready, fully containerized full-stack application to manage **products, customers, orders, and inventory tracking**.

| Layer | Technology |
|-------|------------|
| Frontend | React 18 (JavaScript) + Nginx |
| Backend | Python 3.12 + FastAPI |
| Database | PostgreSQL 16 |
| Containerization | Docker |
| Orchestration | Docker Compose |

---

## ✨ Features

- **Products** — full CRUD, unique SKU enforcement, stock tracking, low-stock highlighting.
- **Customers** — create / list / delete, unique email enforcement.
- **Orders** — multi-line orders, automatic stock deduction, automatic total calculation, order detail view.
- **Dashboard** — totals for products, customers, orders, and low-stock items.
- Responsive UI, client + server side validation, clear success/error toasts.

---

## 📁 Project Structure

```
inventory-order-management/
├── backend/
│   ├── app/
│   │   ├── database.py        # SQLAlchemy engine/session, DATABASE_URL
│   │   ├── models.py          # Product, Customer, Order, OrderItem
│   │   ├── schemas.py         # Pydantic request/response models
│   │   ├── crud.py            # Business logic + validation
│   │   ├── main.py            # FastAPI app, CORS, routers, dashboard
│   │   └── routers/           # products / customers / orders endpoints
│   ├── requirements.txt
│   ├── Dockerfile             # python:3.12-slim, non-root
│   └── .dockerignore
├── frontend/
│   ├── src/
│   │   ├── api.js             # fetch wrapper (REACT_APP_API_URL)
│   │   ├── App.js             # tab navigation + toasts
│   │   └── components/        # Dashboard, Products, Customers, Orders
│   ├── package.json
│   ├── Dockerfile             # multi-stage node build -> nginx serve
│   ├── nginx.conf             # SPA fallback
│   └── .dockerignore
├── docker-compose.yml         # db + backend + frontend
├── .env.example
└── README.md
```

---

## 🚀 Quick Start (Docker Compose)

The fastest way to run the whole stack locally.

```bash
# 1. Clone and enter the repo
git clone <your-repo-url>
cd inventory-order-management

# 2. Create your env file from the template
cp .env.example .env        # adjust credentials if you like

# 3. Build and start all three services
docker compose up --build
```

Then open:

- **Frontend:** http://localhost:3000
- **Backend API docs (Swagger):** http://localhost:8000/docs
- **Health check:** http://localhost:8000/health

Stop with `Ctrl+C`, and remove containers with `docker compose down` (add `-v` to also wipe the database volume).

---

## 🧪 Local Development (without Docker)

**Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL="postgresql://inventory:change_me_in_prod@localhost:5432/inventory_db"
export CORS_ORIGINS="http://localhost:3000"
uvicorn app.main:app --reload --port 8000
```

**Frontend**
```bash
cd frontend
npm install
REACT_APP_API_URL=http://localhost:8000 npm start
```

---

## 🔌 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/products` | Create a product |
| GET | `/products` | List all products |
| GET | `/products/{id}` | Get product by ID |
| PUT | `/products/{id}` | Update a product |
| DELETE | `/products/{id}` | Delete a product |
| POST | `/customers` | Create a customer |
| GET | `/customers` | List all customers |
| GET | `/customers/{id}` | Get customer by ID |
| DELETE | `/customers/{id}` | Delete a customer |
| POST | `/orders` | Create an order |
| GET | `/orders` | List all orders |
| GET | `/orders/{id}` | Get order by ID |
| DELETE | `/orders/{id}` | Cancel/delete an order |
| GET | `/dashboard` | Summary statistics |
| GET | `/health` | Liveness probe |

### Business Rules & Status Codes
- Product **SKU is unique** → `409 Conflict` on duplicate.
- Customer **email is unique** → `409 Conflict` on duplicate.
- Product **quantity cannot be negative** → `422` (validation) + DB check constraint.
- **Insufficient inventory** blocks order creation → `400 Bad Request`.
- Creating an order **automatically reduces stock** and **computes the total** server-side.
- Validation errors → `422`, missing resources → `404`, successful creates → `201`, deletes → `204`.

---

## ⚙️ Environment Variables

| Variable | Used by | Description |
|----------|---------|-------------|
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | db | PostgreSQL credentials |
| `DATABASE_URL` | backend | SQLAlchemy connection string |
| `CORS_ORIGINS` | backend | Comma-separated allowed frontend origins |
| `REACT_APP_API_URL` | frontend (build-time) | Base URL of the backend API |

> Credentials are **never hardcoded** — all are supplied via environment variables. A named volume (`pgdata`) persists PostgreSQL data.

---

## 🌐 Deployment Guide (Free Tiers)

### 1. Push the backend image to Docker Hub
```bash
cd backend
docker build -t <dockerhub-username>/inventory-backend:latest .
docker login
docker push <dockerhub-username>/inventory-backend:latest
```
> Docker Hub image link: `https://hub.docker.com/r/<dockerhub-username>/inventory-backend`

### 2. Database — Render PostgreSQL (free)
Create a **PostgreSQL** instance on [Render](https://render.com). Copy its **Internal/External Database URL**.

### 3. Backend — Render Web Service
Create a **Web Service** → "Deploy an existing image from a registry" and use
`<dockerhub-username>/inventory-backend:latest` (or connect the GitHub repo and point it at `backend/Dockerfile`).

Set environment variables:
```
DATABASE_URL = <Render PostgreSQL connection string>
CORS_ORIGINS = https://<your-frontend>.vercel.app
```
Render injects `PORT`; the container listens on `8000`, so set the service port to `8000`.
After deploy, the API is at `https://<your-backend>.onrender.com` (check `/health` and `/docs`).

*(Railway or Fly.io work the same way — deploy the same Docker image and set the two env vars.)*

### 4. Frontend — Vercel (or Netlify)
Import the GitHub repo into [Vercel](https://vercel.com):
- **Root Directory:** `frontend`
- **Framework Preset:** Create React App
- **Environment Variable:** `REACT_APP_API_URL = https://<your-backend>.onrender.com`

Deploy → frontend is live at `https://<your-frontend>.vercel.app`.

>  `REACT_APP_API_URL` is inlined at **build time** by Create React App, so set it before/at build and redeploy if it changes. After the frontend URL is known, update the backend's `CORS_ORIGINS` to match.

---

##  Submission Checklist

- [ ] GitHub repository (frontend + backend) — `https://github.com/<you>/inventory-order-management`
- [ ] Docker Hub backend image — `https://hub.docker.com/r/<you>/inventory-backend`
- [ ] Live frontend URL — `https://<your-frontend>.vercel.app`
- [ ] Live backend API URL — `https://<your-backend>.onrender.com`
