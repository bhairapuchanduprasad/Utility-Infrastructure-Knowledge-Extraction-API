import pytest
import sys
import os
from unittest.mock import patch, mock_open

# Add src directory to Python path for testing
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src import data_processor


def test_example():
    """Example test to show testing structure."""
    # This is just an example - candidates should write actual tests
    assert True


class TestDataProcessor:
    """Example test class for data processing functionality."""
    
    def test_load_csv_data(self):
        """Test CSV data loading functionality."""
        # Test that function returns a list
        result = data_processor.load_equipment_data()
        assert isinstance(result, list)
        
        # If data loads successfully, each item should be a dictionary
        if result:
            assert isinstance(result[0], dict)
            # Check that equipment records have required fields
            assert 'equipment_id' in result[0]
            assert 'equipment_type' in result[0]
    
    def test_load_json_data(self):
        """Test JSON data loading functionality."""
        # Test that function returns a list
        result = data_processor.load_maintenance_data()
        assert isinstance(result, list)
        
        # If data loads successfully, each item should be a dictionary
        if result:
            assert isinstance(result[0], dict)
            # Check that maintenance records have required fields
            assert 'log_id' in result[0]
            assert 'equipment_id' in result[0]
    
    def test_extract_entities(self):
        """Test entity extraction functionality."""
        # Test location extraction
        locations = data_processor.get_all_locations()
        assert isinstance(locations, list)
        
        # Test equipment type extraction
        equipment_types = data_processor.get_all_equipment_types()
        assert isinstance(equipment_types, list)
        
        # Test technician extraction
        technicians = data_processor.get_all_technicians()
        assert isinstance(technicians, list)


class TestAPI:
    """Example test class for API functionality."""
    
    @patch('src.data_processor.load_equipment_data')
    def test_get_equipment_endpoint(self, mock_load_equipment):
        """Test equipment listing endpoint."""
        # Mock data for testing
        mock_load_equipment.return_value = [
            {"equipment_id": "EQ001", "equipment_type": "Transformer", "status": "Active"}
        ]
        
        from fastapi.testclient import TestClient
        from main import app
        client = TestClient(app)
        
        # Test the endpoint
        response = client.get("/api/equipment")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert len(data["data"]) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])