import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC

# Keep the same function name so your main.py can call it unchanged
def create_or_edit_user(driver, wait, contact_roles, data):
    """
    Create or edit a system user, ensure contact_roles are assigned.

    Returns:
      "SKIP"    -> user already has all required roles
      "EDITED"  -> existing user was updated with missing roles
      "CREATED" -> new user created and roles assigned
    """
    # -----------------------
    # small helper functions
    # -----------------------
    def js_click(elem):
        driver.execute_script("arguments[0].click();", elem)

    def nav_to_system_users():
        """Open side nav -> Administration -> System Users (keeps current approach)."""
        driver.find_element(By.ID, "t_Button_navControl").click()
        time.sleep(0.3)
        driver.find_element(By.ID, "t_TreeNav_10").click()
        time.sleep(0.3)
        sys_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='System Users']")))
        js_click(sys_link)
        time.sleep(1)

    def clear_search_field_if_present():
        """Clear search box using remove icon if present."""
        try:
            remove_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[@class='a-Icon icon-remove']")))
            js_click(remove_btn)
            time.sleep(0.3)
        except Exception:
            # ignore if not present
            pass

    def search_user(username):
        """Type username into system users search and click Go."""
        search_field = wait.until(EC.presence_of_element_located((By.XPATH, "//input[contains(@id,'search_field')]")))
        search_field.clear()
        search_field.send_keys(username)
        go_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(@id,'search_button')]//span[contains(text(),'Go')]")))
        js_click(go_btn)
        time.sleep(2)

    def get_existing_contact_roles():
        """
        Read assigned roles from the Setup Contact Roles table.
        Returns list of selected role names (cleaned, de-duplicated, in order).
        """
        table_xpath = "//table[@aria-label='Setup Contact Roles']"
        contact_roles_table = wait.until(EC.presence_of_element_located((By.XPATH, table_xpath)))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", contact_roles_table)
        time.sleep(0.3)

        tbody = contact_roles_table.find_element(By.TAG_NAME, "tbody")
        rows = tbody.find_elements(By.TAG_NAME, "tr")
        
        existing_roles = []
        for row in rows:
            try:
                # prefer to read the actual <select>'s selected option
                select_elem = row.find_element(By.XPATH, ".//td[2]//select")
                sel = Select(select_elem)
                selected_text = sel.first_selected_option.text.strip()
                if selected_text:
                    existing_roles.append(selected_text)
                    continue
            except Exception:
                pass

            # fallback parsing of the second TD
            try:
                cols = row.find_elements(By.TAG_NAME, "td")
                if len(cols) >= 2:
                    lines = [ln.strip() for ln in cols[1].text.splitlines() if ln.strip()]
                    chosen = None
                    # prefer exact matches from contact_roles (if provided)
                    for ln in reversed(lines):
                        if ln in contact_roles:
                            chosen = ln
                            break
                    if not chosen:
                        # lightweight heuristic: choose last short-ish line
                        for ln in reversed(lines):
                            if ln and len(ln) < 60:
                                chosen = ln
                                break
                    if chosen:
                        existing_roles.append(chosen)
            except Exception:
                continue

        # dedupe while preserving order
        seen = set()
        clean_roles = []
        for r in existing_roles:
            if r not in seen:
                seen.add(r)
                clean_roles.append(r)

        return clean_roles

    def add_missing_roles(missing_roles, start_index=1):
        """Add missing roles via Add Row -> select -> (do not submit)."""
        # NOTE: the caller will click Submit when ready
        for idx, role in enumerate(missing_roles, start=start_index):
            addRow_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[normalize-space()='Add Row']")))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", addRow_btn)
            time.sleep(0.2)
            js_click(addRow_btn)
            time.sleep(0.3)

            dynamic_xpath = f"//select[@id='f04_000{idx}']"
            contact_role_dropdown = wait.until(EC.presence_of_element_located((By.XPATH, dynamic_xpath)))
            Select(contact_role_dropdown).select_by_visible_text(role)
            time.sleep(0.2)
            print(f"Role '{role}' added in dropdown {dynamic_xpath}")

    def submit_and_return_to_system_users():
        """Click Submit and navigate back to System Users list, clearing search for next loop."""
        submit_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@id='B575817168832132811']")))
        js_click(submit_btn)
        time.sleep(1)

        # return to System Users page (FCH -> side nav -> Admin -> System Users)
        try:
            FCH = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[normalize-space()='FCH']")))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", FCH)
            js_click(FCH)
            #driver.find_element(By.XPATH, "//span[normalize-space()='FCH']").click()
            time.sleep(0.4)
        except Exception:
            # ignore if FCH not present
            pass

        driver.find_element(By.ID, "t_Button_navControl").click()
        time.sleep(0.3)
        driver.find_element(By.ID, "t_TreeNav_10").click()
        time.sleep(0.3)
        sys_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='System Users']")))
        js_click(sys_link)
        time.sleep(1)
        clear_search_field_if_present()

    # -----------------------
    # main flow starts here
    # -----------------------
    # Navigate to system users
    
    nav_to_system_users()
    print(driver.title)
    time.sleep(0.5)

    # Search target user
    search_user(data["SYSTEM_USER_NAME"])

    # Check whether user exists
    logon_username_elements = driver.find_elements(By.XPATH, f"//td[normalize-space()='{data['SYSTEM_USER_NAME']}']")

    if logon_username_elements:
        # Edit flow
        time.sleep(0.5)
        edit_icon = wait.until(EC.element_to_be_clickable((By.XPATH, "//img[@alt='Edit']")))
        js_click(edit_icon)
        print("User edit")

        # Read existing roles
        try:
            clean_roles = get_existing_contact_roles()
            print(f"Found existing roles: {clean_roles}")
        except Exception as e:
            print(f"⚠️ Error reading existing roles: {e}")
            clean_roles = []

        required_set = set(contact_roles)
        existing_set = set(clean_roles)

        if required_set.issubset(existing_set):
            # user already has all roles -> skip
            print("✅ All required roles already assigned. SKIP.")
            # click Cancel and clear search
            try:
                cancel_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@id='B575735688082695287']")))
                js_click(cancel_btn)
                time.sleep(0.4)
            except Exception:
                pass
            clear_search_field_if_present()
            return "SKIP"
        else:
            # Determine missing roles (only add missing ones)
            missing = list(required_set - existing_set)
            print("Missing roles:", missing)

            # If there are existing rows < len(contact_roles), we should continue adding missing roles,
            # start_index ensures we pick the proper f04_000X id. We compute the next free index by
            # counting existing rows and adding 1.
            try:
                # calculate the next index base by reading how many rows currently present
                contact_roles_table = wait.until(EC.presence_of_element_located((By.XPATH, "//table[@aria-label='Setup Contact Roles']")))
                tbody = contact_roles_table.find_element(By.TAG_NAME, "tbody")
                existing_rows = tbody.find_elements(By.TAG_NAME, "tr")
                next_index = len(existing_rows) + 1
            except Exception:
                next_index = 1

            add_missing_roles(missing_roles=missing, start_index=next_index)

            # submit and return
            submit_and_return_to_system_users()
            print("All contact roles added to existing user")
            return "EDITED"

    else:
        # Create flow
        wait.until(EC.element_to_be_clickable((By.ID, "B575747789047695334"))).click()
        print("Create User button clicked")

        org_dropdown = wait.until(EC.presence_of_element_located((By.ID, "P11_MASTER_ENTITY_ID")))
        Select(org_dropdown).select_by_visible_text(data["ORGANISATION_NAME"])
        print(f"Organisation '{data['ORGANISATION_NAME']}' is selected")

        driver.find_element(By.ID, "P11_OKTA_USER_1").click()
        driver.find_element(By.ID, "P11_FIRST_NAME").send_keys(data["FIRST_NAME"])
        driver.find_element(By.ID, "P11_LAST_NAME").send_keys(data["LAST_NAME"])
        driver.find_element(By.ID, "P11_USER_NAME").send_keys(data["SYSTEM_USER_NAME"])
        driver.find_element(By.ID, "P11_PASSWORD").send_keys(data["PASSWORD"])
        driver.find_element(By.ID, "P11_CONFIRM_PASSWORD").send_keys(data["PASSWORD"])
        driver.find_element(By.ID, "P11_EMAIL1").send_keys(data["EMAIL"])
        print("User details entered")

        # initial contact role
        contact_dropdown = wait.until(EC.presence_of_element_located((By.ID, "P11_CONTACT_ROLE_ID")))
        Select(contact_dropdown).select_by_visible_text("IOTRON Pro")
        print("Initial contact role selected")

        create_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[.='Create']")))
        js_click(create_btn)
        time.sleep(1)
        print(f"User '{data['SYSTEM_USER_NAME']}' successfully created")

        #---------- Add remaining contact roles (we will add all from contact_roles list or missing)
        #----------- compute missing roles relative to currently selected initial role
        
        try:
            clean_roles_new = get_existing_contact_roles()
        except Exception:
            clean_roles_new = []

        required_set = set(contact_roles)
        existing_set = set(clean_roles_new)
        missing = list(required_set - existing_set)

        # compute initial next index after 1 existing row
        add_missing_roles(missing_roles=missing, start_index=len(clean_roles_new) + 1)

        submit_and_return_to_system_users()
        print("All contact roles added to new user")
        return "CREATED"
    
    
    
        
        # try:
        #     assigned_after = get_existing_contact_roles()
        # except Exception:
        #     assigned_after = []
        #
        # required = set(contact_roles)
        # assigned_set = set(assigned_after)
        # missing = list(required - assigned_set)
        #
        # if missing:
        #     # next index after existing rows
        #     try:
        #         table = wait.until(EC.presence_of_element_located((By.XPATH, "//table[@aria-label='Setup Contact Roles']")))
        #         cur_rows = table.find_element(By.TAG_NAME, "tbody").find_elements(By.TAG_NAME, "tr")
        #         next_idx = len(cur_rows) + 1
        #     except Exception:
        #         next_idx = 1
        #
        #     add_missing_roles(missing, start_index=next_idx)
        #     submit_and_return_to_system_users()
        #     print("Added missing roles to new user")
        # else:
        #     # nothing to add - return to list and clear search
        #     try:
        #         driver.find_element(By.XPATH, "//span[normalize-space()='FCH']").click()
        #     except Exception:
        #         pass
        #     driver.find_element(By.ID, "t_Button_navControl").click()
        #     time.sleep(0.2)
        #     driver.find_element(By.ID, "t_TreeNav_10").click()
        #     time.sleep(0.2)
        #     js_click(wait.until(EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='System Users']"))))
        #     time.sleep(0.5)
        #     clear_search_field_if_present()
        #     print("No additional roles needed for new user")
        #
        # return "CREATED"