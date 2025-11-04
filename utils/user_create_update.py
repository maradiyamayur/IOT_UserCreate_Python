import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
from utils.test_data import get_test_data


def create_or_edit_user(driver, wait, contact_roles):
    
    #---------------Get all variable data from Test_Data file-----------------#
    data = get_test_data()
    
    # ------------------------ Navigate to System User ------------------------
    driver.find_element(By.ID, 't_Button_navControl').click()
    print(driver.title)
    time.sleep(3)
    driver.find_element(By.ID, 't_TreeNav_10').click()
    time.sleep(6)
    
    #-----------System User menu clicked---------------------
    system_user = wait.until(EC.presence_of_element_located((By.XPATH, "//a[normalize-space()='System Users']")))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", system_user)
    time.sleep(1)
        
    clickable_element = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='System Users']")))
    driver.execute_script("arguments[0].click();", clickable_element)
    # system_user.click()
    time.sleep(3)
    print("System user clicked")

    # ------------------------ Search User ------------------------
    search_field = driver.find_element(By.XPATH, "//input[contains(@id,'search_field')]")
    search_field.send_keys(data["SYSTEM_USER_NAME"])
    driver.find_element(By.XPATH, "//button[contains(@id,'search_button')]//span[contains(text(),'Go')]").click()
    time.sleep(5)

    # ------------------------ Edit or Create User ------------------------
    logon_username = driver.find_elements(By.XPATH, f"//td[normalize-space()='{data['SYSTEM_USER_NAME']}']")
    
    
    #if data["SYSTEM_USER_NAME"] in driver.page_source:
    if logon_username:
        time.sleep(3)
        driver.find_element(By.XPATH, "//img[@alt='Edit']").click()
        print("User edit")
        
        # ------------------------ Check if contact roles already exist ------------------------
        try:
            contact_roles_table = wait.until(
                EC.presence_of_element_located((By.XPATH, "//table[@aria-label='Setup Contact Roles']"))
            )

            tbody = contact_roles_table.find_element(By.TAG_NAME, "tbody")
            rows = tbody.find_elements(By.TAG_NAME, "tr")

            if len(rows) > 0:
                print(f"✅ {len(rows)} contact role(s) already assigned. Skipping role creation.")
                return  # exit the function early — no need to add roles again
            else:
                print("ℹ️ No existing roles found. Proceeding to add new roles...")

        except Exception as e:
            print(f"⚠️ Error checking contact roles: {e}")
            print("Proceeding to add roles by default...")
        
        for i, role in enumerate(contact_roles, start=1):
            addRow_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[normalize-space()='Add Row']")))
            addRow_btn.click()
            print("Add row button clicked")

            dynamic_xpath = f"//select[@id='f04_000{i}']"
            contact_role_dropdown = wait.until(EC.presence_of_element_located((By.XPATH, dynamic_xpath)))
            Select(contact_role_dropdown).select_by_visible_text(role)

            time.sleep(1)
            print(f"Role '{role}' added in dropdown")

        submit_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@id='B575817168832132811']")))
        driver.execute_script("arguments[0].click();", submit_btn)
        print("All contact roles added to existing user")

    else:
        # Create New User
        wait.until(EC.element_to_be_clickable((By.ID, 'B575747789047695334'))).click()
        print("Create User button clicked")

        org_dropdown = wait.until(EC.presence_of_element_located((By.ID, 'P11_MASTER_ENTITY_ID')))
        Select(org_dropdown).select_by_visible_text(data["ORGANISATION_NAME"])
        print(f"Organisation '{data['ORGANISATION_NAME']}' is selected")

        driver.find_element(By.ID, 'P11_OKTA_USER_1').click()
        print("Is OKTA User NO selected")

        driver.find_element(By.ID, 'P11_FIRST_NAME').send_keys(data["FIRST_NAME"])
        driver.find_element(By.ID, 'P11_LAST_NAME').send_keys(data["LAST_NAME"])
        driver.find_element(By.ID, 'P11_USER_NAME').send_keys(data["SYSTEM_USER_NAME"])
        driver.find_element(By.ID, 'P11_PASSWORD').send_keys(data["PASSWORD"])
        driver.find_element(By.ID, 'P11_CONFIRM_PASSWORD').send_keys(data["PASSWORD"])
        driver.find_element(By.ID, 'P11_EMAIL1').send_keys(data["EMAIL"])
        print("User details entered")

        contact_dropdown = wait.until(EC.presence_of_element_located((By.ID, 'P11_CONTACT_ROLE_ID')))
        Select(contact_dropdown).select_by_visible_text('IOTRON Pro')
        print("Initial contact role selected")

        create_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[.='Create']")))
        driver.execute_script("arguments[0].click();", create_btn)
        print("User successfully created")

        for i, role in enumerate(contact_roles, start=1):
            addRow_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[normalize-space()='Add Row']")))
            addRow_btn.click()
            print("Add row button clicked")

            dynamic_xpath = f"//select[@id='f04_000{i}']"
            contact_role_dropdown = wait.until(EC.presence_of_element_located((By.XPATH, dynamic_xpath)))
            Select(contact_role_dropdown).select_by_visible_text(role)

            time.sleep(1)
            print(f"Role '{role}' added in dropdown")

        submit_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@id='B575817168832132811']")))
        driver.execute_script("arguments[0].click();", submit_btn)
        print("All contact roles added to new user")
