import time
import logging
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By

from utils.driver_factory import get_driver
from utils.login_page import login
from utils.user_create_update3 import create_or_edit_user
from utils.users_roles_team_assignment import assign_user_roles_and_teams
from utils.test_data import get_all_users

# ---------- config ----------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
# optional small delay between users to let UI settle
INTER_USER_PAUSE_SECONDS = 1.0


def main():
    driver = get_driver()
    wait = WebDriverWait(driver, 10)

    try:
        # Login once
        logging.info("Logging in...")
        login(driver, wait, "mayur.maradiya", "Nextgen$123")
        logging.info("Login complete")

        # Load users list (from JSON via your test_data.get_all_users)
        all_users = get_all_users()
        logging.info("Loaded %d users from test data", len(all_users))

        # Contact roles used by create_or_edit_user (kept here to pass in)
        contact_roles = [
            "IOTRON Light", "IOTRON What-If",
            "IOTRON_ADMIN", "IOTRON_DT_Budget", "IOTRON_DT_Flash",
            "IOTRON_Deal_Tracker", "MANAGER", "OPERATIONS SUPPORT 1"
        ]

        # MAIN LOOP
        for user_data in all_users:
            logging.info("=" * 72)
            logging.info("Starting process for user: %s", user_data["SYSTEM_USER_NAME"])
            logging.info("=" * 72)

            try:
                result = create_or_edit_user(driver, wait, contact_roles, user_data)
            except Exception as e:
                logging.exception("Failed during create_or_edit_user for %s — skipping to next user", user_data["SYSTEM_USER_NAME"])
                # try to recover by navigating back to System Users
                try:
                    # best-effort nav back to System Users so next iteration starts clean
                    driver.find_element(By.ID, "t_Button_navControl").click()
                    time.sleep(0.5)
                except Exception:
                    pass
                continue

            if result == "SKIP":
                logging.info("➡️ Skipped user %s — already has required roles", user_data["SYSTEM_USER_NAME"])
                # small pause and continue with next user
                time.sleep(INTER_USER_PAUSE_SECONDS)
                continue

            # If created or edited, assign roles & teams (in separate module)
            try:
                logging.info("Assigning user roles & teams for user: %s", user_data["SYSTEM_USER_NAME"])
                assign_user_roles_and_teams(driver, wait, user_data)
                logging.info("✔️ Completed setup for user: %s", user_data["SYSTEM_USER_NAME"])
            except Exception as e:
                logging.exception("Failed assigning roles/teams for %s — moving to next user", user_data["SYSTEM_USER_NAME"])

            # small pause between users to let UI settle
            time.sleep(INTER_USER_PAUSE_SECONDS)

        logging.info("All users processed. Finished.")

    finally:
        input("Press Enter to close browser (or just close the console)...")
        try:
            driver.quit()
        except Exception:
            pass


if __name__ == "__main__":
    # to allow run from IDE console
    main()














