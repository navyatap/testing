# import requests
# from selenium.webdriver.support import expected_conditions as EC
# from selenium import webdriver
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.chrome.options import Options
# from collections import defaultdict
# from webdriver_manager.chrome import ChromeDriverManager
# from selenium.webdriver.common.by import By
# import subprocess
# import time
# import re
# import sys
# import os
# import csv
# import smtplib
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart

# # ===================== CHROME DRIVER SETUP =====================
# chrome_options = Options()
# chrome_options.add_argument("--disable-blink-features=AutomationControlled")
# chrome_options.add_argument("--disable-infobars")
# chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
# chrome_options.add_experimental_option("useAutomationExtension", False)

# driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
# wait = WebDriverWait(driver, 30)

# # ===================== FETCH LATEST TOKEN FROM backend.py =====================
# backend_path = r"C:\Users\WIN\Music\WB\testing\CustApp_CropTrak_WP"
# sys.path.append(backend_path)

# api_token = None
# try:
#     import backend
#     # Try if backend.py has a function
#     if hasattr(backend, "get_token"):
#         api_token = backend.get_token()
#     elif hasattr(backend, "token"):
#         api_token = backend.token
#     else:
#         api_token = subprocess.check_output(
#             ["python", os.path.join(backend_path, "backend.py")],
#             text=True
#         ).strip()
# except Exception as e:
#     print(f"❌ Failure to get token from backend.py: {e}")
#     sys.exit(1)

# if not api_token:
#     print("❌ Token is empty. Please check backend.py")
#     sys.exit(1)

# # ===================== FARM DATA FROM API =====================
# url = "https://tatervision-qa-api.azurewebsites.net/api/Farms?seasonId=3275a34c-5257-4396-b884-f200d3b2a9f1"
# headers = {
#     "accept": "application/json",
#     "Authorization": api_token
# }

# response = requests.get(url, headers=headers)
# if response.status_code != 200:
#     print(f"❌ API Error: {response.status_code} → {response.text}")
#     sys.exit(1)

# api_data = response.json()

# # ✅ Extract farms and fields
# api_farms_data = defaultdict(list)
# for farm in api_data:
#     fields = [f["name"] for f in farm.get("fields", [])]
#     api_farms_data[farm["name"]] = fields

# print(f"✅ Total Farms from API: {len(api_farms_data)}")
# print(f"📄 Sample Data: {dict(list(api_farms_data.items())[:3])}")

# # ===================== NORMALIZE FARM NAMES =====================
# def normalize_farm_name(name):
#     name = name.lower()
#     name = re.sub(r'^test\s*', '', name)
#     name = re.sub(r'[^\w\s]', ' ', name)
#     name = re.sub(r'\s+', ' ', name).strip()
#     return name

# # ✅ Normalized API farm names mapping
# normalized_api_farms = {normalize_farm_name(farm): farm for farm in api_farms_data.keys()}

# # ===================== PROCESSED FIELDS LOG =====================
# processed_log = "processed_fields.csv"

# if not os.path.exists(processed_log):
#     with open(processed_log, "w", newline="", encoding="utf-8") as f:
#         writer = csv.writer(f)
#         writer.writerow(["Farm_Name", "Field_Name"])

# def is_field_processed(farm, field):
#     if not os.path.exists(processed_log):
#         return False
#     with open(processed_log, "r", newline="", encoding="utf-8") as f:
#         reader = csv.DictReader(f)
#         for row in reader:
#             if row["Farm_Name"] == farm and row["Field_Name"] == field:
#                 return True
#     return False

# def log_field_as_processed(farm, field):
#     with open(processed_log, "a", newline="", encoding="utf-8") as f:
#         writer = csv.writer(f)
#         writer.writerow([farm, field])

# # ===================== LOGIN INTO SYSTEM =====================
# try:
#     print("🌎 Opening website...")
#     driver.get("https://pepsico.croptrak.com")

#     print("⌛ Entering username...")
#     wait.until(EC.presence_of_element_located((By.ID, "userName"))).send_keys("cassi@westernpotatoes.com")
#     time.sleep(1)

#     print("⌛ Entering password...")
#     wait.until(EC.presence_of_element_located((By.ID, "password"))).send_keys("4673Hope!!")
#     time.sleep(1)

#     print("⌛ Clicking login...")
#     wait.until(EC.element_to_be_clickable((By.ID, "login-button"))).click()

#     print("⌛ Waiting for dashboard...")
#     wait.until(EC.presence_of_element_located((By.XPATH, '//button[@data-toggle="offcanvas"]')))
#     print("✅ Login successful!")

