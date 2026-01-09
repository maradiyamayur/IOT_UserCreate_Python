import time
import logging
import colorlog

from colorlog import ColoredFormatter
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By

from utils.driver_factory import get_driver
from utils.login_page import login
from utils.user_create_update2 import create_or_edit_user
#from utils.user_create_update3 import create_or_edit_user
from utils.users_roles_team_assignment import assign_user_roles_and_teams
from utils.test_data import get_all_users
from utils.agreement_create import create_or_edit_agreement

from utils.settings import RUN_AGREEMENT_TESTS, RUN_USER_CREATION_UPDATION_SETUP, STOP_IF_AGREEMENTS_FAIL, NGC_USER, NGC_PASSWORD, CLIENT_USER, CLIENT_PASSWORD

# ---------- config ----------
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s [%(levelname)s] %(message)s",
#     datefmt="%Y-%m-%d %H:%M:%S",
# )

# ---------- Color Logging config ----------

LOG_FORMAT = "%(log_color)s%(asctime)s [%(levelname)s] %(message)s"
LOG_COLORS = {
    'DEBUG':    'cyan',
    'INFO':     'green',
    'WARNING':  'yellow',
    'ERROR':    'red',
    'CRITICAL': 'red'
}

formatter = ColoredFormatter(LOG_FORMAT, datefmt="%Y-%m-%d %H:%M:%S", log_colors=LOG_COLORS)

handler = logging.StreamHandler()
handler.setFormatter(formatter)

logging.getLogger().handlers = [handler]
logging.getLogger().setLevel(logging.INFO)


# optional small delay between users to let UI settle
INTER_USER_PAUSE_SECONDS = 1.0


def main():
    driver = get_driver()
    wait = WebDriverWait(driver, 10)

    try:
        if RUN_USER_CREATION_UPDATION_SETUP:
            login_user = NGC_USER
            login_pass = NGC_PASSWORD
            logging.info("RUN_USER_CREATION_UPDATION_SETUP is True -> Logging in as NGC user.")
        else:
            login_user = CLIENT_USER
            login_pass = CLIENT_PASSWORD
            logging.info("RUN_USER_CREATION_UPDATION_SETUP is False -> Logging in as CLIENT User")
        
        # Login once
        logging.info("Logging in...")
        login(driver, wait, login_user, login_pass)
        logging.info("Login complete")

        # User creation / update + roles assignment (controlled by settings flag)
        if RUN_USER_CREATION_UPDATION_SETUP:
            logging.info("RUN_USER_CREATION_UPDATION_SETUP is True -> starting user creation/update & roles assignment.")    
            # Load users list (from JSON via your test_data.get_all_users)
            all_users = get_all_users()
            logging.info("Loaded %d users from test data", len(all_users))
    
            # Contact roles used by create_or_edit_user (kept here to pass in)
            contact_roles = [
                "IOTRON Light", "IOTRON What-If", "IOTRON Pro"
                "IOTRON_ADMIN", "IOTRON_DT_Budget",
                "IOTRON_Deal_Tracker"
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
        else:
            logging.info("RUN_USER_CREATION_UPDATION_SETUP is False -> skipping user creation/update & roles assignment.")
            
            if RUN_AGREEMENT_TESTS:
                logging.info("RUN_AGREEMENT_TESTS is True -> starting Agreement Create/Update process.")
                try:
                    create_or_edit_agreement(driver, wait)
                    logging.info("Agreement Create/Update flow complete successfully")
                except Exception as e:
                    logging.exception("❌ Agreement Create/Update flow failed with exception.")
                    if STOP_IF_AGREEMENTS_FAIL:
                        logging.error("STOP_IF_AGREEMENTS_FAIL is True -> stopping further execution.")
                        return
                    else:
                        logging.warning("STOP_IF_AGREEMENTS_FAIL is False -> continuing despite agreement failure.")
            else:
                logging.info("RUN_AGREEMENT_TESTS is False -> skipping Agreement Create/Update process.")
                    
    finally:
        input("Press Enter to close browser (or just close the console)...")
        try:
            driver.quit()
        except Exception:
            pass


if __name__ == "__main__":
    # to allow run from IDE console
    main()














