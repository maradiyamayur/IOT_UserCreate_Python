# utils/users_roles_team_assignment.py

import time
from selenium.webdriver.common.by import By  # still imported if needed anywhere
from selenium.webdriver.support.ui import Select  # kept for compatibility
from selenium.webdriver.support import expected_conditions as EC  # kept
from selenium.webdriver.common.keys import Keys  # kept

from utils.user_roles_team_page import UserRolesTeamAssignmentPage


def assign_user_roles_and_teams(driver, wait, data):
    """
    High-level wrapper that uses the UserRolesTeamAssignmentPage Page Object
    to:
      - open the User Roles & Team Assignment screen
      - select client and user
      - assign RW role
      - navigate back to System Users and clear search

    Function name, parameters, and behavior are preserved.
    """

    page = UserRolesTeamAssignmentPage(driver, wait)

    # --------------------------- MAIN FLOW START ------------------------------

    # Navigate to Users Roles & Team Assignment
    page.open_from_iotron()

    # Select client
    page.select_client(data["ORGANISATION_NAME"])

    # Select user and move → right side
    page.select_user_and_move(
        first_name=data["FIRST_NAME"],
        last_name=data["LAST_NAME"],
        system_user_name=data["SYSTEM_USER_NAME"],
    )

    # Extract client code from username
    username = data["SYSTEM_USER_NAME"]
    client_code = page.get_client_code_from_username(username)
    print("Extracted Client Code:", client_code)

    # Assign Read Write / <CLIENT>_RW role
    page.assign_rw_role(client_code)

    # --------------------- RETURN TO SYSTEM USERS -----------------------------

    ok = page.navigate_back_to_system_users()
    if ok:
        page.clear_search_field_if_present()
        time.sleep(0.5)
    else:
        print("WARN: Next loop will try to recover.")
        time.sleep(1)







