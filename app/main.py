import uvicorn, os
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from utils.log_config import setup_logging
from utils.log_config import logger
from api.routes.cr_assistance_endpoints import router as cr_assistance_router 
from dotenv import load_dotenv

# Initialize logging configuration
setup_logging()
load_dotenv()

#Creating FastAPI application instance
app = FastAPI(title="Change Request Assistance API",
              description="API for automating the CAB reports for Change Requests",
              version="1.0.0")

app.add_middleware(CORSMiddleware, allow_origins=["https://localhost:4200"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
#Include routes for CR assistance API
app.include_router(cr_assistance_router, prefix="/api/cab-assistant")

@app.get("/health", tags=["Health Check"])
async def health_check():
    '''Health check end point to confirm service is running'''
    return {"status": "ok"}

if __name__== "__main__":
    logger.info("Starting application")
    uvicorn.run("main:app",port=8000,reload=True)