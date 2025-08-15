import os
from selenium.webdriver import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException
from bs4 import BeautifulSoup
import time
from datetime import datetime
import csv

from actions import actions
from config import WEBSITE_URL
from logManager import logger
from login import login
from my_driver import get_driver


IDS_FILE = "last_file_ids.txt"
already_exist_count = 0


def load_seen_ids():
    if not os.path.exists(IDS_FILE):
        return set()
    with open(IDS_FILE, "r", encoding="utf-8") as f:
        return set(line.strip() for line in f if line.strip())


def save_seen_id(tweet_id):
    with open(IDS_FILE, "a", encoding="utf-8") as f:
        f.write(tweet_id + "\n")


def main():
    logger.info("Crawler Started")
    driver = get_driver(WEBSITE_URL)
    login({"driver": driver})

    WebDriverWait(driver, 25).until(
        EC.visibility_of_element_located((By.XPATH, "//input[@placeholder='Search']"))
    )

    search_input = driver.find_element(By.XPATH, "//input[@placeholder='Search']")
    search_input.send_keys("turkcell")
    search_input.send_keys(Keys.ENTER)

    wait = WebDriverWait(driver, 10)

    latest_tab = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//a[./div//span[text()='Latest']]"))
    )
    latest_tab.click()
    time.sleep(2)

    tweets_seen = load_seen_ids()
    logger.info(f"{len(tweets_seen)} tweet ID yüklendi.")

    def safe_find_text(element, xpath, default="-"):
        try:
            return element.find_element(By.XPATH, xpath).text
        except NoSuchElementException:
            return default

    def safe_find_attr(element, xpath, attr, default="-"):
        try:
            return element.find_element(By.XPATH, xpath).get_attribute(attr)
        except NoSuchElementException:
            return default

    today_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"tweets_{today_str}.csv"
    if not os.path.exists(filename):
        with open(filename, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["TweetId","User", "Text", "Date", "Link", "Comments", "Likes", "Retweets", "TaggedToTurkcellHizmet", "HasMedia"])


    def retry_click(max_tries=4):
        tries = 0
        while tries < max_tries:
            try:
                element = driver.find_element(By.XPATH, "//button//span[contains(text(), 'Retry')]")
                element.click()
                tries += 1
                logger.warning(f"Retry number {tries}")
                time.sleep(2)  # Kısa bekleme, gerekiyorsa
            except Exception as e:
                # Retry butonu yok veya tıklanamadı, döngüyü kır
                # logger.info(f"Retry button not found or error: {e}")
                break
        else:
            # Döngü normal bitti ise max deneme oldu
            logger.error("Retry limit reached, quitting driver.")
            driver.quit()
            raise SystemExit("Retry limit reached, exiting program.")

    def scroll_down():
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(5)
        retry_click()

    def get_tweets():
        global already_exist_count
        tweets = driver.find_elements(By.XPATH, "//div[@data-testid='cellInnerDiv']")
        for t in tweets:
            try:
                html_content = t.get_attribute('outerHTML')
            except StaleElementReferenceException:
                # Element bayat, atla veya yeniden bulmaya çalış
                continue
            soup = BeautifulSoup(html_content, 'html.parser')

            user_a_tags = soup.select("div[data-testid='User-Name'] a")
            if len(user_a_tags) > 1:
                second_user = user_a_tags[1].get('href').split('/')[-1]
            else:
                second_user = None

            time_elem = soup.select_one("time")
            date = time_elem['datetime'] if time_elem and 'datetime' in time_elem.attrs else ''

            tweet_id = f"{second_user}_{date}"
            if second_user=="grok": continue
            # if not tweet_id.strip() or tweet_id in tweets_seen:
            #     logger.info(f'{tweet_id} already exist in tweet_seen list')
            #     continue
            #
            if not tweet_id.strip() or tweet_id in tweets_seen:
                already_exist_count += 1
                logger.warning(f'{tweet_id} already exist in tweet_seen list {already_exist_count}')

                if already_exist_count >= 30:
                    logger.warning(
                        "30 kez üst üste aynı tweet_id mevcut, driver kapatılıyor ve program sonlandırılıyor.")
                    driver.quit()
                    raise SystemExit("Çok fazla tekrar, program sonlandırıldı.")
                continue

                # Eğer burada tekrar yoksa sayaç sıfırlanabilir
            already_exist_count = 0

            tweets_seen.add(tweet_id)
            save_seen_id(tweet_id)

            try:
                user = second_user or "-"
                text = safe_find_text(t, ".//div[@data-testid='tweetText']")
                comment_num = safe_find_text(t, ".//button[@data-testid='reply']/div/div/span/span/span")
                like_num = safe_find_text(t, ".//button[@data-testid='like']/div/div/span/span/span")
                retweet_num = safe_find_text(t, ".//button[@data-testid='retweet']/div/div/span/span/span")
                tagged_to_turkcell_hizmet = bool(
                    t.find_elements(By.XPATH,
                                    ".//a[contains(@href,'/TurkcellHizmet')] | .//a[contains(@href,'/Turkcell')]")
                )
                media = t.find_elements(By.XPATH, ".//div[@data-testid='tweetPhoto'] | .//video")
                has_media = len(media) > 0
                link = safe_find_attr(t, ".//a[contains(@href,'/status')]", "href")

                with open(filename, "a", encoding="utf-8-sig", newline="") as f:
                    csv_writer = csv.writer(f)
                    csv_writer.writerow([tweet_id, user, text, date, link, comment_num, like_num, retweet_num, tagged_to_turkcell_hizmet, has_media])
                    print(tweet_id, user, text, date, link, comment_num, like_num, retweet_num, tagged_to_turkcell_hizmet, has_media)

            except Exception as e:
                logger.error(f"Tweet verisi alınırken hata oluştu: {e}")

    for _ in range(100):
        get_tweets()
        scroll_down()

    logger.warning("Crawler Process Finished")
    driver.quit()


if __name__ == "__main__":
    main()
