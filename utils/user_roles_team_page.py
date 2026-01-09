# utils/user_roles_team_page.py

import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys


class UserRolesTeamAssignmentPage:
    """
    Page Object for:
      IOTRON → Operations → User Configuration →
      Users Roles & Team Assignment
    """

    def __init__(self, driver, wait):
        self.driver = driver
        self.wait = wait

    # --------------------------- Helper Utilities -----------------------------

    def js_click(self, elem):
        self.driver.execute_script("arguments[0].click();", elem)

    def is_on_system_users_page(self):
        """Heuristic: System Users page has search_field input and Create User button."""
        try:
            self.driver.find_element(By.XPATH, "//input[contains(@id,'search_field')]")
            self.driver.find_element(By.ID, "B575747789047695334")
            return True
        except Exception:
            return False

    # --------------------------- Navigation to Roles page ---------------------

    def open_from_iotron(self):
        """
        From the current session, navigate to:
          IOTRON → Operations → User Configuration → Users Roles & Team Assignment
        Uses the same locators and prints as your original code.
        """
        self.driver.find_element(By.XPATH, "//span[normalize-space()='IOTRON']").click()
        print("Clicked on IOTRON System")
        time.sleep(2)

        self.driver.find_element(By.XPATH, "//button[@id='t_Button_navControl']").click()
        print("Side bar menu clicked")

        self.driver.find_element(By.XPATH, "//span[normalize-space()='Operations']").click()
        print("Operation menu clicked")

        self.driver.find_element(By.XPATH, "//span[normalize-space()='User Configuration']").click()
        print("User Configuration menu clicked")

        self.driver.find_element(By.XPATH, "//a[normalize-space()='Users Roles & Team Assignment']").click()
        print("User Roles & Team Assignment menu clicked")

    # --------------------------- Client / User selection ----------------------

    def select_client(self, organisation_name: str):
        client_dropdown = self.wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P534_CLIENT_MASTER_ENTITY_ID']")))
        client_dropdown.click()
        Select(client_dropdown).select_by_visible_text(organisation_name)
        print(f"Client '{organisation_name}' is selected")

    def select_user_and_move(self, first_name: str, last_name: str, system_user_name: str):
        
        users_shuttle = self.wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P534_USERS_LEFT']")))
        Select(users_shuttle).select_by_visible_text(f"{first_name} {last_name} - {system_user_name}")
        print(f"User '{system_user_name}' selected")

        self.driver.find_element(By.ID, "P534_USERS_MOVE").click()
        print(f"User '{system_user_name}' moved")

    # --------------------------- Role selection logic -------------------------

    def get_client_code_from_username(self, username: str) -> str:
        """
        Extract the client code from username, same logic:
        username.rpartition("_")[2]
        """
        client_code = username.rpartition("_")[2]
        return client_code

    def get_role_dropdown(self):
        role_dropdown = self.wait.until(EC.presence_of_element_located((By.ID, "P534_ROLE")))
        return role_dropdown

    def assign_rw_role(self, client_code: str):
        """
        1. If 'Read Write' literal exists in page source → select it
        2. Else look for <CLIENT>_RW in dropdown options
        3. Try clicking P525_CREATE if present
        """
        role_dropdown = self.get_role_dropdown()

        if "Read Write" in self.driver.page_source:
            Select(role_dropdown).select_by_visible_text("Read Write")
            print("Role selected - Read Write")
            try:
                self.driver.find_element(By.ID, "P525_CREATE").click()
            except Exception:
                pass
        else:
            dynamic_role = f"{client_code}_RW"
            print("Trying to select :", dynamic_role)

            dropdown = Select(role_dropdown)
            selected = False
            for option in dropdown.options:
                if dynamic_role in option.text:
                    option.click()
                    print("Role selected -", option.text)
                    selected = True
                    break

            try:
                self.driver.find_element(By.ID, "P525_CREATE").click()
            except Exception:
                pass

        time.sleep(1)

    # --------------------------- Return to System Users -----------------------

    def clear_search_field_if_present(self):
        time.sleep(0.3)

        # 1) remove icon
        try:
            remove_btn = self.driver.find_element(By.XPATH, "//span[@class='a-Icon icon-remove']")
            self.js_click(remove_btn)
            time.sleep(0.3)
            print("DEBUG: Cleared by remove icon.")
            return
        except Exception:
            pass

        # 2) JS clear + input event
        try:
            search_input = self.driver.find_element(By.XPATH, "//input[contains(@id,'search_field')]")
            self.driver.execute_script(
                "arguments[0].value=''; "
                "arguments[0].dispatchEvent(new Event('input', {bubbles:true}));",search_input,)
            print("DEBUG: Cleared via JS input reset.")

            try:
                go_btn = self.driver.find_element(
                    By.XPATH,
                    "//button[contains(@id,'search_button')]//span[contains(text(),'Go')]",
                )
                self.js_click(go_btn)
                print("DEBUG: Clicked Go after JS clear.")
                time.sleep(0.5)
            except Exception:
                pass
            return
        except Exception:
            pass

        # 3) Keyboard fallback
        try:
            search_input = self.driver.find_element(
                By.XPATH, "//input[contains(@id,'search_field')]"
            )
            search_input.click()
            search_input.send_keys(Keys.CONTROL, "a")
            search_input.send_keys(Keys.BACKSPACE)
            print("DEBUG: Cleared via keyboard.")

            try:
                go_btn = self.driver.find_element(
                    By.XPATH,
                    "//button[contains(@id,'search_button')]//span[contains(text(),'Go')]",
                )
                self.js_click(go_btn)
                time.sleep(0.5)
            except Exception:
                pass
            return
        except Exception:
            print("DEBUG: No search field to clear.")

    def try_click_nav_control(self):
        for _ in range(8):
            try:
                nav_btn = self.driver.find_element(By.ID, "t_Button_navControl")
                self.js_click(nav_btn)
                time.sleep(0.2)
                return True
            except Exception:
                time.sleep(0.2)
        return False

    def try_open_admin_tree(self):
        for _ in range(8):
            try:
                tree_admin = self.driver.find_element(By.ID, "t_TreeNav_10")
                self.js_click(tree_admin)
                time.sleep(0.2)
                return True
            except Exception:
                time.sleep(0.2)
        return False

    def try_click_system_users_link(self):
        # Method 1 – normal wait
        try:
            sys_link = self.wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//a[normalize-space()='System Users']")
                )
            )
            self.js_click(sys_link)
            time.sleep(0.5)
            return True
        except Exception:
            pass

        # Method 2 – simple find
        try:
            elems = self.driver.find_elements(
                By.XPATH, "//a[normalize-space()='System Users']"
            )
            if elems:
                self.js_click(elems[0])
                time.sleep(0.5)
                return True
        except Exception:
            pass

        # Method 3 – raw JS XPATH click
        try:
            clicked = self.driver.execute_script(
                """var x=document.evaluate("//a[normalize-space(text())='System Users']",
                document,null,XPathResult.ORDERED_NODE_SNAPSHOT_TYPE,null);
                if(x.snapshotLength>0){x.snapshotItem(0).click(); return true;} return false;"""
            )
            if clicked:
                time.sleep(0.5)
                return True
        except Exception:
            pass

        return False

    def navigate_back_to_system_users(self):
        if self.is_on_system_users_page():
            return True

        print("DEBUG: Navigating back to System Users...")

        # Step 1: Try clicking FCH
        try:
            FCH = self.driver.find_element(By.XPATH, "//span[normalize-space()='FCH']")
            self.js_click(FCH)
            time.sleep(0.4)
        except Exception:
            print("DEBUG: FCH not found; skipping.")

        # Step 2: Try navigation loops
        for attempt in range(4):
            self.try_click_nav_control()
            self.try_open_admin_tree()

            if self.try_click_system_users_link():
                # Confirm page load
                for _ in range(8):
                    if self.is_on_system_users_page():
                        print("DEBUG: Arrived at System Users.")
                        return True
                    time.sleep(0.2)

        print("DEBUG: Could NOT return to System Users after all attempts.")
        return False