#     # Navigate to Worklists
#     driver.find_element(By.XPATH, "/html/body/div[2]/header/section[1]/button").click()
#     time.sleep(2)
#     driver.find_element(By.XPATH, "//span[text()='Worklists']").click()
#     time.sleep(2)
#     driver.find_element(By.XPATH, '//*[@id="filterCategoriesBtn"]').click()
#     time.sleep(2)
#     print("✅ Navigation successful!")

#     try:
#         driver.find_element(By.XPATH, "//tbody/tr/td[2][text()='2026']")
#         print("✅ Year 2026 is present in the table!")
#     except:
#         print("⚠️ Year 2026 is NOT found in the table!")
#     time.sleep(5)

#     # Click Asset Management
#     try:
#         asset_management = driver.find_element(By.XPATH, "//td[text()='Asset Management']")
#         asset_management.click()
#         print("🖱️ Clicked on 'Asset Management' successfully!")
#     except:
#         print("❌ 'Asset Management' option not found!")
#     time.sleep(2)

#     # Click Apply
#     driver.find_element(By.XPATH, "//button[text()='Apply']").click()
#     print("✅ Clicked on 'Apply' button successfully!")
#     time.sleep(10)

#     # Click Create Fields
#     driver.find_element(By.XPATH, "//h4[@title='Create Fields']").click()
#     print("✅ Clicked on 'Create Fields' successfully!")
#     time.sleep(10)

#     # ===================== EXTRACT SYSTEM FARMS =====================
#     def get_all_rows():
#         return driver.find_elements(By.XPATH, "//tbody[@role='presentation']/tr[@role='row']")

#     system_farms = []
#     rows = get_all_rows()
#     for row in rows:
#         try:
#             farm_name = row.find_element(By.XPATH, ".//td[@aria-colindex='4']").text.strip()
#             if farm_name and farm_name != "*farm":
#                 system_farms.append(farm_name)
#         except:
#             continue

#     normalized_system_farms = {normalize_farm_name(farm): farm for farm in system_farms}
#     normalized_system_names = set(normalized_system_farms.keys())
#     normalized_api_names = set(normalized_api_farms.keys())

#     matching_farms = normalized_system_names & normalized_api_names
#     print(f"\n✅ Matching Farms: {len(matching_farms)} found")

#     # ===================== PROCESS MATCHING FARMS =====================
    

               
#     fields_added = 0
#     fields_skipped = 0
#     fields_not_found = 0
#     total_system_fields = 0

#     for norm_name in matching_farms:
#         system_name = normalized_system_farms[norm_name]
#         api_name = normalized_api_farms[norm_name]
#         fields = api_farms_data[api_name]

#         print(f"\n🔹 Processing Farm: {system_name} | Total Fields: {len(fields)}")

#         for idx, field_value in enumerate(fields, start=1):
#             total_system_fields += 1

#             if is_field_processed(system_name, field_value):
#                 print(f"    ⚠️ Skipping already processed field: {field_value}")
#                 fields_skipped += 1
#                 continue

#             try:
#                 rows = get_all_rows()
#                 target_row = None
#                 for row in rows:
#                     try:
#                         farm_text = row.find_element(By.XPATH, ".//td[@aria-colindex='4']").text.strip()
#                         if farm_text == system_name:
#                             target_row = row
#                             break
#                     except:
#                         continue

#                 if not target_row:
#                     print(f"    ❌ Could not find row for {system_name}")
#                     fields_not_found += 1
#                     continue

#                 open_form_link = target_row.find_element(By.XPATH, ".//td[@aria-colindex='1']/a[contains(text(), 'Open Form')]")
#                 print(f"    [{idx}/{len(fields)}] Opening form for field: {field_value}")
#                 open_form_link.click()
#                 time.sleep(2)

#                 input_field = WebDriverWait(driver, 10).until(
#                     EC.presence_of_element_located((By.XPATH, '//*[@id="fic_2444_0"]/div/div[1]/input'))
#                 )

#                 existing_value = input_field.get_attribute("value").strip()
#                 time.sleep(5)

#                 if existing_value:
#                     print(f"        ℹ️ Existing data found: '{existing_value}' → Clicking Add New")
#                     addnew = WebDriverWait(driver, 10).until(
#                         EC.element_to_be_clickable((By.XPATH, '//*[@id="addnewFormB"]/span'))
#                     )
#                     addnew.click()
#                     time.sleep(5)
#                     input_field = WebDriverWait(driver, 10).until(
#                         EC.presence_of_element_located((By.XPATH, '//*[@id="fic_2444_0"]/div/div[1]/input'))
#                     )

#                 final_value = f"26 {field_value}"
#                 input_field.send_keys(final_value)
#                 print(f"        ✅ Entered: {final_value}")

#                 log_field_as_processed(system_name, field_value)
#                 fields_added += 1

