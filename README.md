# Utility Infrastructure Knowledge Extraction API

A REST API for processing and querying utility infrastructure data including equipment inventory and maintenance logs. Built for energy sector companies to digitize and extract knowledge from infrastructure reports.

## Features

- **Equipment Management**: Query and filter equipment by status, type, and location
- **Maintenance Tracking**: Access maintenance logs with filtering capabilities
- **Cross-Data Search**: Search across equipment and maintenance records
- **Entity Relationships**: Map relationships between equipment, locations, and technicians
- **Summary Statistics**: Generate operational reports and statistics
- **Data Processing**: Add new maintenance records via API

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. Clone or extract the project files
2. Navigate to the project directory
3. Create and activate a virtual environment:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

### Running the Application

```bash
python main.py
```

The API will be available at:
- **Main API**: http://localhost:8000
- **Interactive Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Equipment Management
- `GET /api/equipment` - List all equipment with optional filtering
  - Query parameters: `status`, `equipment_type`, `location`, `limit`
- `GET /api/equipment/{equipment_id}` - Get detailed equipment information

### Maintenance Management  
- `GET /api/maintenance` - List maintenance logs with optional filtering
  - Query parameters: `equipment_id`, `technician`, `status`, `limit`
- `POST /api/process` - Add new maintenance record

### Data Discovery
- `GET /api/search` - Search across all data
  - Query parameters: `query` (required), `limit`
- `GET /api/locations` - List all unique locations
- `GET /api/technicians` - List all technicians

### Analytics
- `GET /api/relationships` - Get entity relationship mappings
- `GET /api/summary` - Get system statistics and summaries

### System
- `GET /health` - API health check
- `GET /` - API information and available endpoints

## Usage Examples

### Get All Equipment
```bash
curl http://localhost:8000/api/equipment
```

### Filter Active Equipment
```bash
curl "http://localhost:8000/api/equipment?status=Active"
```

### Search for Transformers
```bash
curl "http://localhost:8000/api/search?query=transformer"
```

### Get Equipment Details
```bash
curl http://localhost:8000/api/equipment/EQ001
```

### Add Maintenance Record
```bash
curl -X POST "http://localhost:8000/api/process" \
  -H "Content-Type: application/json" \
  -d '{
    "log_id": "LOG008",
    "equipment_id": "EQ001",
    "maintenance_type": "Routine Inspection",
    "date": "2024-09-16",
    "technician": "John Doe",
    "description": "Regular maintenance check",
    "status": "Completed",
    "cost": 150.0
  }'
```

## Data Sources

The API processes two main data files:

- `data/equipment_inventory.csv` - Equipment records with fields: equipment_id, equipment_type, location, manufacturer, model, installation_date, status, last_maintenance
- `data/maintenance_logs.json` - Maintenance logs with fields: log_id, equipment_id, maintenance_type, date, technician, description, status, next_scheduled, parts_used, cost

## Project Structure

```
utility-knowledge-api/
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── main.py                      # Application entry point
├── data/                        # Data files
│   ├── equipment_inventory.csv
│   └── maintenance_logs.json
├── src/                         # Source code
│   ├── __init__.py
│   ├── data_processor.py        # Data processing functions
│   └── api.py                   # API endpoint definitions
└── tests/                       # Test files
    ├── __init__.py
    └── test_example.py          # Unit tests
```

## Testing

Run the test suite:

```bash
# Install test dependencies if not already installed
pip install pytest httpx

# Run tests
pytest tests/ -v

# Run specific test file
pytest tests/test_example.py -v
```

## Development

The application uses FastAPI with automatic API documentation. During development:

- The server auto-reloads on code changes
- Interactive API documentation is available at `/docs`
- All endpoints include proper error handling and validation

## Dependencies

- **FastAPI**: Web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI applications
- **Pandas**: Data manipulation and analysis
- **Pydantic**: Data validation using Python type hints
- **pytest**: Testing framework
- **httpx**: HTTP client for testing

## Error Handling

The API returns consistent error responses with appropriate HTTP status codes:

- `200` - Success
- `400` - Bad Request (invalid parameters)
- `404` - Resource Not Found
- `422` - Validation Error (invalid data format)
- `500` - Internal Server Error

All error responses include descriptive messages to aid in troubleshooting.

## Notes

- The application stores data in memory and persists changes to JSON files
- For production use, consider implementing database storage
- The API includes comprehensive logging and health monitoring capabilities