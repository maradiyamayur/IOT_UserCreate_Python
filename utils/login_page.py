from selenium.webdriver.common.by import By

def login(driver, wait, username, password):
    driver.get("https://fuat1.dev.nextgen.local/fuat/")
    #driver.get("https://fppcl.dev.nextgen.local/")
    print("Browser opened:", driver.title)

    driver.find_element(By.ID, 'P22_USERNAME').send_keys(username)
    driver.find_element(By.ID, 'P22_PASSWORD').send_keys(password)
    driver.find_element(By.ID, 'P22_LOGIN').click()
    #print("Logged in successfully")