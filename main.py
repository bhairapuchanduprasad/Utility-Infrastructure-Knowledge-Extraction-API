from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import uvicorn
import sys
import os
from datetime import datetime

# Add src directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import API router
from src.api import router

# Create FastAPI application instance
app = FastAPI(
    title="Utility Infrastructure Knowledge Extraction API",
    description="""
    A REST API for processing and querying utility infrastructure data including 
    equipment inventory and maintenance logs. Built for energy sector companies 
    to digitize and extract knowledge from infrastructure reports.
    
    ## Features
    - Equipment data management and filtering
    - Maintenance log tracking and analysis  
    - Cross-data search capabilities
    - Entity relationship mapping
    - Summary statistics and reporting
    - Individual equipment detail views
    
    ## Data Sources
    - Equipment inventory (CSV format)
    - Maintenance logs (JSON format)
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# Include API router
app.include_router(router, tags=["Utility Data API"])

# Root endpoint
@app.get("/", 
         summary="API Root",
         description="Welcome endpoint with API information and available routes")
def read_root():
    """
    Root endpoint providing API welcome message and basic information.
    
    Returns:
        JSON response with API welcome message and available endpoints
    """
    return {
        "message": "Welcome to Utility Infrastructure Knowledge Extraction API",
        "version": "1.0.0",
        "description": "REST API for utility equipment and maintenance data",
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc"
        },
        "available_endpoints": {
            "equipment": "/api/equipment",
            "maintenance": "/api/maintenance", 
            "search": "/api/search?query=<term>",
            "locations": "/api/locations",
            "technicians": "/api/technicians",
            "relationships": "/api/relationships",
            "summary": "/api/summary",
            "equipment_detail": "/api/equipment/{equipment_id}",
            "health": "/health"
        },
        "sample_queries": {
            "get_all_equipment": "/api/equipment",
            "filter_active_equipment": "/api/equipment?status=Active",
            "search_transformers": "/api/search?query=transformer",
            "get_maintenance_for_equipment": "/api/maintenance?equipment_id=EQ001",
            "filter_by_technician": "/api/maintenance?technician=John Smith"
        },
        "timestamp": datetime.utcnow().isoformat()
    }


# Startup event
@app.on_event("startup")
async def startup_event():
    """
    Application startup event handler.
    Performs initial data validation and setup.
    """
    print("🚀 Starting Utility Infrastructure Knowledge Extraction API...")
    print("📊 Checking data files...")
    
    try:
        # Import here to avoid circular imports
        from src import data_processor
        
        # Test data loading
        equipment = data_processor.load_equipment_data()
        maintenance = data_processor.load_maintenance_data()
        
        print(f"✅ Loaded {len(equipment)} equipment records")
        print(f"✅ Loaded {len(maintenance)} maintenance records")
        print("🌐 API documentation available at: http://localhost:8000/docs")
        print("🔍 API ready to serve requests!")
        
    except Exception as e:
        print(f"⚠️  Warning: Data loading issue - {e}")
        print("🔧 API will still start, but some endpoints may not work properly")

# Shutdown event  
@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event handler."""
    print("🛑 Shutting down Utility Infrastructure Knowledge Extraction API...")

# Run the application
if __name__ == "__main__":
    print("=" * 70)
    print("🏭 Utility Infrastructure Knowledge Extraction API")
    print("=" * 70)
    print("🔧 Starting development server...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("💡 Health Check: http://localhost:8000/health")
    print("=" * 70)
    
    # Run the FastAPI application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
        access_log=True
    )