# import time
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import Select
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.common.keys import Keys
#
#
# def assign_user_roles_and_teams(driver, wait, data):
#
#     # --------------------------- Helper Utilities -----------------------------
#
#     def js_click(elem):
#         driver.execute_script("arguments[0].click();", elem)
#
#     def is_on_system_users_page():
#         try:
#             driver.find_element(By.XPATH, "//input[contains(@id,'search_field')]")
#             driver.find_element(By.ID, "B575747789047695334")
#             return True
#         except:
#             return False
#
#     # Robust remove-filter logic
#     def clear_search_field_if_present():
#         time.sleep(0.3)
#
#         # 1) Try remove icon
#         try:
#             remove_btn = driver.find_element(By.XPATH, "//span[@class='a-Icon icon-remove']")
#             js_click(remove_btn)
#             time.sleep(0.3)
#             print("DEBUG: Cleared by remove icon.")
#             return
#         except:
#             pass
#
#         # 2) Try JS clear + trigger input event
#         try:
#             search_input = driver.find_element(By.XPATH, "//input[contains(@id,'search_field')]")
#             driver.execute_script("arguments[0].value=''; arguments[0].dispatchEvent(new Event('input', {bubbles:true}));",search_input)
#             print("DEBUG: Cleared via JS input reset.")
#
#             # Click Go after clear
#             try:
#                 go_btn = driver.find_element(By.XPATH, "//button[contains(@id,'search_button')]//span[contains(text(),'Go')]")
#                 js_click(go_btn)
#                 print("DEBUG: Clicked Go after JS clear.")
#                 time.sleep(0.5)
#             except:
#                 pass
#
#             return
#         except:
#             pass
#
#         # 3) Final fallback: Ctrl+A + Backspace
#         try:
#             search_input = driver.find_element(By.XPATH, "//input[contains(@id,'search_field')]")
#             search_input.click()
#             search_input.send_keys(Keys.CONTROL, 'a')
#             search_input.send_keys(Keys.BACKSPACE)
#             print("DEBUG: Cleared via keyboard.")
#
#             try:
#                 go_btn = driver.find_element(By.XPATH, "//button[contains(@id,'search_button')]//span[contains(text(),'Go')]")
#                 js_click(go_btn)
#                 time.sleep(0.5)
#             except:
#                 pass
#
#             return
#         except:
#             print("DEBUG: No search field to clear.")
#
#     def try_click_nav_control():
#         for _ in range(8):
#             try:
#                 nav_btn = driver.find_element(By.ID, "t_Button_navControl")
#                 js_click(nav_btn)
#                 time.sleep(0.2)
#                 return True
#             except:
#                 time.sleep(0.2)
#         return False
#
#     def try_open_admin_tree():
#         for _ in range(8):
#             try:
#                 tree_admin = driver.find_element(By.ID, "t_TreeNav_10")
#                 js_click(tree_admin)
#                 time.sleep(0.2)
#                 return True
#             except:
#                 time.sleep(0.2)
#         return False
#
#     def try_click_system_users_link():
#         # Method 1 – normal wait
#         try:
#             sys_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='System Users']")))
#             js_click(sys_link)
#             time.sleep(0.5)
#             return True
#         except:
#             pass
#
#         # Method 2 – simple find
#         try:
#             elems = driver.find_elements(By.XPATH, "//a[normalize-space()='System Users']")
#             if elems:
#                 js_click(elems[0])
#                 time.sleep(0.5)
#                 return True
#         except:
#             pass
#
#         # Method 3 – raw JS XPATH click
#         try:
#             clicked = driver.execute_script(
#                 """var x=document.evaluate("//a[normalize-space(text())='System Users']",
#                 document,null,XPathResult.ORDERED_NODE_SNAPSHOT_TYPE,null);
#                 if(x.snapshotLength>0){x.snapshotItem(0).click(); return true;} return false;"""
#             )
#             if clicked:
#                 time.sleep(0.5)
#                 return True
#         except:
#             pass
#
#         return False
#
#     def navigate_back_to_system_users():
#         if is_on_system_users_page():
#             return True
#
#         print("DEBUG: Navigating back to System Users...")
#
#         # Step 1: Try clicking FCH
#         try:
#             FCH = driver.find_element(By.XPATH, "//span[normalize-space()='FCH']")
#             js_click(FCH)
#             time.sleep(0.4)
#         except:
#             print("DEBUG: FCH not found; skipping.")
#
#         # Step 2: Try navigation loops
#         for attempt in range(4):
#             try_click_nav_control()
#             try_open_admin_tree()
#
#             if try_click_system_users_link():
#                 # Confirm page load
#                 for _ in range(8):
#                     if is_on_system_users_page():
#                         print("DEBUG: Arrived at System Users.")
#                         return True
#                     time.sleep(0.2)
#
#         print("DEBUG: Could NOT return to System Users after all attempts.")
#         return False
#
#     # --------------------------- MAIN FLOW START ------------------------------
#
#     driver.find_element(By.XPATH, "//span[normalize-space()='IOTRON']").click()
#     print("Clicked on IOTRON System")
#     time.sleep(2)
#
#     driver.find_element(By.XPATH, "//button[@id='t_Button_navControl']").click()
#     print("Side bar menu clicked")
#     driver.find_element(By.XPATH, "//span[normalize-space()='Operations']").click()
#     print("Operation menu clicked")
#     driver.find_element(By.XPATH, "//span[normalize-space()='User Configuration']").click()
#     print("User Configuration menu clicked")
#     driver.find_element(By.XPATH, "//a[normalize-space()='Users Roles & Team Assignment']").click()
#     print("User Roles & Team Assignment menu clicked")
#
#     client_dropdown = wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P534_CLIENT_MASTER_ENTITY_ID']")))
#     client_dropdown.click()
#     Select(client_dropdown).select_by_visible_text(data["ORGANISATION_NAME"])
#     print(f"Client '{data['ORGANISATION_NAME']}' is selected")
#
#     users_shuttle = wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P534_USERS_LEFT']")))
#     Select(users_shuttle).select_by_visible_text(f"{data['FIRST_NAME']} {data['LAST_NAME']} - {data['SYSTEM_USER_NAME']}")
#     print(f"User '{data['SYSTEM_USER_NAME']}' selected")
#
#     driver.find_element(By.ID, 'P534_USERS_MOVE').click()
#     print(f"User '{data['SYSTEM_USER_NAME']}' moved")
#
#     username = data['SYSTEM_USER_NAME']
#     client_code = username.rpartition("_")[2]
#     print("Extracted Client Code:", client_code)
#
#     role_dropdown = wait.until(EC.presence_of_element_located((By.ID, 'P534_ROLE')))
#
#     if "Read Write" in driver.page_source:
#         Select(role_dropdown).select_by_visible_text("Read Write")
#         print("Role selected - Read Write")
#         try:
#             driver.find_element(By.ID, 'P525_CREATE').click()
#         except:
#             pass
#     else:
#         dynamic_role = f"{client_code}_RW"
#         print("Trying to select :", dynamic_role)
#
#         dropdown = Select(role_dropdown)
#         selected = False
#
#         for option in dropdown.options:
#             if dynamic_role in option.text:
#                 option.click()
#                 print("Role selected -", option.text)
#                 selected = True
#                 break
#
#         try:
#             driver.find_element(By.ID, 'P525_CREATE').click()
#         except:
#             pass
#
#     time.sleep(1)
#
#     # --------------------- RETURN TO SYSTEM USERS -----------------------------
#
#     ok = navigate_back_to_system_users()
#     if ok:
#         clear_search_field_if_present()
#         time.sleep(0.5)
#     else:
#         print("WARN: Next loop will try to recover.")
#         time.sleep(1)












