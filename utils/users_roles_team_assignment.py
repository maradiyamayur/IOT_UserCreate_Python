import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
from utils.test_data import get_test_data



def assign_user_roles_and_teams(driver, wait):
    
    data = get_test_data()
    # ------------------------ Navigate to IOTRON ------------------------
    driver.find_element(By.XPATH, "//span[normalize-space()='IOTRON']").click()
    print("Clicked on IOTRON System")
    time.sleep(2)
    
    #----------------Navigate to the User Roles & Team Assignment---------
    driver.find_element(By.XPATH, "//button[@id='t_Button_navControl']").click()
    print("Side bar menu clicked")
    driver.find_element(By.XPATH, "//span[normalize-space()='Operations']").click()
    print("Operation menu clicked")
    driver.find_element(By.XPATH, "//span[normalize-space()='User Configuration']").click()
    print("User Configuration menu clicked")
    driver.find_element(By.XPATH, "//a[normalize-space()='Users Roles & Team Assignment']").click()
    print("User Roles & Team Assignment menu clicked")
    
    client_dropdown = wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P534_CLIENT_MASTER_ENTITY_ID']")))
    client_dropdown.click()
    Select(client_dropdown).select_by_visible_text(data["ORGANISATION_NAME"])
    print(f"Client '{data['ORGANISATION_NAME']}' is selected")

    users_shuttle = wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P534_USERS_LEFT']")))
    Select(users_shuttle).select_by_visible_text('Mayur Maradiya - MAYUR.MARADIYA_BELKO')
    print("User selected")
    
    driver.find_element(By.ID, 'P534_USERS_MOVE').click()
    print("User moved")
    
    
    if "Read Write" in driver.page_source:
        role = wait.until(EC.presence_of_element_located((By.ID, 'P534_ROLE')))
        Select(role).select_by_visible_text('Read Write')
        print("Role selected - Read Write")
    else:
        role = wait.until(EC.presence_of_element_located((By.ID, 'P534_ROLE')))
        Select(role).select_by_visible_text('BELKO_RW')
        print("Role selected - BELKO_RW")
        
        driver.find_element(By.ID, 'P525_CREATE').click()
        print("Read Write role given")
        
    
    
    
    
    
    
    
    
    