import csv
import json
import pandas as pd
from typing import List, Dict, Optional, Tuple
from collections import defaultdict, Counter


def load_equipment_data() -> List[Dict]:
    """
    Load equipment data from CSV file.
    
    Returns:
        List[Dict]: List of equipment records as dictionaries
        
    Raises:
        FileNotFoundError: If CSV file doesn't exist
        Exception: For other file reading errors
    """
    try:
        df = pd.read_csv('data/equipment_inventory.csv')
        return df.to_dict('records')
    except FileNotFoundError:
        print("Error: equipment_inventory.csv not found in data/ directory")
        return []
    except Exception as e:
        print(f"Error loading equipment data: {e}")
        return []


def load_maintenance_data() -> List[Dict]:
    """
    Load maintenance data from JSON file.
    
    Returns:
        List[Dict]: List of maintenance log records as dictionaries
        
    Raises:
        FileNotFoundError: If JSON file doesn't exist
        Exception: For other file reading errors
    """
    try:
        with open('data/maintenance_logs.json', 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        print("Error: maintenance_logs.json not found in data/ directory")
        return []
    except Exception as e:
        print(f"Error loading maintenance data: {e}")
        return []


def get_all_locations() -> List[str]:
    """
    Extract unique locations from equipment data.
    
    Returns:
        List[str]: Sorted list of unique locations
    """
    equipment = load_equipment_data()
    locations = set()
    for item in equipment:
        location = item.get('location', '').strip()
        if location:
            locations.add(location)
    return sorted(list(locations))


def get_all_equipment_types() -> List[str]:
    """
    Extract unique equipment types from equipment data.
    
    Returns:
        List[str]: Sorted list of unique equipment types
    """
    equipment = load_equipment_data()
    types = set()
    for item in equipment:
        eq_type = item.get('equipment_type', '').strip()
        if eq_type:
            types.add(eq_type)
    return sorted(list(types))


def get_all_technicians() -> List[str]:
    """
    Extract unique technicians from maintenance data.
    
    Returns:
        List[str]: Sorted list of unique technicians
    """
    maintenance = load_maintenance_data()
    technicians = set()
    for item in maintenance:
        tech = item.get('technician', '').strip()
        if tech:
            technicians.add(tech)
    return sorted(list(technicians))


def search_data(query: str) -> Dict:
    """
    Search across equipment and maintenance data for matching records.
    
    Args:
        query (str): Search term to look for
        
    Returns:
        Dict: Search results containing matching equipment and maintenance records
    """
    if not query or len(query.strip()) < 2:
        return {
            'equipment': [],
            'maintenance': [],
            'total_found': 0,
            'query': query
        }
    
    query = query.lower().strip()
    equipment = load_equipment_data()
    maintenance = load_maintenance_data()
    
    # Search equipment records
    matching_equipment = []
    for item in equipment:
        # Create searchable text from all fields
        searchable_fields = [
            str(item.get('equipment_id', '')),
            str(item.get('equipment_type', '')),
            str(item.get('location', '')),
            str(item.get('manufacturer', '')),
            str(item.get('model', '')),
            str(item.get('status', ''))
        ]
        searchable_text = ' '.join(searchable_fields).lower()
        
        if query in searchable_text:
            matching_equipment.append(item)
    
    # Search maintenance records
    matching_maintenance = []
    for item in maintenance:
        # Create searchable text from all fields including parts_used
        parts_text = ' '.join(item.get('parts_used', []))
        searchable_fields = [
            str(item.get('log_id', '')),
            str(item.get('equipment_id', '')),
            str(item.get('maintenance_type', '')),
            str(item.get('technician', '')),
            str(item.get('description', '')),
            str(item.get('status', '')),
            parts_text
        ]
        searchable_text = ' '.join(searchable_fields).lower()
        
        if query in searchable_text:
            matching_maintenance.append(item)
    
    return {
        'equipment': matching_equipment,
        'maintenance': matching_maintenance,
        'total_found': len(matching_equipment) + len(matching_maintenance),
        'query': query
    }


def filter_equipment(status: Optional[str] = None, 
                    equipment_type: Optional[str] = None,
                    location: Optional[str] = None) -> List[Dict]:
    """
    Filter equipment by various criteria.
    
    Args:
        status (str, optional): Filter by equipment status
        equipment_type (str, optional): Filter by equipment type
        location (str, optional): Filter by location
        
    Returns:
        List[Dict]: Filtered equipment records
    """
    equipment = load_equipment_data()
    filtered = equipment.copy()
    
    if status:
        filtered = [eq for eq in filtered 
                   if eq.get('status', '').lower() == status.lower()]
    
    if equipment_type:
        filtered = [eq for eq in filtered 
                   if eq.get('equipment_type', '').lower() == equipment_type.lower()]
    
    if location:
        filtered = [eq for eq in filtered 
                   if eq.get('location', '').lower() == location.lower()]
    
    return filtered


def filter_maintenance(equipment_id: Optional[str] = None,
                      technician: Optional[str] = None,
                      status: Optional[str] = None) -> List[Dict]:
    """
    Filter maintenance logs by various criteria.
    
    Args:
        equipment_id (str, optional): Filter by equipment ID
        technician (str, optional): Filter by technician name
        status (str, optional): Filter by maintenance status
        
    Returns:
        List[Dict]: Filtered maintenance records
    """
    maintenance = load_maintenance_data()
    filtered = maintenance.copy()
    
    if equipment_id:
        filtered = [log for log in filtered 
                   if log.get('equipment_id') == equipment_id]
    
    if technician:
        filtered = [log for log in filtered 
                   if log.get('technician', '').lower() == technician.lower()]
    
    if status:
        filtered = [log for log in filtered 
                   if log.get('status', '').lower() == status.lower()]
    
    return filtered


def get_basic_relationships() -> Dict:
    """
    Generate basic entity relationships between equipment, maintenance, locations, and technicians.
    
    Returns:
        Dict: Dictionary containing various entity relationship mappings
    """
    equipment = load_equipment_data()
    maintenance = load_maintenance_data()
    
    relationships = {}
    
    # Equipment to Maintenance relationship (1:many)
    equipment_to_maintenance = defaultdict(list)
    for log in maintenance:
        eq_id = log.get('equipment_id')
        if eq_id:
            equipment_to_maintenance[eq_id].append(log.get('log_id'))
    relationships['equipment_to_maintenance'] = dict(equipment_to_maintenance)
    
    # Location to Equipment relationship (1:many)
    location_to_equipment = defaultdict(list)
    for eq in equipment:
        location = eq.get('location')
        if location:
            location_to_equipment[location].append(eq.get('equipment_id'))
    relationships['location_to_equipment'] = dict(location_to_equipment)
    
    # Technician to Equipment relationship (many:many via maintenance)
    technician_to_equipment = defaultdict(set)
    for log in maintenance:
        tech = log.get('technician')
        eq_id = log.get('equipment_id')
        if tech and eq_id:
            technician_to_equipment[tech].add(eq_id)
    
    # Convert sets to lists for JSON serialization
    relationships['technician_to_equipment'] = {
        tech: list(equipment_set) 
        for tech, equipment_set in technician_to_equipment.items()
    }
    
    # Manufacturer to Equipment relationship (1:many)
    manufacturer_to_equipment = defaultdict(list)
    for eq in equipment:
        manufacturer = eq.get('manufacturer')
        if manufacturer:
            manufacturer_to_equipment[manufacturer].append(eq.get('equipment_id'))
    relationships['manufacturer_to_equipment'] = dict(manufacturer_to_equipment)
    
    return relationships


def get_summary_statistics() -> Dict:
    """
    Generate summary statistics for equipment and maintenance data.
    
    Returns:
        Dict: Summary statistics including counts and breakdowns
    """
    equipment = load_equipment_data()
    maintenance = load_maintenance_data()
    
    # Equipment statistics
    equipment_by_status = Counter(eq.get('status') for eq in equipment)
    equipment_by_type = Counter(eq.get('equipment_type') for eq in equipment)
    equipment_by_location = Counter(eq.get('location') for eq in equipment)
    
    # Maintenance statistics
    maintenance_by_type = Counter(log.get('maintenance_type') for log in maintenance)
    maintenance_by_status = Counter(log.get('status') for log in maintenance)
    
    # Cost statistics
    total_cost = sum(float(log.get('cost', 0)) for log in maintenance)
    avg_cost = total_cost / len(maintenance) if maintenance else 0
    
    return {
        'equipment_summary': {
            'total_equipment': len(equipment),
            'by_status': dict(equipment_by_status),
            'by_type': dict(equipment_by_type),
            'by_location': dict(equipment_by_location),
            'unique_locations': len(get_all_locations()),
            'unique_manufacturers': len(set(eq.get('manufacturer') for eq in equipment))
        },
        'maintenance_summary': {
            'total_maintenance_logs': len(maintenance),
            'by_type': dict(maintenance_by_type),
            'by_status': dict(maintenance_by_status),
            'total_cost': round(total_cost, 2),
            'average_cost': round(avg_cost, 2),
            'unique_technicians': len(get_all_technicians())
        }
    }


def add_maintenance_record(maintenance_record: Dict) -> bool:
    """
    Add a new maintenance record to the JSON file.
    
    Args:
        maintenance_record: Dictionary containing maintenance log data
        
    Returns:
        bool: True if successfully added, False otherwise
    """
    try:
        # Load existing maintenance data
        maintenance_data = load_maintenance_data()
        
        # Add the new record
        maintenance_data.append(maintenance_record)
        
        # Write back to file
        with open('data/maintenance_logs.json', 'w', encoding='utf-8') as file:
            json.dump(maintenance_data, file, indent=2)
        
        print(f"Successfully added maintenance record: {maintenance_record.get('log_id', 'Unknown')}")
        return True
        
    except Exception as e:
        print(f"Error adding maintenance record: {e}")
        return False