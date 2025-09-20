from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime
from pydantic import BaseModel
from . import data_processor

# Create API router
router = APIRouter()

# Request model for adding maintenance data
class MaintenanceRequest(BaseModel):
    log_id: str
    equipment_id: str
    maintenance_type: str
    date: str
    technician: str
    description: str
    status: str
    next_scheduled: Optional[str] = None
    parts_used: list = []
    cost: float


@router.get("/api/equipment", 
           summary="Get equipment data",
           description="Retrieve all equipment or filter by status, type, or location")
def get_equipment(
    status: Optional[str] = Query(None, description="Filter by equipment status (Active, Inactive, Maintenance)"),
    equipment_type: Optional[str] = Query(None, description="Filter by equipment type"),
    location: Optional[str] = Query(None, description="Filter by location"),
    limit: Optional[int] = Query(None, ge=1, le=1000, description="Limit number of results")
):
    """
    Get equipment data with optional filtering.
    
    Args:
        status: Equipment status filter
        equipment_type: Equipment type filter  
        location: Location filter
        limit: Maximum number of results to return
        
    Returns:
        JSON response with equipment data
    """
    try:
        # Apply filters if provided
        if status or equipment_type or location:
            equipment = data_processor.filter_equipment(status, equipment_type, location)
        else:
            equipment = data_processor.load_equipment_data()
        
        # Apply limit if specified
        if limit and len(equipment) > limit:
            equipment = equipment[:limit]
        
        return {
            "success": True,
            "message": "Equipment data retrieved successfully",
            "count": len(equipment),
            "data": equipment,
            "filters_applied": {
                "status": status,
                "equipment_type": equipment_type,
                "location": location,
                "limit": limit
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving equipment data: {str(e)}")


@router.post("/api/process",
             summary="Add new maintenance record",
             description="Add a new maintenance log entry to the system")
def process_maintenance_data(maintenance: MaintenanceRequest):
    """
    Add a new maintenance record to the system.
    
    Args:
        maintenance: Maintenance record data
        
    Returns:
        JSON response indicating success or failure
    """
    try:
        # Convert Pydantic model to dictionary
        maintenance_dict = maintenance.dict()
        
        # Add the record using data processor
        success = data_processor.add_maintenance_record(maintenance_dict)
        
        if success:
            return {
                "success": True,
                "message": f"Maintenance record {maintenance.log_id} added successfully",
                "data": maintenance_dict,
                "timestamp": datetime.utcnow().isoformat()
            }
        else:
            raise HTTPException(
                status_code=500, 
                detail="Failed to add maintenance record"
            )
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error processing maintenance data: {str(e)}"
        )
        


@router.get("/api/maintenance",
           summary="Get maintenance data", 
           description="Retrieve all maintenance logs or filter by equipment, technician, or status")
def get_maintenance(
    equipment_id: Optional[str] = Query(None, description="Filter by equipment ID"),
    technician: Optional[str] = Query(None, description="Filter by technician name"),
    status: Optional[str] = Query(None, description="Filter by maintenance status"),
    limit: Optional[int] = Query(None, ge=1, le=1000, description="Limit number of results")
):
    """
    Get maintenance data with optional filtering.
    
    Args:
        equipment_id: Equipment ID filter
        technician: Technician name filter
        status: Maintenance status filter
        limit: Maximum number of results to return
        
    Returns:
        JSON response with maintenance data
    """
    try:
        # Apply filters if provided
        if equipment_id or technician or status:
            maintenance = data_processor.filter_maintenance(equipment_id, technician, status)
        else:
            maintenance = data_processor.load_maintenance_data()
        
        # Apply limit if specified
        if limit and len(maintenance) > limit:
            maintenance = maintenance[:limit]
        
        return {
            "success": True,
            "message": "Maintenance data retrieved successfully",
            "count": len(maintenance),
            "data": maintenance,
            "filters_applied": {
                "equipment_id": equipment_id,
                "technician": technician,
                "status": status,
                "limit": limit
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving maintenance data: {str(e)}")


@router.get("/api/search",
           summary="Search across all data",
           description="Search equipment and maintenance data using a query string")
def search(
    query: str = Query(..., min_length=2, description="Search term (minimum 2 characters)"),
    limit: Optional[int] = Query(None, ge=1, le=1000, description="Limit number of results")
):
    """
    Search across equipment and maintenance data.
    
    Args:
        query: Search term to look for across all fields
        limit: Maximum number of results to return
        
    Returns:
        JSON response with search results
    """
    try:
        if not query or len(query.strip()) < 2:
            raise HTTPException(
                status_code=400, 
                detail="Query parameter must be at least 2 characters long"
            )
        
        results = data_processor.search_data(query.strip())
        
        # Apply limit to results if specified
        if limit:
            if len(results['equipment']) > limit:
                results['equipment'] = results['equipment'][:limit]
            if len(results['maintenance']) > limit:
                results['maintenance'] = results['maintenance'][:limit]
            results['total_found'] = len(results['equipment']) + len(results['maintenance'])
        
        return {
            "success": True,
            "message": f"Search completed for query: '{query}'",
            "query": query,
            "results": results,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error performing search: {str(e)}")


@router.get("/api/locations",
           summary="Get all locations",
           description="Retrieve unique locations from equipment data")
def get_locations():
    """
    Get all unique locations where equipment is installed.
    
    Returns:
        JSON response with location data
    """
    try:
        locations = data_processor.get_all_locations()
        
        return {
            "success": True,
            "message": "Locations retrieved successfully",
            "count": len(locations),
            "data": locations,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving locations: {str(e)}")


@router.get("/api/technicians",
           summary="Get all technicians",
           description="Retrieve unique technicians from maintenance data")
def get_technicians():
    """
    Get all unique technicians who have performed maintenance.
    
    Returns:
        JSON response with technician data
    """
    try:
        technicians = data_processor.get_all_technicians()
        
        return {
            "success": True,
            "message": "Technicians retrieved successfully",
            "count": len(technicians),
            "data": technicians,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving technicians: {str(e)}")


@router.get("/api/relationships",
           summary="Get entity relationships",
           description="Get basic relationships between equipment, maintenance, locations, and technicians")
def get_relationships():
    """
    Get basic entity relationship mappings.
    
    Returns:
        JSON response with relationship data
    """
    try:
        relationships = data_processor.get_basic_relationships()
        
        return {
            "success": True,
            "message": "Entity relationships retrieved successfully",
            "data": relationships,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving relationships: {str(e)}")


@router.get("/api/summary",
           summary="Get summary statistics",
           description="Get comprehensive summary statistics for equipment and maintenance data")
def get_summary():
    """
    Get summary statistics for all data.
    
    Returns:
        JSON response with summary statistics
    """
    try:
        summary = data_processor.get_summary_statistics()
        
        return {
            "success": True,
            "message": "Summary statistics retrieved successfully",
            "data": summary,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving summary: {str(e)}")


@router.get("/api/equipment/{equipment_id}",
           summary="Get specific equipment",
           description="Get detailed information for a specific equipment including its maintenance history")
def get_equipment_detail(equipment_id: str):
    """
    Get detailed information for specific equipment including maintenance history.
    
    Args:
        equipment_id: Equipment identifier
        
    Returns:
        JSON response with equipment details and maintenance history
    """
    try:
        # Get equipment data
        equipment = data_processor.load_equipment_data()
        equipment_item = None
        
        for eq in equipment:
            if eq.get('equipment_id') == equipment_id:
                equipment_item = eq
                break
        
        if not equipment_item:
            raise HTTPException(
                status_code=404, 
                detail=f"Equipment with ID '{equipment_id}' not found"
            )
        
        # Get maintenance history for this equipment
        maintenance_history = data_processor.filter_maintenance(equipment_id=equipment_id)
        
        # Calculate maintenance statistics
        total_cost = sum(float(log.get('cost', 0)) for log in maintenance_history)
        
        return {
            "success": True,
            "message": f"Equipment details retrieved for {equipment_id}",
            "data": {
                "equipment": equipment_item,
                "maintenance_history": maintenance_history,
                "maintenance_summary": {
                    "total_maintenance_logs": len(maintenance_history),
                    "total_maintenance_cost": round(total_cost, 2),
                    "last_maintenance": maintenance_history[0].get('date') if maintenance_history else None
                }
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving equipment details: {str(e)}")


@router.get("/health",
           summary="Health check",
           description="Check if the API is running and data files are accessible")
def health_check():
    """
    Health check endpoint to verify API status and data availability.
    
    Returns:
        JSON response with health status
    """
    try:
        # Test data loading
        equipment = data_processor.load_equipment_data()
        maintenance = data_processor.load_maintenance_data()
        
        return {
            "status": "healthy",
            "message": "API is running successfully",
            "data_status": {
                "equipment_records": len(equipment),
                "maintenance_records": len(maintenance),
                "data_files_accessible": True
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"API has issues: {str(e)}",
            "data_status": {
                "data_files_accessible": False
            },
            "timestamp": datetime.utcnow().isoformat()
        }