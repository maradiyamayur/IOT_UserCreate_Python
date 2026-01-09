# utils/system_users_page.py

import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select


class SystemUsersPage:
    """
    Page Object for the 'System Users' area, including:
      - navigation to System Users
      - search user
      - create user
      - edit user contact roles
    """

    def __init__(self, driver, wait):
        self.driver = driver
        self.wait = wait

    # --------------------- low-level helpers ---------------------

    def js_click(self, elem):
        self.driver.execute_script("arguments[0].click();", elem)

    # --------------------- navigation & search -------------------

    def nav_to_system_users(self):
        """
        Open side nav -> Administration -> System Users.

        If we are ALREADY on the System Users page (search field visible),
        do nothing.
        """
        try:
            # If the System Users search field is present, we are already there
            self.wait.until(EC.presence_of_element_located((By.XPATH, "//input[contains(@id,'search_field')]")))
            return
        except Exception:
            pass  # Not on System Users, continue

        self.driver.find_element(By.ID, "t_Button_navControl").click()
        time.sleep(0.3)
        self.driver.find_element(By.ID, "t_TreeNav_10").click()
        time.sleep(0.3)
        sys_link = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='System Users']")))
        self.js_click(sys_link)
        time.sleep(1)

    def clear_search_field_if_present(self):
        """Clear search box using remove icon if present."""
        try:
            remove_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//span[@class='a-Icon icon-remove']")))
            self.js_click(remove_btn)
            time.sleep(0.3)
        except Exception:
            pass  # ignore if not present

    def search_user(self, username: str):
        """Type username into system users search and click Go."""
        search_field = self.wait.until(EC.presence_of_element_located((By.XPATH, "//input[contains(@id,'search_field')]")))
        search_field.clear()
        search_field.send_keys(username)
        go_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH,"//button[contains(@id,'search_button')]//span[contains(text(),'Go')]",)))
        self.js_click(go_btn)
        time.sleep(2)

    # --------------------- contact roles table -------------------

    def _get_contact_roles_table(self):
        table_xpath = "//table[@aria-label='Setup Contact Roles']"
        table = self.wait.until(EC.presence_of_element_located((By.XPATH, table_xpath)))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", table)
        time.sleep(0.3)
        return table

    def get_existing_contact_roles(self, contact_roles_list):
        """
        Read assigned roles from the Setup Contact Roles table.
        Returns list of selected role names (cleaned, de-duplicated, in order).
        """
        table = self._get_contact_roles_table()
        tbody = table.find_element(By.TAG_NAME, "tbody")
        rows = tbody.find_elements(By.TAG_NAME, "tr")

        existing_roles = []
        for row in rows:
            # First, try from <select>
            try:
                select_elem = row.find_element(By.XPATH, ".//td[2]//select")
                sel = Select(select_elem)
                selected_text = sel.first_selected_option.text.strip()
                if selected_text:
                    existing_roles.append(selected_text)
                    continue
            except Exception:
                pass

            # Fallback: parse text in second td
            try:
                cols = row.find_elements(By.TAG_NAME, "td")
                if len(cols) >= 2:
                    lines = [
                        ln.strip()
                        for ln in cols[1].text.splitlines()
                        if ln.strip()
                    ]
                    chosen = None

                    # Prefer exact matches from contact_roles_list, if provided
                    for ln in reversed(lines):
                        if ln in contact_roles_list:
                            chosen = ln
                            break

                    if not chosen:
                        # Choose last short-ish line
                        for ln in reversed(lines):
                            if ln and len(ln) < 60:
                                chosen = ln
                                break

                    if chosen:
                        existing_roles.append(chosen)
            except Exception:
                continue

        # Deduplicate while preserving order
        seen = set()
        clean_roles = []
        for r in existing_roles:
            if r not in seen:
                seen.add(r)
                clean_roles.append(r)

        return clean_roles

    def get_contact_roles_row_count(self) -> int:
        """Return number of rows in the contact roles table."""
        table = self._get_contact_roles_table()
        tbody = table.find_element(By.TAG_NAME, "tbody")
        rows = tbody.find_elements(By.TAG_NAME, "tr")
        return len(rows)

    def add_missing_roles(self, missing_roles, start_index=1):
        """
        Add missing roles via Add Row -> select -> (no submit).
        Uses same f04_000X pattern you already use.
        """
        for idx, role in enumerate(missing_roles, start=start_index):
            addRow_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//span[normalize-space()='Add Row']")))
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", addRow_btn)
            time.sleep(0.2)
            self.js_click(addRow_btn)
            time.sleep(0.3)

            dynamic_xpath = f"//select[@id='f04_000{idx}']"
            contact_role_dropdown = self.wait.until(EC.presence_of_element_located((By.XPATH, dynamic_xpath)))
            Select(contact_role_dropdown).select_by_visible_text(role)
            time.sleep(0.2)
            print(f"Role '{role}' added in Dropdown")

    def submit_contact_roles(self):
        """
        Click the Submit button for contact roles changes.

        This is the same as your submit_and_return_to_system_users,
        but only does the submit (no navigation).
        """
        submit_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@id='B575817168832132811']")))
        self.js_click(submit_btn)
        time.sleep(1)

    # --------------------- user existence helpers -------------------

    def user_exists_in_list(self, username: str) -> bool:
        """Check if the username is shown in the System Users table."""
        elems = self.driver.find_elements(By.XPATH, f"//td[normalize-space()='{username}']")
        return bool(elems)

    def open_edit_for_user(self, username: str):
        """
        After searching for user, click the Edit icon for that row.

        Right now we assume only one row for that username,
        and we reuse your original Edit icon locator.
        """
        # (You could enhance this to find row by username if needed)
        edit_icon = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//img[@alt='Edit']")))
        self.js_click(edit_icon)
        time.sleep(0.5)

    # --------------------- create user form -------------------

    def click_create_user_button(self):
        btn = self.wait.until(
            EC.element_to_be_clickable((By.ID, "B575747789047695334"))
        )
        self.js_click(btn)
        time.sleep(0.5)

    def fill_new_user_form(self, data):
        """
        Fill the new user form using the same fields as your existing code.
        """
        org_dropdown = self.wait.until(EC.presence_of_element_located((By.ID, "P11_MASTER_ENTITY_ID")))
        Select(org_dropdown).select_by_visible_text(data["ORGANISATION_NAME"])
        print(f"Organisation '{data['ORGANISATION_NAME']}' is selected")

        self.driver.find_element(By.ID, "P11_OKTA_USER_1").click()
        self.driver.find_element(By.ID, "P11_FIRST_NAME").send_keys(data["FIRST_NAME"])
        self.driver.find_element(By.ID, "P11_LAST_NAME").send_keys(data["LAST_NAME"])
        self.driver.find_element(By.ID, "P11_USER_NAME").send_keys(data["SYSTEM_USER_NAME"])
        self.driver.find_element(By.ID, "P11_PASSWORD").send_keys(data["PASSWORD"])
        self.driver.find_element(By.ID, "P11_CONFIRM_PASSWORD").send_keys(data["PASSWORD"])
        self.driver.find_element(By.ID, "P11_EMAIL1").send_keys(data["EMAIL"])
        print("User details entered")

    def select_initial_contact_role(self):
        contact_dropdown = self.wait.until(EC.presence_of_element_located((By.ID, "P11_CONTACT_ROLE_ID")))
        Select(contact_dropdown).select_by_visible_text("IOTRON Pro")
        print("Initial contact role selected")

    def submit_create_user(self):
        create_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//button[.='Create']")))
        self.js_click(create_btn)
        time.sleep(1)
