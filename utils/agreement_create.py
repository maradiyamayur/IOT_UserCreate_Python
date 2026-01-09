# utils/agreement_create.py

import logging
import time
from utils.discount_agreement_page import DiscountAgreementPage

logger = logging.getLogger(__name__)


def create_or_edit_agreement(driver, wait): #agreement_data: dict | None = None):
    """
    High-level flow for:
      - navigating to IOTRON / Agreement screen
      - clicking 'Create Agreement'
      - filling header fields
      - adding discount rows
      - running basic validation checks
      - saving the agreement

    This reuses the DiscountAgreementPage Page Object.
    """

    page = DiscountAgreementPage(driver, wait)

    # 1) Go to IOTRON
    page.go_to_iotron()

    # 2) Navigate to Discount Agreement screen
    page.open_discount_agreement_screen()

    # 3) Click 'Add New' button to create agreement
    page.click_create_agreement_button()

    # 4) Fill header (if data is provided)
    page.select_home_partner_pmn()
    
    # 5) Select agreement parameters
    page.enter_agreement_parameters()
    
    # 6) Go to the Discount Parameter and add rows
    page.add_discount_row()
    page.add_row_button()
    page.select_service_type()
    # To select "Voice"
    page.select_service_type("Voice")

    # To select "Data"
    page.select_service_type("Data")

    # To select "SMS"
    page.select_service_type("SMS")
    
    page.select_event_type()
    page.select_calculation_type()
    page.select_discount_basis()
    page.enter_discont_basis_value()
    #page.select_bount_type()
    #page.enter_lower_bound()
    
    
    
    # 8) Agreement save changes button
    logger.info("Attempting initial save..")
    page.save_agreement()
    
    logger.info("Checking for validation errors to auto-fix...")
    success = page.resolve_errors_and_retry_save(fix_service="Voice", fix_event="MO")

    if success:
        return "CREATED"
    else:
        logger.error("Agreement creation failed with validation errors.")
        return "FAILED"
    
    
    # 8) Agreement cancel button
    #page.cancel_agreement()
    
    
    # 7) Get validation and success messages
    page.get_validation_messages()
    page.get_success_message()

    # Optional: return something indicating success
    return "CREATED"
