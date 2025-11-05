from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.routes import router
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Create FastAPI app
app = FastAPI(
    title="Indian IT Stock Predictor API",
    description="AI-powered stock prediction and analysis platform for Indian IT companies",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router, prefix="/api")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Indian IT Stock Predictor API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "companies": ["Wipro", "Infosys", "Tech Mahindra", "TCS", "HCL Technologies"]
    }

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logging.info("="*60)
    logging.info("Starting Indian IT Stock Predictor API")
    logging.info("API Docs: http://localhost:8000/docs")
    logging.info("Frontend: http://localhost:3000")
    logging.info("="*60)

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logging.info("Shutting down Indian IT Stock Predictor API")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )