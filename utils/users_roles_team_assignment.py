import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
# from utils.test_data import get_all_users


def assign_user_roles_and_teams(driver, wait, data):
    
    # data = get_all_users()
    # ------------------------ Navigate to IOTRON ------------------------
    driver.find_element(By.XPATH, "//span[normalize-space()='IOTRON']").click()
    print("Clicked on IOTRON System")
    time.sleep(2)
    
    #----------------Navigate to the User Roles & Team Assignment---------
    driver.find_element(By.XPATH, "//button[@id='t_Button_navControl']").click()
    print("Side bar menu clicked")
    driver.find_element(By.XPATH, "//span[normalize-space()='Operations']").click()
    print("Operation menu clicked")
    driver.find_element(By.XPATH, "//span[normalize-space()='User Configuration']").click()
    print("User Configuration menu clicked")
    driver.find_element(By.XPATH, "//a[normalize-space()='Users Roles & Team Assignment']").click()
    print("User Roles & Team Assignment menu clicked")
    
    client_dropdown = wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P534_CLIENT_MASTER_ENTITY_ID']")))
    client_dropdown.click()
    Select(client_dropdown).select_by_visible_text(data["ORGANISATION_NAME"])
    print(f"Client '{data['ORGANISATION_NAME']}' is selected")

    users_shuttle = wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P534_USERS_LEFT']")))
    Select(users_shuttle).select_by_visible_text(f"{data['FIRST_NAME']} {data['LAST_NAME']} - {data['SYSTEM_USER_NAME']}")
    # Select(users_shuttle).select_by_visible_text('Mayur Maradiya - MAYUR.MARADIYA_BELKO')
    print(f"User '{data['SYSTEM_USER_NAME']}' selected")
    
    driver.find_element(By.ID, 'P534_USERS_MOVE').click()
    print(f"User '{data['SYSTEM_USER_NAME']}' moved")
    

    username = data['SYSTEM_USER_NAME']
    client_code = username.rpartition("_")[2]  # Extract last part → AUSOP
    print("Extracted Client Code:", client_code)
    
    role_dropdown = wait.until(EC.presence_of_element_located((By.ID, 'P534_ROLE')))
    
    # 1. If "Read Write" exists → select it
    if "Read Write" in driver.page_source:
        Select(role_dropdown).select_by_visible_text("Read Write")
        print("Role selected - Read Write")
    
    # 2. Otherwise select <CLIENT>_RW (Example: AUSOP_RW)
    else:
        dynamic_role = f"{client_code}_RW"
        print("Trying to select :", dynamic_role)
    
        # Select using partial match (safer)
        dropdown = Select(role_dropdown)
        selected = False
    
        for option in dropdown.options:
            if dynamic_role in option.text:
                option.click()
                print("Role selected -", option.text)
                selected = True
                break
    
        if not selected:
            print("⚠️ No matching RW role found for", client_code)
    
        driver.find_element(By.ID, 'P525_CREATE').click()
        print("Read Write role given")
    
    