#                 # Back to main list
#                 driver.execute_script("window.history.go(-1)")
#                 WebDriverWait(driver, 15).until(
#                     EC.presence_of_all_elements_located((By.XPATH, "//tbody[@role='presentation']/tr[@role='row']"))
#                 )

#             except Exception as e:
#                 print(f"    ❌ Error entering field '{field_value}' for farm '{system_name}': {str(e)}")
#                 driver.execute_script("window.history.go(-1)")
#                 time.sleep(2)

#     # ===================== EMAIL REPORT =====================
#     def send_email_outlook():
#         smtp_server = "smtp.office365.com"
#         smtp_port = 587
#         sender_email = "navya.ella@tapinnov.com"
#         sender_password = "Uday@62892"
#         receiver_email = "navya.ella@tapinnov.com"

   

#         subject = "CropTrak Field Automation Report"
#         body = f"""
#         <html>
#         <body>
#             <h2>CropTrak Automation Summary</h2>
#             <p>Dear Team,</p>
#             <p>The automation run has completed successfully. Below is the summary:</p>
#             <table border="1" cellpadding="6" cellspacing="0">
#                 <tr><th>Metric</th><th>Count</th></tr>
#                 <tr><td>Total System Fields</td><td>{total_system_fields}</td></tr>
#                 <tr><td>Fields Added</td><td>{fields_added}</td></tr>
#                 <tr><td>Fields Skipped (Already Added)</td><td>{fields_skipped}</td></tr>
#                 <tr><td>Fields Not Found</td><td>{fields_not_found}</td></tr>
#             </table>
#             <br>
#             <p>Regards,<br>Automation Bot</p>
#         </body>
#         </html>
#         """

#         msg = MIMEMultipart()
#         msg['From'] = sender_email
#         msg['To'] = receiver_email
#         msg['Subject'] = subject
#         msg.attach(MIMEText(body, "html"))

#         try:
#             with smtplib.SMTP(smtp_server, smtp_port) as server:
#                 server.starttls()
#                 server.login(sender_email, sender_password)
#                 server.sendmail(sender_email, receiver_email, msg.as_string())
#             print("📧 Email sent successfully!")
#         except Exception as e:
#             print(f"❌ Failed to send email: {e}")

#     send_email_outlook()

#     print("\n🎯 All matched farms and fields processed successfully!")
       
    

#     # ===================== EMAIL REPORT =====================
    

      

# except Exception as e:
#     print("❌ Error:", e)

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
import csv
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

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
    if hasattr(backend, "get_token"):
        api_token = backend.get_token()
    elif hasattr(backend, "token"):
        api_token = backend.token
    else:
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
url = "https://tatervision-qa-api.azurewebsites.net/api/Farms?seasonId=3275a34c-5257-4396-b884-f200d3b2a9f1"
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

normalized_api_farms = {normalize_farm_name(farm): farm for farm in api_farms_data.keys()}

# ===================== PROCESSED FIELDS LOG =====================
processed_log = "processed_fields.csv"

