from selenium.webdriver.support.ui import WebDriverWait
from utils.driver_factory import get_driver
from utils.login_page import login
from utils.user_create_update import create_or_edit_user
from utils.users_roles_team_assignment import assign_user_roles_and_teams
# later you will also import assign_roles


def main():
    driver = get_driver()
    wait = WebDriverWait(driver, 10)

    # Login
    login(driver, wait, "mayur.maradiya", "Nextgen$567")

    # Contact roles
    contact_roles = [
        "IOTRON Light", "IOTRON What-If",
        "IOTRON_ADMIN", "IOTRON_DT_Budget", "IOTRON_DT_Flash",
        "IOTRON_Deal_Tracker", "MANAGER", "OPERATIONS SUPPORT 1"
    ]

    # Create or edit user
    create_or_edit_user(driver, wait, contact_roles)

    # User Roles and Team Assignment
    assign_user_roles_and_teams(driver, wait)
    
    
    input("Press Enter to close browser")
    driver.quit()


if __name__ == "__main__":
    main()
