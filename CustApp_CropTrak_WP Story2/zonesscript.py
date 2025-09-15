import requests, json, subprocess, sys, time, logging, smtplib
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# ==============================
# CONFIG
# ==============================
BACKEND_PATH = r"C:\Users\WIN\Music\WB\testing\CustApp_CropTrak_WP\backend.py"
SEASON_ID = "3275a34c-5257-4396-b884-f200d3b2a9f1"

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# ==============================
# GLOBAL TRACKING LISTS
# ==============================
mapped_farms = {}
failed_mappings = {}
skipped_mappings = {}
zones_entered = []

# ==============================
# TOKEN FETCH
# ==============================
def get_token():
    result = subprocess.run([sys.executable, BACKEND_PATH], capture_output=True, text=True)
    if result.returncode == 0:
        try:
            data = json.loads(result.stdout.strip())
            token = data.get("token") or data.get("access_token")
            if token:
                logger.info("✓ Token fetched successfully!")
                return token
            else:
                logger.error("✗ Token not found in backend output!")
        except json.JSONDecodeError:
            logger.error("✗ Failed to parse backend output as JSON.")
    else:
        logger.error("✗ Failed to execute backend.py")
    return None


# ==============================
# MERGE FARMS / FIELDS / ZONES
# ==============================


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
        logger.error(f"Error fetching data: {e}")
        return None

    data, farms_list, fields_list, zones_list, total_zones = [], [], [], [], 0
    for f in farms:
        fields = []
        for fld in f.get('fields', []):
            f_zones = [z for z in zones if z.get('fieldId') == fld['id']]
            total_zones += len(f_zones)

            fields.append({
                'fieldId': fld['id'],
                'fieldName': fld['name'],
                'fieldArea': fld.get('area', 0),
                'fieldVarietyId': fld.get('varietyId'),  
                'zones': [{
                    'zoneId': z['id'],
                    'zoneName': z.get('name', 'Unnamed'),
                    'zoneType': z.get('zoneType', 'Unknown'),
                    'zoneArea': z.get('area', 0),
                    'zoneVarietyId': z.get('agriculturalData', {}).get('varietyId')  
                } for z in f_zones],
                'zoneCount': len(f_zones)
            })

            fields_list.append(fld['name'])
            for z in f_zones:
                zones_list.append(z.get('name', 'Unnamed'))

        data.append({
            'farmId': f['id'],
            'farmName': f['name'],
            'farmDescription': f.get('description', ''),
            'totalArea': f.get('totalArea', 0),
            'fields': fields
        })

        farms_list.append(f['name'])

    return {
        'seasonId': season_id,
        'summary': {
            'totalFarms': len(data),
            'totalFields': sum(len(f['fields']) for f in data),
            'totalZones': total_zones
        },
        'data': data,
        'farms_list': farms_list,
        'fields_list': fields_list,
        'zones_list': zones_list
    }



# ==============================
# MAP FIELD TO FARM
# ==============================


def map_field_to_farm(driver, field_name, farm_name):
    wait = WebDriverWait(driver, 15)

    input_box = wait.until(EC.presence_of_element_located((By.XPATH, "//input[@role='textbox']")))
    input_box.clear()
    input_box.send_keys(field_name)
    time.sleep(2)

    rows = driver.find_elements(By.XPATH, "//tr[@class='dx-row dx-data-row dx-column-lines']")
    clicked = False

    for row in rows:
        cells = row.find_elements(By.TAG_NAME, "td")
        if len(cells) >= 4:
            row_field_name = cells[1].text.strip()
            row_farm_name = cells[3].text.strip()

            if row_field_name == field_name and row_farm_name == farm_name:
                try:
                    link = cells[0].find_element(By.TAG_NAME, "a")
                    driver.execute_script("arguments[0].click();", link)
                    logger.info(f"✅ Clicked 'Open Form' for Field '{field_name}' and Farm '{farm_name}'")

                    field_input = wait.until(
                        EC.element_to_be_clickable((By.XPATH, '//*[@id="fic_4428_1"]/div/div[1]/input'))
                    )
                    field_input.click()
                    field_input.clear()

                    # --- Determine variety to use ---
                    variety_id = None
                    # Priority: zone variety first
                    for farm in result['data']:
                        if farm['farmName'] == farm_name:
                            for fld in farm['fields']:
                                if fld['fieldName'] == field_name:
                                    # Check zone variety first
                                    for z in fld['zones']:
                                        if z.get('zoneVarietyId'):
                                            variety_id = z.get('zoneVarietyId')
                                            break
                                    # If no zone variety, take field variety
                                    if not variety_id and fld.get('fieldVarietyId'):
                                        variety_id = fld.get('fieldVarietyId')
                                    break
                            # If still no variety, fallback to farm (optional)
                            if not variety_id and farm.get('farmVarietyId'):
                                variety_id = farm.get('farmVarietyId')
                            break

                    # Compose final input string
                    final_input = f"{field_name} {variety_id}" if variety_id else field_name
                    field_input.send_keys(final_input)
                    logger.info(f"✅ Entered '{final_input}' into input box")

                    mapped_farms.setdefault(farm_name, []).append(field_name)
                    zones_entered.append(f"Zone entered for {field_name} ({variety_id}) in {farm_name}")

                except Exception as e:
                    logger.error(f"❌ Failed during click or typing: {e}")
                    failed_mappings.setdefault(farm_name, []).append(field_name)

                clicked = True
                driver.execute_script("window.history.go(-1)")
                break

    if not clicked:
        logger.warning(f"❌ No match found for Field '{field_name}' with Farm '{farm_name}'")
        failed_mappings.setdefault(farm_name, []).append(field_name)

