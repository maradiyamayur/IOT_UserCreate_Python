import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
from typing import Self
from selenium.webdriver.common.action_chains import ActionChains
import logging
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException



class DiscountAgreementPage:
    """
    Page Object for Discount Agreement creation/edit screen.

    Contains ONLY page-level operations:
      - navigation to the agreement screen (if needed)
      - click 'Create Agreement'
      - fill agreement header fields
      - add discount parameter rows
      - read/validate messages
      - save/cancel agreement
    """

    def __init__(self, driver, wait):
        self.driver = driver
        self.wait = wait
        self.logger = logging.getLogger(__name__)

    # ------------- small helper -------------

    def js_click(self, elem):
        self.driver.execute_script("arguments[0].click();", elem)
        
    def double_click(self, move_button):
        actions = ActionChains(self.driver)
        actions.double_click(move_button).perform()
        
    #----------Get column index dynamically-----------
    def get_column_index(self, column_name):
        col_xpath = f"//th[.//span[normalize-space()='{column_name}']]"
        col_element = self.driver.find_element(By.XPATH, col_xpath)
        return int(col_element.get_attribute("data-idx"))


    # ------------- navigation -------------

    def go_to_iotron(self):
        
        """Navigate to IOTRON home/system.
        """
        iotron = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//span[normalize-space()='IOTRON']")))
        self.js_click(iotron)
        time.sleep(1)
        print("Navigated to IOTRON for Agreement flow")

    def open_discount_agreement_screen(self):
        
        """TODO: Implement navigation to Discount Agreement screen."""
        self.driver.find_element(By.ID, "t_Button_navControl").click()
        time.sleep(0.3)
        self.driver.find_element(By.XPATH, "//span[normalize-space()='Agreement Capture']").click()
        self.driver.find_element(By.XPATH, "//a[normalize-space()='Discount Agreements']").click()
        time.sleep(3)
        #pass

    def click_create_agreement_button(self): 
        """Click on 'Add New' button to create agreement."""
        
        addNew_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@id='B402053494598415494']")))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", addNew_btn)
        time.sleep(0.5)
        self.js_click(addNew_btn)
        print("Clicked 'Add New' button")
        time.sleep(3)
        

    def select_home_partner_pmn(self):
        
        home_pmn_shuttle = self.wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P119_CLIENT_PARTIES_LEFT']")))
        Select(home_pmn_shuttle).select_by_visible_text("BELTN - Telenet Group NV/SA (BELTN)")
        time.sleep(2)
        
        ActionChains(self.driver).double_click(home_pmn_shuttle).perform()
        print("Home PMN selected from shuttle")
        
        partner_pmn_shuttle = self.wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P119_PARTNER_PARTIES_LEFT']")))
        time.sleep(0.2)
        Select(partner_pmn_shuttle).select_by_visible_text("THAWN - Advanced Wireless Network Company Limited")
        time.sleep(2)
        
        ActionChains(self.driver).double_click(partner_pmn_shuttle).perform()
        print("Partner PMN selected from shuttle")
        
    def enter_agreement_parameters(self):
        agreement_reference_template_dropdown = self.wait.until(EC.presence_of_element_located((By.XPATH, "//select[@id='P119_IOT_ACR_TEMPLATE_ID']")))
        agreement_reference_template_dropdown.click()
        Select(agreement_reference_template_dropdown).select_by_visible_text("[Group Name]:[PMN] [Start Date (MONYY)] [End Date (MONYY)]")    
        print("Agreement Reference Template selected")
        
        self.driver.find_element(By.ID, "P119_AGREEMENT_START_DATE").send_keys("01-Jan-2025")
        self.driver.find_element(By.ID, "P119_AGREEMENT_END_DATE").send_keys("31-Jan-2025")
        
        
        #save_agreement_button = self.wait.until(EC.presence_of_element_located((By.XPATH, "//button[@id='P119_CREATE_NEW_AGREEMENT_SAVE_B']"))
        save_agreement_button = self.wait.until(EC.element_to_be_clickable((By.ID, "P119_CREATE_NEW_AGREEMENT_SAVE_B")))

        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", save_agreement_button)
        self.driver.execute_script("arguments[0].click();", save_agreement_button)

        print("Agreement SAVE clicked")
        #time.sleep(4)

        
        
    # ------------- discount parameter rows -------------

    def add_discount_row(self):
        
        time.sleep(10)        
        """Go to Discount Parameter Tab"""
        try:
            discount_parameter_tab = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='#SR_rebateparameters']")))
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", discount_parameter_tab)
            #discount_tab = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='#SR_rebateparameters']")))
            self.js_click(discount_parameter_tab)
            time.sleep(0.8)
            print("Switched to 'Discount Parameters' tab.")
        except Exception:
        # If already on the tab, this will just be skipped
            print("WARN: Could not explicitly click 'Discount Parameters' tab – assuming already on it.")
        
        grid_container = self.wait.until(EC.presence_of_element_located((By.XPATH, "//div[starts-with(@id,'rebateparameters_ig_grid_vc')]",)))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", grid_container)
        time.sleep(0.4)

            
    def add_row_button(self):
        """Click on Add Row button"""
        add_row_btn = self.wait.until(EC.presence_of_element_located((By.XPATH, "//button[@data-action='selection-add-row']")))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", add_row_btn)
        time.sleep(0.2)
        self.js_click(add_row_btn)
        time.sleep(0.8)
        logging.info("Add Row button clicked")
    
    def select_service_type(self, service_name = "All"):
        """Select Service Type"""
        service_type_xpath = ("//div[@class='a-GV-w-scroll']//table[@role='presentation']//td[3]")
        service_type_xpath = self.driver.find_element(By.XPATH, service_type_xpath)
        #ActionChains(self.driver).double_click(service_type_cell).perform()
        service_type_xpath.click()
        time.sleep(3)
        service_type_xpath.click()

        service_type_select = Select(self.driver.find_element(By.XPATH, "//select[@id='C201761834988748723']"))
        service_type_select.select_by_visible_text("All")
    
    def select_event_type(self):
        """Select Event Type"""
        event_type_xpath = ("//div[@class='a-GV-w-scroll']//table[@role='presentation']//td[4]")
        event_type_xpath = self.driver.find_element(By.XPATH, event_type_xpath)
        #ActionChains(self.driver).double_click(service_type_cell).perform()
        event_type_xpath.click()
        time.sleep(3)
        event_type_xpath.click()

        event_type_select = Select(self.driver.find_element(By.XPATH, "//select[@id='C201762245926748727']"))
        event_type_select.select_by_visible_text("All")
    
    def select_calculation_type(self):
        """Select Calculation Type"""
        calculation_type_cell_xpath = ("//div[@class='a-GV-w-scroll']//table[@role='presentation']//td[6]")
        calculation_cell = self.driver.find_element(By.XPATH, calculation_type_cell_xpath)
        ActionChains(self.driver).double_click(calculation_cell).perform()

        calculation_select = Select(self.driver.find_element(By.XPATH, calculation_type_cell_xpath + "//select"))
        calculation_select.select_by_visible_text("Single Rate Effective (Voice, SMS, Data)")

    def select_discount_basis(self):
        """Select Discount Basis"""    
        discount_basis = ("//div[@class='a-GV-w-scroll']//table[@role='presentation']//td[7]")
        discount_basis = self.driver.find_element(By.XPATH, discount_basis)
        #ActionChains(self.driver).double_click().perform()
        discount_basis.click()
        time.sleep(5)
        discount_basis.click()
        
        discount_basis_select = Select(self.driver.find_element(By.XPATH, "//select[@id='C201763831663748743']"))
        discount_basis_select.select_by_visible_text("Value")

    def enter_discont_basis_value(self):
        """Enter Discount Basis Value"""
        discount_basis_value = ("//div[@class='a-GV-w-scroll']//table[@role='presentation']//td[8]")
        discount_basis_value = self.driver.find_element(By.XPATH, discount_basis_value)
        ActionChains(self.driver).double_click(discount_basis_value).perform()
        time.sleep(5)
        
        discount_basis_value_enter = self.driver.find_element(By.XPATH, "//input[@id='C201762091910748725']")
        discount_basis_value_enter.send_keys("0.5")
        
    
    #def select_bount_type(self):
        """Select Bound Type"""
    
        # bound_type = ("//div[@class='a-GV-w-scroll']//table[@role='presentation']//td[9]")
        # bound_type = self.driver.find_element(By.XPATH, bound_type)
        # #ActionChains(self.driver).double_click().perform()
        # bound_type.click()
        # time.sleep(5)
        # bound_type.click()
        #
        # bound_type_select = Select(self.driver.find_element(By.ID, "C201764481908748749"))
        # bound_type_select.select_by_visible_text("Financial Commitment")
        
    #def enter_lower_bound(self):
        """Enter Lower Bound Type"""
        # lower_bound_value = ("//div[@class='a-GV-w-scroll']//table[@role='presentation']//td[8]")
        # lower_bound_value = self.driver.find_element(By.XPATH, lower_bound_value)
        # ActionChains(self.driver).double_click(lower_bound_value).perform()
        # time.sleep(5)
        #
        # lower_bound_value_enter = self.driver.find_element(By.XPATH, "//input[@id='C201762538913748730']")
        # lower_bound_value_enter.send_keys("500")

    def get_validation_messages(self):
    
        time.sleep(3)
        VALIDATION_MESSAGES_XPATH = ("//div[@class='a-Notification a-Notification--error']//ul[@class='a-Notification-list htmldbUlErr']")
        
        try:
            elements = self.wait.until(EC.visibility_of_all_elements_located((By.XPATH, VALIDATION_MESSAGES_XPATH)))
            messages = [element.text for element in elements]
            return messages
        except TimeoutException:
            print("No validation error found: ")
            return[]
            
    def get_success_message(self):
        
        time.sleep(3)
        success_message_xpath = ("//div[@class='t-Alert-content']//div[@class='t-Alert-title']")
        try:
            elements = self.wait.until(EC.visibility_of_all_elements_located((By.XPATH, success_message_xpath)))
            messages = [element.text for element in elements]
            return messages
        except TimeoutException:
            print("No success message found: ")
            return[]
    

    def handle_validation_and_update(self, new_service_type="Voice", new_event_type="MO"):
        """
        Checks for validation errors. If found, updates Service Type and Event Type.
        """
        # 1. Define XPaths
        ERROR_BOX_XPATH = "//div[contains(@class, 'a-Notification--error')]"
        SERVICE_TYPE_CELL_XPATH = "//div[@class='a-GV-w-scroll']//table[@role='presentation']//td[3]" # Adjust index if needed
        EVENT_TYPE_CELL_XPATH =   "//div[@class='a-GV-w-scroll']//table[@role='presentation']//td[4]" # Adjust index if needed
        
        SERVICE_SELECT_ID = "C201761834988748723" 
        EVENT_SELECT_ID = "C201762245926748727" # Assuming ID pattern, please verify!
    
        try:
            # 2. Check if Error is displayed (Wait max 5 seconds)
            print("Checking for validation errors...")
            error_box = self.wait.until(EC.visibility_of_element_located((By.XPATH, ERROR_BOX_XPATH)))
            
            # If we reach here, error exists!
            print(f"Validation Error Found: {error_box.text}")
            print("Attempting to fix values...")
    
            # --- FIX SERVICE TYPE ---
            # Click cell to activate edit mode
            service_cell = self.driver.find_element(By.XPATH, SERVICE_TYPE_CELL_XPATH)
            service_cell.click()
            time.sleep(1) 
            
            # Select new value
            select_service = Select(self.driver.find_element(By.ID, SERVICE_SELECT_ID))
            select_service.select_by_visible_text(new_service_type)
            print(f"Updated Service Type to: {new_service_type}")
    
            # --- FIX EVENT TYPE ---
            # Click cell to activate edit mode
            event_cell = self.driver.find_element(By.XPATH, EVENT_TYPE_CELL_XPATH)
            event_cell.click()
            time.sleep(1)
    
            # Select new value
            select_event = Select(self.driver.find_element(By.ID, EVENT_SELECT_ID))
            select_event.select_by_visible_text(new_event_type)
            print(f"Updated Event Type to: {new_event_type}")
    
            return True # Error was handled
    
        except TimeoutException:
            print("No validation error found. Continuing...")
            return False # No error  
        
        
    def resolve_errors_and_retry_save(self, fix_service="Voice", fix_event="MO"):
        
        print("Checking for validation errors to auto-fix...")
        is_error_fixed = self.handle_validation_and_update(new_service_type = fix_service, new_event_type = fix_event)

        if is_error_fixed:
            self.logger.info("Validation error detected and fixed. Attempting to save again...")
            time.sleep(2) # Short pause before saving again
            self.save_agreement()
        else:
            self.logger.info("No auto-fixable validation errors found (or no error occurred).")
        
        messages = self.get_validation_messages()
        if messages:
            self.logger.warning(f"Final Validation Messages remaining: {messages}")
            return False
        else:
            self.logger.info("Agreement saved successfully with no errors.")
            return True







        
    def save_agreement(self):
        """Click Save Changes Button"""
        self.driver.find_element(By.XPATH, "//button[@id='P119_SUBMIT_B']").click()
        print("Agreement save changes applied")

    def cancel_agreement(self):
        self.driver.find_element(By.XPATH, "//button[@id='B201287249792603100']").click()
        print("Cancel button click on Agreement")
