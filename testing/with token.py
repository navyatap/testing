import requests
from selenium.webdriver.support import expected_conditions as EC
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from collections import defaultdict
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import subprocess
import time
import re
import sys
import os

# ===================== CHROME DRIVER SETUP =====================
chrome_options = Options()
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_argument("--disable-infobars")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option("useAutomationExtension", False)

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
wait = WebDriverWait(driver, 30)

# ===================== FETCH LATEST TOKEN FROM backend.py =====================
backend_path = r"C:\Users\WIN\Music\WB\testing\CustApp_CropTrak_WP"

sys.path.append(backend_path)

api_token = None
try:
    import backend
    # Try if backend.py has a function
    if hasattr(backend, "get_token"):
        api_token = backend.get_token()
    elif hasattr(backend, "token"):
        api_token = backend.token
    else:
        # If no function or variable → run backend.py and capture printed token
        api_token = subprocess.check_output(
            ["python", os.path.join(backend_path, "backend.py")],
            text=True
        ).strip()
except Exception as e:
    print(f"❌ Failure to get token from backend.py: {e}")
    sys.exit(1)

if not api_token:
    print("❌ Token is empty. Please check backend.py")
    sys.exit(1)

# ===================== FARM DATA FROM API =====================
# print("📡 Fetching farms & fields from API...")
# url = "https://tatervision-qa-api.azurewebsites.net/api/Farm?seasonId=3275a34c-5257-4396-b884-f200d3b2a9f1"
url = "https://tatervision-qa-api.azurewebsites.net/api/farms?seasonId=3275a34c-5257-4396-b884-f200d3b2a9f1"

headers = {
    "accept": "application/json",
    "Authorization": api_token
}

response = requests.get(url, headers=headers)
if response.status_code != 200:
    print(f"❌ API Error: {response.status_code} → {response.text}")
    sys.exit(1)

api_data = response.json()

# ✅ Extract farms and fields
api_farms_data = defaultdict(list)
for farm in api_data:
    fields = [f["name"] for f in farm.get("fields", [])]
    api_farms_data[farm["name"]] = fields

print(f"✅ Total Farms from API: {len(api_farms_data)}")
print(f"📄 Sample Data: {dict(list(api_farms_data.items())[:3])}")

