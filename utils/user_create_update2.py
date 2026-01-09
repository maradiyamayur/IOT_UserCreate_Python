import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select  # still used in some parts if needed
from selenium.webdriver.support import expected_conditions as EC

from utils.system_users_page import SystemUsersPage  # 👈 NEW IMPORT


def create_or_edit_user(driver, wait, contact_roles, data):
    """
    Create or edit a system user, ensure contact_roles are assigned.

    Returns:
      "SKIP"    -> user already has all required roles
      "EDITED"  -> existing user was updated with missing roles
      "CREATED" -> new user created and roles assigned
    """

    # Instantiate page object
    page = SystemUsersPage(driver, wait)

    # -----------------------
    # main flow starts here
    # -----------------------
    # Navigate to System Users (only if not already there)
    page.nav_to_system_users()
    print(driver.title)
    time.sleep(0.5)

    username = data["SYSTEM_USER_NAME"]

    # Search target user
    page.search_user(username)

    # Check whether user exists
    if page.user_exists_in_list(username):
        # ------------- Edit existing user flow -------------

        time.sleep(0.5)
        page.open_edit_for_user(username)
        print("User edit")

        # Read existing roles
        try:
            clean_roles = page.get_existing_contact_roles(contact_roles)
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
                cancel_btn = wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH, "//button[@id='B575735688082695287']")
                    )
                )
                page.js_click(cancel_btn)
                time.sleep(0.4)
            except Exception:
                pass
            page.clear_search_field_if_present()
            return "SKIP"
        else:
            # Determine missing roles (only add missing ones)
            missing = list(required_set - existing_set)
            print("Missing roles:", missing)

            # compute next index by counting existing rows
            try:
                next_index = page.get_contact_roles_row_count() + 1
            except Exception:
                next_index = 1

            page.add_missing_roles(missing_roles=missing, start_index=next_index)

            # submit (no heavy navigation here)
            page.submit_contact_roles()
            print("All contact roles added to existing user")
            return "EDITED"

    else:
        # ------------- Create new user flow -------------

        page.click_create_user_button()
        print("Create User button clicked")

        page.fill_new_user_form(data)

        page.select_initial_contact_role()

        page.submit_create_user()
        print(f"User '{data['SYSTEM_USER_NAME']}' successfully created")

        # Add remaining contact roles
        try:
            clean_roles_new = page.get_existing_contact_roles(contact_roles)
        except Exception:
            clean_roles_new = []

        required_set = set(contact_roles)
        existing_set = set(clean_roles_new)
        missing = list(required_set - existing_set)

        page.add_missing_roles(
            missing_roles=missing, start_index=len(clean_roles_new) + 1
        )

        page.submit_contact_roles()
        print("All contact roles added to new user")
        return "CREATED"