if not os.path.exists(processed_log):
    with open(processed_log, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Farm_Name", "Field_Name"])

def is_field_processed(farm, field):
    if not os.path.exists(processed_log):
        return False
    with open(processed_log, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["Farm_Name"] == farm and row["Field_Name"] == field:
                return True
    return False

def log_field_as_processed(farm, field):
    with open(processed_log, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([farm, field])

# ===================== TRACKERS FOR EMAIL =====================
fields_added_list = defaultdict(list)
fields_failed_list = defaultdict(list)
fields_skipped_list = defaultdict(list)
year_2026_found = False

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

    # Check 2026 year availability
    try:
        driver.find_element(By.XPATH, "//tbody/tr/td[2][text()='2026']")
        print("✅ Year 2026 is present in the table!")
        year_2026_found = True
    except:
        print("⚠️ Year 2026 is NOT found in the table!")
        year_2026_found = False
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

    fields_added = 0
    fields_skipped = 0
    fields_not_found = 0
    total_system_fields = 0

    # ===================== PROCESS MATCHING FARMS =====================
    for norm_name in matching_farms:
        system_name = normalized_system_farms[norm_name]
        api_name = normalized_api_farms[norm_name]
        fields = api_farms_data[api_name]

        print(f"\n🔹 Processing Farm: {system_name} | Total Fields: {len(fields)}")

        for idx, field_value in enumerate(fields, start=1):
            total_system_fields += 1

            if is_field_processed(system_name, field_value):
                fields_skipped_list[system_name].append(field_value)
                print(f"    ⚠️ Skipping already processed field: {field_value}")
                fields_skipped += 1
                continue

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
                    fields_not_found += 1
                    fields_failed_list[system_name].append(field_value)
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

                log_field_as_processed(system_name, field_value)
                fields_added_list[system_name].append(field_value)
                fields_added += 1

                # Back to main list
                driver.execute_script("window.history.go(-1)")
                WebDriverWait(driver, 15).until(
                    EC.presence_of_all_elements_located((By.XPATH, "//tbody[@role='presentation']/tr[@role='row']"))
                )

            except Exception as e:
                print(f"    ❌ Error entering field '{field_value}' for farm '{system_name}': {str(e)}")
                driver.execute_script("window.history.go(-1)")
                time.sleep(2)
                fields_failed_list[system_name].append(field_value)

    # ===================== EMAIL REPORT =====================
    def send_email_outlook():
        smtp_server = "smtp.office365.com"
        smtp_port = 587
        sender_email = "navya.ella@tapinnov.com"
        sender_password = "Uday@62892"
        receiver_email = "navya.ella@tapinnov.com"

        matching_farm_list_html = "".join([f"<li>{normalized_system_farms[f]}</li>" for f in sorted(matching_farms)])
        not_matching_api = normalized_api_names - normalized_system_names
        not_matching_system = normalized_system_names - normalized_api_names
        not_matching_farms = sorted(not_matching_api.union(not_matching_system))
        not_matching_farm_list_html = "".join([f"<li>{f}</li>" for f in not_matching_farms])

        fields_added_list_html = "".join([f"<li><b>{farm}</b>: {', '.join(fields)}</li>" for farm, fields in fields_added_list.items()])
        fields_failed_list_html = "".join([f"<li><b>{farm}</b>: {', '.join(fields)}</li>" for farm, fields in fields_failed_list.items()])
        fields_skipped_list_html = "".join([f"<li><b>{farm}</b>: {', '.join(fields)}</li>" for farm, fields in fields_skipped_list.items()])

        year_status_html = (
            "<span style='color:green; font-weight:bold;'>✅ Year 2026 found in table</span>"
            if year_2026_found
            else "<span style='color:red; font-weight:bold;'>❌ Year 2026 NOT found in table</span>"
        )

        subject = "🌾 CropTrak Automation Detailed Report"
        body = f"""
        <html>
        <body style="font-family:Arial, sans-serif; background-color:#f8f9fa; padding:15px;">
            <h2 style="color:#2d7d9a;">🌾 CropTrak Automation Summary Report</h2>
            <p>Dear Team,</p>
            <p>The automation run has completed. Below are the details:</p>

            <h3 style="color:#1e90ff;">📊 Summary</h3>
            <table border="1" cellpadding="8" cellspacing="0" style="border-collapse:collapse; background-color:#fff;">
                <tr style="background-color:#2d7d9a; color:white;">
                    <th>Metric</th><th>Count</th>
                </tr>
                <tr><td>Total System Fields</td><td>{total_system_fields}</td></tr>
                <tr><td>Fields Added</td><td style="color:green; font-weight:bold;">{fields_added}</td></tr>
                <tr><td>Fields Skipped</td><td style="color:grey; font-weight:bold;">{fields_skipped}</td></tr>
                <tr><td>Fields Failed</td><td style="color:red; font-weight:bold;">{fields_not_found}</td></tr>
                <tr><td>Total Matching Farms</td><td style="color:green; font-weight:bold;">{len(matching_farms)}</td></tr>
                <tr><td>Total Not Matching Farms</td><td style="color:red; font-weight:bold;">{len(not_matching_farms)}</td></tr>
            </table>

            <h3 style="color:#228B22;">✅ Matching Farms</h3>
            <ul style="color:green; font-weight:bold;">{matching_farm_list_html}</ul>

            <h3 style="color:#B22222;">❌ Not Matching Farms</h3>
            <ul style="color:red; font-weight:bold;">{not_matching_farm_list_html}</ul>

            <h3 style="color:#1e90ff;">🔹 Fields Added Successfully</h3>
            <ul style="color:#1e90ff;">{fields_added_list_html}</ul>

            <h3 style="color:#FF8C00;">⚠️ Fields Failed to Enter</h3>
            <ul style="color:#FF8C00;">{fields_failed_list_html}</ul>

            <h3 style="color:#808080;">🟤 Fields Skipped (Already Added)</h3>
            <ul style="color:#808080;">{fields_skipped_list_html}</ul>

            <h3 style="color:#8B008B;">📅 Year 2026 Status</h3>
            <p>{year_status_html}</p>

            <br><p>Regards,<br><b>Automation Bot</b></p>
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
            print("📧 Detailed Email sent successfully!")
        except Exception as e:
            print(f"❌ Failed to send email: {e}")

    send_email_outlook()
    print("\n🎯 All matched farms and fields processed successfully!")

except Exception as e:
    print("❌ Error:", e)

