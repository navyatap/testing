import requests
import json

def merge_farms_and_zones(season_id, auth_token=None):
    """
    Simple function to merge farms and zones data
    
    Args:
        season_id: The season ID to fetch farms for
        auth_token: Bearer token for authentication (optional)
    """
    
    # Set up headers
    headers = {'Content-Type': 'application/json'}
    if auth_token:
        headers['Authorization'] = f'Bearer {auth_token}'
    
    print(f"Fetching data for season: {season_id}")
    
    # 1. Get Farms Data
    farms_url = f"https://tatervision-qa-api.azurewebsites.net/api/Farms?seasonId={season_id}"
    try:
        farms_response = requests.get(farms_url, headers=headers)
        farms_response.raise_for_status()
        farms_data = farms_response.json()
        print(f"✓ Got {len(farms_data)} farms")
    except requests.exceptions.RequestException as e:
        print(f"✗ Error getting farms: {e}")
        return None
    
    # 2. Get Zones Data
    zones_url = "https://tatervision-qa-api.azurewebsites.net/api/Zone?pageNumber=1&pageSize=50"
    try:
        zones_response = requests.get(zones_url, headers=headers)
        zones_response.raise_for_status()
        zones_json = zones_response.json()
        zones_data = zones_json.get('zones', zones_json)  # Handle both formats
        print(f"✓ Got {len(zones_data)} zones")
    except requests.exceptions.RequestException as e:
        print(f"✗ Error getting zones: {e}")
        print("Continuing without zones...")
        zones_data = []
    
    # 3. Merge Data
    merged_farms = []
    total_zones_matched = 0
    
    for farm in farms_data:
        merged_farm = {
            'farmId': farm['id'],
            'farmName': farm['name'],
            'farmDescription': farm.get('description', ''),
            'totalArea': farm.get('totalArea', 0),
            'fields': []
        }
        
        for field in farm.get('fields', []):
            # Find zones for this field
            field_zones = [zone for zone in zones_data if zone.get('fieldId') == field['id']]
            total_zones_matched += len(field_zones)
            
            merged_field = {
                'fieldId': field['id'],
                'fieldName': field['name'],
                'fieldArea': field.get('area', 0),
                'zones': []
            }
            
            for zone in field_zones:
                zone_info = {
                    'zoneId': zone['id'],
                    'zoneName': zone.get('name', 'Unnamed'),
                    'zoneType': zone.get('zoneType', 'Unknown'),
                    'zoneArea': zone.get('area', 0)
                }
                merged_field['zones'].append(zone_info)
            
            merged_field['zoneCount'] = len(field_zones)
            merged_farm['fields'].append(merged_field)
        
        merged_farms.append(merged_farm)
    
    # 4. Create Result
    result = {
        'seasonId': season_id,
        'summary': {
            'totalFarms': len(merged_farms),
            'totalFields': sum(len(farm['fields']) for farm in merged_farms),
            'totalZones': total_zones_matched
        },
        'data': merged_farms
    }
    
    # Print summary
    print(f"\nSUMMARY:")
    print(f"Farms: {result['summary']['totalFarms']}")
    print(f"Fields: {result['summary']['totalFields']}")
    print(f"Zones: {result['summary']['totalZones']}")
    
    return result

def save_data(data, filename="merged_data.json"):
    """Save data to JSON file"""
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"✓ Saved to {filename}")

def print_field_zones(data):
    """Print which fields have zones"""
    print(f"\nFIELD-ZONE MAPPING:")
    print("-" * 40)
    
    for farm in data['data']:
        print(f"\nFarm: {farm['farmName']}")
        for field in farm['fields']:
            if field['zoneCount'] > 0:
                print(f"  Field: {field['fieldName']} -> {field['zoneCount']} zones")
                for zone in field['zones']:
                    print(f"    - {zone['zoneName']} ({zone['zoneArea']} acres)")
            else:
                print(f"  Field: {field['fieldName']} -> No zones")

# USAGE EXAMPLE:
if __name__ == "__main__":
    # Your season ID
    SEASON_ID = "3275a34c-5257-4396-b884-f200d3b2a9f1"
    
    # Add your token here if you have one
    AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJuYW1laWQiOiJhMWIyYzNkNC1lNWY2LTc4OTAtYWJjZC1lZjEyMzQ1Njc4OTAiLCJlbWFpbCI6ImFkbWluQHRhdGVydmlzaW9uLmNvbSIsImdpdmVuX25hbWUiOiJBZG1pbiIsImZhbWlseV9uYW1lIjoiVXNlciIsImp0aSI6IjQ0OGFjZjJjLTllNzQtNGMyZC1iNDEyLWNiN2NjMjFmYWJlYiIsIm5iZiI6MTc1NzUzODEwNywiZXhwIjoxNzU3NTQxNzA3LCJpYXQiOjE3NTc1MzgxMDcsImlzcyI6IlRhdGVyVmlzaW9uIiwiYXVkIjoiVGF0ZXJWaXNpb24tVXNlcnMifQ.e8orLsvIeKBHYGnEpxXfCoR9wf4Ky7B8lMJXHzMnoqo" # Replace with "your_actual_token_here" if needed
    
    # Get merged data
    result = merge_farms_and_zones(SEASON_ID, AUTH_TOKEN)
    
    if result:
        # Show field-zone mapping
        print_field_zones(result)
        
        # Save to file
        save_data(result)
        
        print(f"\nDone! Check merged_data.json for full data.")
    else:
        print("Failed to get data.")