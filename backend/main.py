from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import users, orders, returns, admin

app = FastAPI(
    title="Myntra AI Return Fraud Detection",
    description="Multi-Agent AI system for detecting fraudulent returns",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(orders.router)
app.include_router(returns.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {"message": "Myntra AI Return Fraud Detection System - API Running"}


@app.get("/health")
def health():
    return {"status": "healthy"}
