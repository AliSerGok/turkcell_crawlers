import re
from datetime import datetime

from selenium.common import TimeoutException, NoSuchElementException
from selenium.webdriver import ActionChains, Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

from logManager import logger

def actions(action_data):
    driver = action_data["driver"]

    WebDriverWait(driver, 25).until(
        EC.visibility_of_element_located((By.XPATH, "//input[@placeholder='Search']")))

    search_input = driver.find_element(By.XPATH, "//input[@placeholder='Search']")
    search_input.send_keys("turkcell")
    search_input.send_keys(Keys.ENTER)

    WebDriverWait(driver,20).until(EC.presence_of_element_located((By.XPATH,"//a[@href='/search?q=turkcell&src=typed_query&f=live']")))
    driver.find_element(By.XPATH, "//a[@href='/search?q=turkcell&src=typed_query&f=live']").click()

    for index, deal in enumerate(deals):
        logger.info(f"Process started for {index}. -- {deal.get('deal_name')}")
        # xpath = f"//a[(contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{lower_deal_name}'))]"
        try:
            WebDriverWait(driver, 60).until(EC.visibility_of_element_located((By.XPATH, f"//a[contains(text(), '{deal.get('deal_name')}')]")))
        except (TimeoutException, NoSuchElementException):
            print(f"Deal cannot find: {deal.get('deal_name')}")
            continue
        driver.find_element(By.XPATH, f"//a[contains(text(), '{deal.get('deal_name')}')]").click()
        WebDriverWait(driver, 60).until(EC.visibility_of_element_located((By.ID, 'DealName')))
        time.sleep(1)
        try:
            for report in report_type_list:
                print(report)
                logger.info(f"{report["key"]} for {deal.get('deal_name')}")
                clear_folder(download_path)
                logger.info(f"Moving file to the destination folder of the trustee ({TRUSTEE}")
                try:
                    tasks({
                        "driver": driver,
                        "deals": deals,
                        "current_deal": deal,
                        "report_type": report["type"],
                        "report_name": report["key"],
                        "elementID": report["elementID"],
                        "tab_id": report["tabID"]
                    })
                except Exception as e:
                    logger.error(f"Process completed for {report}")
                    continue

            logger.warn(f"Process completed for {deal.get('deal_name', 'Unknown')} deal")
            driver.back()
            time.sleep(1)
            print()
            print()

        except Exception as e:
            deal_log_save({"deal": deal,
                           "downloaded": False,
                           "result": "no_new_file"})
            logger.error(f"{deal.get('deal_name')} not found on the page")
