# import time
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import Select
# from selenium.webdriver.support import expected_conditions as EC
# # from utils.test_data import get_all_users
#
#
# def assign_user_roles_and_teams(driver, wait, data):
#
#     # data = get_all_users()
#     # ------------------------ Navigate to IOTRON ------------------------
#     driver.find_element(By.XPATH, "//span[normalize-space()='IOTRON']").click()
#     print("Clicked on IOTRON System")
#     time.sleep(2)
#
#     #----------------Navigate to the User Roles & Team Assignment---------
#     driver.find_element(By.XPATH, "//button[@id='t_Button_navControl']").click()
#     print("Side bar menu clicked")
#     driver.find_element(By.XPATH, "//span[normalize-space()='Operations']").click()
#     print("Operation menu clicked")
#     driver.find_element(By.XPATH, "//span[normalize-space()='User Configuration']").click()
#     print("User Configuration menu clicked")
#     driver.find_element(By.XPATH, "//a[normalize-space()='Users Roles & Team Assignment']").click()
#     print("User Roles & Team Assignment menu clicked")
#
#     client_dropdown = wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P534_CLIENT_MASTER_ENTITY_ID']")))
#     client_dropdown.click()
#     Select(client_dropdown).select_by_visible_text(data["ORGANISATION_NAME"])
#     print(f"Client '{data['ORGANISATION_NAME']}' is selected")
#
#     users_shuttle = wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P534_USERS_LEFT']")))
#     Select(users_shuttle).select_by_visible_text(f"{data['FIRST_NAME']} {data['LAST_NAME']} - {data['SYSTEM_USER_NAME']}")
#     # Select(users_shuttle).select_by_visible_text('Mayur Maradiya - MAYUR.MARADIYA_BELKO')
#     print(f"User '{data['SYSTEM_USER_NAME']}' selected")
#
#     driver.find_element(By.ID, 'P534_USERS_MOVE').click()
#     print(f"User '{data['SYSTEM_USER_NAME']}' moved")
#
#
#     username = data['SYSTEM_USER_NAME']
#     client_code = username.rpartition("_")[2]  # Extract last part → AUSOP
#     print("Extracted Client Code:", client_code)
#
#     role_dropdown = wait.until(EC.presence_of_element_located((By.ID, 'P534_ROLE')))
#
#     # 1. If "Read Write" exists → select it
#     if "Read Write" in driver.page_source:
#         Select(role_dropdown).select_by_visible_text("Read Write")
#         print("Role selected - Read Write")
#
#     # 2. Otherwise select <CLIENT>_RW (Example: AUSOP_RW)
#     else:
#         dynamic_role = f"{client_code}_RW"
#         print("Trying to select :", dynamic_role)
#
#         # Select using partial match (safer)
#         dropdown = Select(role_dropdown)
#         selected = False
#
#         for option in dropdown.options:
#             if dynamic_role in option.text:
#                 option.click()
#                 print("Role selected -", option.text)
#                 selected = True
#                 break
#
#         if not selected:
#             print("⚠️ No matching RW role found for", client_code)
#
#         driver.find_element(By.ID, 'P525_CREATE').click()
#         print("Read Write role given")
#
#

