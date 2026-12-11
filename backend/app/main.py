
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.supabase_client import supabase
from app.routes.leads import router as leads_router
from app.routes.sales_reps import router as sales_reps_router
from app.routes.approvals import router as approvals_router

app = FastAPI(
    title="LeadPilot AI API",
    description="AI-powered Sales Lead Management Agent",
    version="1.0.0"
)
# Allow the React frontend to communicate with our backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://your-project.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(leads_router)
app.include_router(sales_reps_router)
app.include_router(approvals_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to LeadPilot AI Backend"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


from fastapi import HTTPException
import asyncio

@app.get("/health/supabase")
def check_supabase():

    try:
        if supabase:
            return {
                "status": "connected",
                "message": "Supabase client initialized successfully!"
            }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }