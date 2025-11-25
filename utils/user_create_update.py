import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
#from utils.test_data import get_all_users


def create_or_edit_user(driver, wait, contact_roles, data):
    
    #---------------Get all variable data from Test_Data file-----------------#
    #data = get_all_users()
    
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
            #exact xpath for the contact roles report/table
            table_xpath = "//table[@aria-label='Setup Contact Roles']"
        
            # wait for the table and scroll it into view (helps with dynamic rendering)
            contact_roles_table = wait.until(EC.presence_of_element_located((By.XPATH, table_xpath)))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", contact_roles_table)
            time.sleep(0.5)
        
            # get tbody rows
            tbody = contact_roles_table.find_element(By.TAG_NAME, "tbody")
            rows = tbody.find_elements(By.TAG_NAME, "tr")
        
            existing_roles = []
            for row in rows:
                try:
                    # exact relative xpath to the select inside the row's second column
                    # Use a relative search from `row` so it's robust to table layout changes
                    select_elem = row.find_element(By.XPATH, ".//td[2]//select")
                    sel = Select(select_elem)
                    selected_text = sel.first_selected_option.text.strip()
                    if selected_text:
                        existing_roles.append(selected_text)
                        continue
                except Exception:
                    # fallback: try to pick a likely role line from the 2nd td text
                    try:
                        cols = row.find_elements(By.TAG_NAME, "td")
                        if len(cols) >= 2:
                            lines = [ln.strip() for ln in cols[1].text.splitlines() if ln.strip()]
                            # prefer any exact match to contact_roles (if available)
                            chosen = None
                            for ln in reversed(lines):
                                if ln in contact_roles:
                                    chosen = ln
                                    break
                            # otherwise take the last reasonably short line
                            if not chosen:
                                for ln in reversed(lines):
                                    if ln and len(ln) < 60:
                                        chosen = ln
                                        break
                            if chosen:
                                existing_roles.append(chosen)
                    except Exception:
                        # ignore this row if everything fails
                        continue
        
            #dedupe while preserving order
            seen = set()
            clean_roles = []
            for r in existing_roles:
                if r not in seen:
                    seen.add(r)
                    clean_roles.append(r)
        
            print(f"Found existing roles: {clean_roles}")

            # decide whether to skip: skip only if ALL required roles are present
            required_set = set(contact_roles)
            existing_set = set(clean_roles)

            if required_set.issubset(existing_set):
                print(f"✅ All required roles already assigned. Skipping role creation.")

            # cancel (use the cancel button id you used earlier)
                cancel_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@id='B575735688082695287']")))
                driver.execute_script("arguments[0].click();", cancel_btn)
                time.sleep(1)

            # remove search text (exact xpath you used earlier)
                remove_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[@class='a-Icon icon-remove']")))
                driver.execute_script("arguments[0].click();", remove_btn)
                time.sleep(0.5)

                return "SKIP"
            else:
                print("❗ User DOES NOT have all required roles. Updating roles now...")
                print("Existing roles:", clean_roles)
                print("Missing roles:", list(required_set - existing_set))

        except Exception as e:
            print(f"⚠️ Error checking contact roles: {e}")
            print("Proceeding to add/update roles by default...")
       
        for i, role in enumerate(contact_roles, start=1):
            addRow_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[normalize-space()='Add Row']")))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", addRow_btn)
            time.sleep(0.3)
            driver.execute_script("arguments[0].click();", addRow_btn)
            print("Add row button clicked")

            dynamic_xpath = f"//select[@id='f04_000{i}']"
            contact_role_dropdown = wait.until(EC.presence_of_element_located((By.XPATH, dynamic_xpath)))
            Select(contact_role_dropdown).select_by_visible_text(role)

            time.sleep(1)
            print(f"Role '{role}' added in dropdown")

        submit_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@id='B575817168832132811']")))
        driver.execute_script("arguments[0].click();", submit_btn)
        print("All contact roles added to existing user")
        time.sleep(1)
        
        # Go back to the FCH
        driver.find_element(By.XPATH, "//span[normalize-space()='FCH']").click()
        time.sleep(0.5)
        
        # Click on Side bar menu
        driver.find_element(By.ID, 't_Button_navControl').click()
        time.sleep(0.5)
        
        # Navigate to the Administrator
        driver.find_element(By.ID, 't_TreeNav_10').click()
        time.sleep(0.5)
        
        # Click on System User
        system_user = wait.until(EC.presence_of_element_located((By.XPATH, "//a[normalize-space()='System Users']")))
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", system_user)
        time.sleep(2)
        
        # Remove searched user on System User
        try:
            remove_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[@class='a-Icon icon-remove']")))
            driver.execute_script("arguments[0].click();", remove_btn)
            time.sleep(0.5)
        except Exception:
            pass
        
        return "EDITED"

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
        print(f" User '{data['SYSTEM_USER_NAME']}' successfully created")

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
        time.sleep(1)
        
        # Go back to the FCH
        driver.find_element(By.XPATH, "//span[normalize-space()='FCH']").click()
        time.sleep(0.5)
        
        # Click on Side bar menu
        driver.find_element(By.ID, 't_Button_navControl').click()
        time.sleep(0.5)
        
        # Navigate to the Administrator
        driver.find_element(By.ID, 't_TreeNav_10').click()
        time.sleep(0.5)
        
        # Click on System User
        system_user = wait.until(EC.presence_of_element_located((By.XPATH, "//a[normalize-space()='System Users']")))
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", system_user)
        time.sleep(2)
        
        # Remove searched user on System User
        try:
            remove_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[@class='a-Icon icon-remove']")))
            driver.execute_script("arguments[0].click();", remove_btn)
            time.sleep(0.5)
        except Exception:
            pass
        
        return "CREATED"