# ===================== NORMALIZE FARM NAMES =====================
def normalize_farm_name(name):
    name = name.lower()
    name = re.sub(r'^test\s*', '', name)
    name = re.sub(r'[^\w\s]', ' ', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name

# ✅ Normalized API farm names mapping
normalized_api_farms = {normalize_farm_name(farm): farm for farm in api_farms_data.keys()}

# ===================== LOGIN INTO SYSTEM =====================
try:
    print("🌎 Opening website...")
    driver.get("https://pepsico.croptrak.com")

    print("⌛ Entering username...")
    wait.until(EC.presence_of_element_located((By.ID, "userName"))).send_keys("cassi@westernpotatoes.com")
    time.sleep(1)

    print("⌛ Entering password...")
    wait.until(EC.presence_of_element_located((By.ID, "password"))).send_keys("4673Hope!!")
    time.sleep(1)

    print("⌛ Clicking login...")
    wait.until(EC.element_to_be_clickable((By.ID, "login-button"))).click()

    print("⌛ Waiting for dashboard...")
    wait.until(EC.presence_of_element_located((By.XPATH, '//button[@data-toggle="offcanvas"]')))
    print("✅ Login successful!")

    # Navigate to Worklists
    driver.find_element(By.XPATH, "/html/body/div[2]/header/section[1]/button").click()
    time.sleep(2)
    driver.find_element(By.XPATH, "//span[text()='Worklists']").click()
    time.sleep(2)
    driver.find_element(By.XPATH, '//*[@id="filterCategoriesBtn"]').click()
    time.sleep(2)
    print("✅ Navigation successful!")

    try:
        driver.find_element(By.XPATH, "//tbody/tr/td[2][text()='2026']")
        print("✅ Year 2026 is present in the table!")
    except:
        print("⚠️ Year 2026 is NOT found in the table!")
    time.sleep(5)

    # Click Asset Management
    try:
        asset_management = driver.find_element(By.XPATH, "//td[text()='Asset Management']")
        asset_management.click()
        print("🖱️ Clicked on 'Asset Management' successfully!")
    except:
        print("❌ 'Asset Management' option not found!")
    time.sleep(2)

    # Click Apply
    driver.find_element(By.XPATH, "//button[text()='Apply']").click()
    print("✅ Clicked on 'Apply' button successfully!")
    time.sleep(10)

    # Click Create Fields
    driver.find_element(By.XPATH, "//h4[@title='Create Fields']").click()
    print("✅ Clicked on 'Create Fields' successfully!")
    time.sleep(10)

    # ===================== EXTRACT SYSTEM FARMS =====================
    def get_all_rows():
        return driver.find_elements(By.XPATH, "//tbody[@role='presentation']/tr[@role='row']")

    system_farms = []
    rows = get_all_rows()
    for row in rows:
        try:
            farm_name = row.find_element(By.XPATH, ".//td[@aria-colindex='4']").text.strip()
            if farm_name and farm_name != "*farm":
                system_farms.append(farm_name)
        except:
            continue

    normalized_system_farms = {normalize_farm_name(farm): farm for farm in system_farms}
    normalized_system_names = set(normalized_system_farms.keys())
    normalized_api_names = set(normalized_api_farms.keys())

    matching_farms = normalized_system_names & normalized_api_names
    print(f"\n✅ Matching Farms: {len(matching_farms)} found")

    # ===================== PROCESS MATCHING FARMS =====================
    for norm_name in matching_farms:
        system_name = normalized_system_farms[norm_name]
        api_name = normalized_api_farms[norm_name]
        fields = api_farms_data[api_name]

        print(f"\n🔹 Processing Farm: {system_name} | Total Fields: {len(fields)}")

        for idx, field_value in enumerate(fields, start=1):
            try:
                rows = get_all_rows()
                target_row = None
                for row in rows:
                    try:
                        farm_text = row.find_element(By.XPATH, ".//td[@aria-colindex='4']").text.strip()
                        if farm_text == system_name:
                            target_row = row
                            break
                    except:
                        continue

                if not target_row:
                    print(f"    ❌ Could not find row for {system_name}")
                    continue

                open_form_link = target_row.find_element(By.XPATH, ".//td[@aria-colindex='1']/a[contains(text(), 'Open Form')]")
                print(f"    [{idx}/{len(fields)}] Opening form for field: {field_value}")
                open_form_link.click()
                time.sleep(2)

                input_field = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, '//*[@id="fic_2444_0"]/div/div[1]/input'))
                )

                existing_value = input_field.get_attribute("value").strip()
                time.sleep(5)

                if existing_value:
                    print(f"        ℹ️ Existing data found: '{existing_value}' → Clicking Add New")
                    addnew = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, '//*[@id="addnewFormB"]/span'))
                    )
                    addnew.click()
                    time.sleep(5)
                    input_field = WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, '//*[@id="fic_2444_0"]/div/div[1]/input'))
                    )

                final_value = f"26 {field_value}"
                input_field.send_keys(final_value)
                print(f"        ✅ Entered: {final_value}")

                # Use safer back navigation
                driver.execute_script("window.history.go(-1)")
                WebDriverWait(driver, 15).until(
                    EC.presence_of_all_elements_located((By.XPATH, "//tbody[@role='presentation']/tr[@role='row']"))
                )

            except Exception as e:
                print(f"    ❌ Error entering field '{field_value}' for farm '{system_name}': {str(e)}")
                driver.execute_script("window.history.go(-1)")
                time.sleep(2)

    print("\n🎯 All matched farms and fields processed successfully!")

except Exception as e:
    print("❌ Error:", e)
