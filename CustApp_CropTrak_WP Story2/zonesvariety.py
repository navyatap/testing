import requests, json, subprocess, sys

# Path to backend.py
BACKEND_PATH = r"C:\Users\WIN\Music\WB\testing\CustApp_CropTrak_WP\backend.py"

def get_token():
    """Run backend.py and fetch token from JSON"""
    result = subprocess.run([sys.executable, BACKEND_PATH], capture_output=True, text=True)
    if result.returncode == 0:
        try:
            data = json.loads(result.stdout.strip())
            token = data.get("token") or data.get("access_token")
            if token:
                print(f"✓ Token fetched successfully!")
                return token
            else:
                print("✗ Token not found in backend output!")
        except json.JSONDecodeError:
            print("✗ Failed to parse backend output as JSON.")
    else:
        print("✗ Failed to execute backend.py")
    return None

def merge_farms_and_zones(season_id, token=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'

    url_farms = f"https://tatervision-qa-api.azurewebsites.net/api/Farms?seasonId={season_id}"
    url_zones = "https://tatervision-qa-api.azurewebsites.net/api/Zone?pageNumber=1&pageSize=50"

    try:
        farms = requests.get(url_farms, headers=headers).json()
        zones = requests.get(url_zones, headers=headers).json().get('zones', [])
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

    data, total_zones = [], 0
    for f in farms:
        fields = []
        for fld in f.get('fields', []):
            f_zones = [z for z in zones if z.get('fieldId') == fld['id']]
            total_zones += len(f_zones)
            fields.append({
                'fieldId': fld['id'],
                'fieldName': fld['name'],
                'fieldArea': fld.get('area', 0),
                'fieldVarietyId': fld.get('varietyId'),  # ✅ Added field varietyId
                'zones': [{
                    'zoneId': z['id'],
                    'zoneName': z.get('name', 'Unnamed'),
                    'zoneType': z.get('zoneType', 'Unknown'),
                    'zoneArea': z.get('area', 0),
                    'varietyId': z.get('agriculturalData', {}).get('varietyId')
                } for z in f_zones],
                'zoneCount': len(f_zones)
            })
        data.append({
            'farmId': f['id'],
            'farmName': f['name'],
            'farmDescription': f.get('description', ''),
            'totalArea': f.get('totalArea', 0),
            'fields': fields
        })

    return {
        'seasonId': season_id,
        'summary': {
            'totalFarms': len(data),
            'totalFields': sum(len(f['fields']) for f in data),
            'totalZones': total_zones
        },
        'data': data
    }

def save_json(data, filename="merged_data.json"):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

def print_field_zones(res):
    for farm in res['data']:
        print(f"\nFarm: {farm['farmName']}")
        for fld in farm['fields']:
            print(f"  Field: {fld['fieldName']} -> {fld['zoneCount']} zones | Field VarietyId: {fld.get('fieldVarietyId')}")
            for z in fld['zones']:
                print(f"    - {z['zoneName']} ({z['zoneArea']} acres) | Zone VarietyId: {z.get('varietyId')}")

if __name__ == "__main__":
    SEASON_ID = "3275a34c-5257-4396-b884-f200d3b2a9f1"
    TOKEN = get_token()
    if TOKEN:
        result = merge_farms_and_zones(SEASON_ID, TOKEN)
        if result:
            print(result['summary'])
            print_field_zones(result)
            save_json(result)
