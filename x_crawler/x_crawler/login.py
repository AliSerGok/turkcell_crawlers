import sys
from datetime import datetime

from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import time

from logManager import logger

username = "@AliserGok88947"
password = "sbdc44bq"
email = "alisergok@gmail.com"


def login(login_data):
    driver = login_data["driver"]
    logger.info("Login Process Started")
    WebDriverWait(driver, 60).until(EC.visibility_of_element_located((By.XPATH, "//input[@autocomplete = 'username']")))
    driver.maximize_window()
    time.sleep(2)
    driver.find_element(By.XPATH, "//input[@autocomplete = 'username']").send_keys(username)
    driver.find_element(By.XPATH,"//button[@type='button' ]/div//span[contains(text(), 'Next')]").click()
    time.sleep(1)
        # "//button//span[contains(text(), 'Next')]"
        # "//span[contains(text(), 'Phone or email')]"
    try:
        driver.find_element(By.XPATH, "//span[text()='Phone or email']/ancestor::label//input[@type='text']").send_keys(email)
        time.sleep(1)
        driver.find_element(By.XPATH, "//button//span[contains(text(), 'Next')]").click()
    except:
        pass

    WebDriverWait(driver, 60).until(EC.visibility_of_element_located((By.NAME, "password")))
    driver.find_element(By.NAME, "password").send_keys(password)
    driver.find_element(By.XPATH, "//button[@type='button']/div//span[contains(text(), 'Log in')]").click()
    time.sleep(1)

    # Click login buttonpython --version
    # driver.find_element(By.ID, "LoginSubmit").click()

    # Wait and close
    # time.sleep(2)
    # isError = driver.find_elements(By.XPATH, "//div[contains(text(), 'Login Failed')]")
    #
    # if isError:
    #     logger.error("Login Failed")
    #     trustee["status"] = 3
    #     trustee_update(trustee)
    #     driver.quit()
    #     sys.exit("Login failed")

    # print(driver.page_source)
    # WebDriverWait(driver, 60).until(EC.presence_of_element_located((By.XPATH, "//input[@placeholder='search']")))
    # time.sleep(1)
    #
    # today = datetime.now()
    # day = today.day
    # hour = today.hour
    # log_file = log_file_path
    # # Eğer gün 5'in tam katıysa ve dosya varsa → sil
    # if day % 5 == 0 and hour == 6:
    #     delete_log_file(log_file)
    #     print(f"{today.strftime('%Y-%m-%d')} - Log file deleted")
    #
    # timer = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # log_write(log_file, message=f"{timer} - Project started\n")