# ==============================
# SELENIUM WORKFLOW
# ==============================
def selenium_workflow(field_farm_pairs):
    driver = webdriver.Chrome()
    wait = WebDriverWait(driver, 15)

    logger.info("Opening CropTrak website...")
    driver.get("https://pepsico.croptrak.com")
    driver.maximize_window()

    logger.info("Logging in...")
    wait.until(EC.presence_of_element_located((By.ID, "userName"))).send_keys("cassi@westernpotatoes.com")
    time.sleep(1)
    wait.until(EC.presence_of_element_located((By.ID, "password"))).send_keys("4673Hope!!")
    time.sleep(1)
    wait.until(EC.element_to_be_clickable((By.ID, "login-button"))).click()
    wait.until(EC.presence_of_element_located((By.XPATH, '//button[@data-toggle="offcanvas"]')))
    logger.info("Login successful ✅")

    driver.find_element(By.XPATH, "/html/body/div[2]/header/section[1]/button").click()
    time.sleep(2)
    driver.find_element(By.XPATH, "//span[text()='Worklists']").click()
    time.sleep(2)
    driver.find_element(By.XPATH, '//*[@id="filterCategoriesBtn"]').click()
    time.sleep(2)

    try:
        driver.find_element(By.XPATH, "//tbody/tr/td[2][text()='2026']")
        logger.info("Year 2026 is present ✅")
    except:
        logger.warning("Year 2026 is NOT found ❌")
    time.sleep(5)

    try:
        driver.find_element(By.XPATH, "//td[text()='Asset Management']").click()
        logger.info("Clicked on 'Asset Management'")
    except:
        logger.warning("'Asset Management' option not found ❌")
    time.sleep(2)

    driver.find_element(By.XPATH, "//button[text()='Apply']").click()
    time.sleep(10)

    driver.find_element(By.XPATH, "//h4[@title='Create Crop Year 2025 Zones']").click()
    time.sleep(10)

    for field_name, farm_name in field_farm_pairs:
        map_field_to_farm(driver, field_name, farm_name)
        time.sleep(2)

    return driver


# ==============================
# SEND EMAIL
# ==============================
def send_email_outlook(mapped_farms, failed_mappings, skipped_mappings, zones_entered):
    smtp_server = "smtp.office365.com"
    smtp_port = 587
    sender_email = "navya.ella@tapinnov.com"
    sender_password = "@62892"
    receiver_email = "navya.ella@tapinnov.com"

    mapped_html = "".join([f"<li><b>{farm}</b>: {', '.join(fields)}</li>" for farm, fields in mapped_farms.items()])
    failed_html = "".join([f"<li><b>{farm}</b>: {', '.join(fields)}</li>" for farm, fields in failed_mappings.items()])
    skipped_html = "".join([f"<li><b>{farm}</b>: {', '.join(fields)}</li>" for farm, fields in skipped_mappings.items()])
    zones_html = "".join([f"<li>{zone}</li>" for zone in zones_entered])

    subject = "🌾 CropTrak Farm–Field Mapping & Zone Report"
    body = f"""
    <html>
    <body>
        <h2>🌾 CropTrak Mapping Report</h2>
        <h3>✅ Farms & Fields Mapped</h3>
        <ul>{mapped_html}</ul>
        <h3>❌ Failed Mappings</h3>
        <ul>{failed_html}</ul>
        <h3>⏭️ Skipped Mappings</h3>
        <ul>{skipped_html}</ul>
        <h3>🌀 Zones Entered</h3>
        <ul>{zones_html}</ul>
    </body>
    </html>
    """

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, "html"))

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receiver_email, msg.as_string())
        logger.info("📧 Email sent successfully!")
    except Exception as e:
        logger.error(f"Failed to send email: {e}")


# ==============================
# MAIN
# ==============================
if __name__ == "__main__":
    TOKEN = get_token()
    if TOKEN:
        result = merge_farms_and_zones(SEASON_ID, TOKEN)
        if result:
            logger.info(result['summary'])
            for farm in result['data']:
                for fld in farm['fields']:
                    logger.info(f"Field: {fld['fieldName']} | VarietyId: {fld.get('fieldVarietyId')}")
                    for z in fld['zones']:
                        logger.info(f"  Zone: {z['zoneName']} | VarietyId: {z.get('zoneVarietyId')}")

            field_farm_pairs = []
            for farm in result['data']:
                for fld in farm['fields']:
                    field_farm_pairs.append((fld['fieldName'], farm['farmName']))

            selenium_workflow(field_farm_pairs)
            send_email_outlook(mapped_farms, failed_mappings, skipped_mappings, zones_entered)
            logger.info("🎯 Script completed successfully!")
