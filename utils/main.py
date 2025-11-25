from selenium.webdriver.support.ui import WebDriverWait
from utils.driver_factory import get_driver
from utils.login_page import login
from utils.user_create_update import create_or_edit_user
from utils.users_roles_team_assignment import assign_user_roles_and_teams
from utils.test_data import get_all_users
# later you will also import assign_roles


def main():
    driver = get_driver()
    wait = WebDriverWait(driver, 10)

    # Login one time
    login(driver, wait, "mayur.maradiya", "Nextgen$123")
    
    # Load all users from JSON
    all_users = get_all_users()
    # Contact roles
    contact_roles = [
        "IOTRON Light", "IOTRON What-If",
        "IOTRON_ADMIN", "IOTRON_DT_Budget", "IOTRON_DT_Flash",
        "IOTRON_Deal_Tracker", "MANAGER", "OPERATIONS SUPPORT 1"
    ]
    
    #    MAIN USER LOOP
    for user_data in all_users:
        print(f"\n{'='*80}")
        print(f"🚀 Starting process for user: {user_data['SYSTEM_USER_NAME']}")
        print(f"{'='*80}")
        
        result = create_or_edit_user(driver, wait, contact_roles, user_data)

        if result == "SKIP":
            print(f"➡️ Skipped user {user_data['SYSTEM_USER_NAME']} — ALREADY HAS Roles. Moving to next user")
            continue
        
        # User Roles and Team Assignment
        assign_user_roles_and_teams(driver, wait, user_data)
        print(f"✔️ Completed setup for user: {user_data['SYSTEM_USER_NAME']}")
    
    input("Press Enter to close browser")
    driver.quit()


if __name__ == "__main__":
    main()
