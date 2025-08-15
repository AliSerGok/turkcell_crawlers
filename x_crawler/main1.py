from selenium.webdriver import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.common.exceptions import NoSuchElementException

from bs4 import BeautifulSoup

import time
import csv

from actions import actions
from config import WEBSITE_URL
from logManager import logger
from login import login
from my_driver import get_driver
from selenium.webdriver.support import expected_conditions as EC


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

    # 'Latest' sekmesine tıkla
    latest_tab = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//a[./div//span[text()='Latest']]"))
    )
    latest_tab.click()
    time.sleep(2)

    tweets_seen = set()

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

    # CSV dosyasını baştan oluştur ve başlıkları yaz
    with open("tweets.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["User", "Text", "Date", "Link", "Comments", "Likes", "Retweets", "TaggedToTurkcellHizmet", "HasMedia"])

    def scroll_down():
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(5)  # Yeni tweetlerin yüklenmesi için bekle

    def get_tweets():
        tweets = driver.find_elements(By.XPATH, "//div[@data-testid='cellInnerDiv']")
        for t in tweets:
            html_content = t.get_attribute('outerHTML')
            soup = BeautifulSoup(html_content, 'html.parser')

            user_a_tags = soup.select("div[data-testid='User-Name'] a")
            if len(user_a_tags) > 1:
                second_user = user_a_tags[1].get('href').split('/')[-1]
            else:
                second_user = None

            time_elem = soup.select_one("time")
            date = time_elem['datetime'] if time_elem and 'datetime' in time_elem.attrs else ''

            tweet_id = f"{second_user}_{date}"
            if tweet_id not in tweets_seen:
                tweets_seen.add(tweet_id)
                try:
                    user = second_user or "-"
                    text = safe_find_text(t, ".//div[@data-testid='tweetText']")
                    comment_num = safe_find_text(t, ".//button[@data-testid='reply']/div/div/span/span/span")
                    like_num = safe_find_text(t, ".//button[@data-testid='like']/div/div/span/span/span")
                    retweet_num = safe_find_text(t, ".//button[@data-testid='retweet']/div/div/span/span/span")
                    tagged_to_turkcell_hizmet = bool(
                        t.find_elements(By.XPATH,
                                        ".//a[contains(@href,'/TurkcellHizmet')] | .//a[contains(@href,'/Turkcell')]")                    )

                    media = t.find_elements(By.XPATH, ".//div[@data-testid='tweetPhoto'] | .//video")
                    has_media = len(media) > 0
                    link = safe_find_attr(t, ".//a[contains(@href,'/status')]", "href")

                    # Yeni tweet verisini CSV'ye ekle
                    with open("tweets.csv", "a", encoding="utf-8-sig", newline="") as f:
                        csv_writer = csv.writer(f)
                        csv_writer.writerow([user, text, date, link, comment_num, like_num, retweet_num, tagged_to_turkcell_hizmet, has_media])

                except Exception as e:
                    logger.error(f"Tweet verisi alınırken hata oluştu: {e}")

    for _ in range(100):  # 10 kez scroll yap ve veri al
        get_tweets()
        scroll_down()

    logger.warning("Crawler Process Finished")
    driver.quit()


if __name__ == "__main__":
    main()


































# from selenium.webdriver import Keys
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.wait import WebDriverWait
# from bs4 import BeautifulSoup
#
#
# import time
# import csv
#
# from actions import actions
# from config import WEBSITE_URL
# from logManager import logger
# from login import login
# from my_driver import get_driver
# import requests
# from selenium.webdriver.support import expected_conditions as EC
#
#
#
# # "CITI" bankasına ait olan ilk trustee'yi bul
# def main():
#
#     logger.info("Crawler Started")
#     driver = get_driver(WEBSITE_URL)
#     login({"driver": driver})
#
#     WebDriverWait(driver, 25).until(
#         EC.visibility_of_element_located((By.XPATH, "//input[@placeholder='Search']")))
#
#     search_input = driver.find_element(By.XPATH, "//input[@placeholder='Search']")
#     search_input.send_keys("turkcell")
#     search_input.send_keys(Keys.ENTER)
#
#     wait = WebDriverWait(driver, 10)
#
#     # 'Latest' yazan tab'a tıkla
#     latest_tab = wait.until(
#         EC.element_to_be_clickable((By.XPATH, "//a[./div//span[text()='Latest']]"))
#     )
#     latest_tab.click()
#     time.sleep(2)
#
#     tweets_seen = set()
#     tweet_data = []
#
#     def scroll_down():
#         driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
#         time.sleep(5)  # Yeni tweetler yükensin
#
#     def get_tweets():
#         tweets = driver.find_elements(By.XPATH, "//div[@data-testid='cellInnerDiv']")
#         new_tweets = []
#         for t in tweets:
#             "(//div[@data-testid='cellInnerDiv'])[3]//div[@data-testid='User-Name']//a"
#
#             html_content = t.get_attribute('outerHTML')
#             soup = BeautifulSoup(html_content, 'html.parser')
#             user_a_tags = soup.select("div[data-testid='User-Name'] a")
#             if len(user_a_tags) > 1:
#                 second_user = user_a_tags[1].get('href').split('/')[-1]
#             else:
#                 second_user = None  # ya da istediğin default değer
#
#             time_elem = soup.select_one("time")
#             date = time_elem['datetime'] if time_elem and 'datetime' in time_elem.attrs else ''
#
#             print(second_user, date)
#             # şimdi soup ile istediğin işlemi yapabilirsin
#
#             # user = \
#             # t.find_elements(By.XPATH, ".//div[@data-testid='User-Name']//a")[0].get_attribute("href").split('/')[-1]
#             # time_elem = t.find_element(By.XPATH, ".//time")
#             # date = time_elem.get_attribute("datetime") if time_elem else ''
#             tweet_id = f"{second_user}_{date}"
#
#
#             if tweet_id not in tweets_seen:
#                 tweets_seen.add(tweet_id)
#                 try:
#                     # user = t.find_element(By.XPATH, ".//a[contains(@href,'/status')]/../preceding::a[1]").get_attribute("href").split('/')[-1]
#                     user=second_user
#                     text = t.find_element(By.XPATH, ".//div[@data-testid='tweetText']").text
#                     # time_elem = t.find_element(By.XPATH, ".//time")
#                     # date = time_elem.get_attribute("datetime") if time_elem else ''
#                     # "(//div[@data-testid='cellInnerDiv'])[3]//button[@data-testid = 'reply']/div/div/span/span/span"
#                     comment_num = t.find_element(By.XPATH,".//button[@data-testid = 'reply']/div/div/span/span/span").text
#                     like_num = t.find_element(By.XPATH,".//button[@data-testid = 'like']/div/div/span/span/span").text
#                     retweet_num = t.find_element(By.XPATH, ".//button[@data-testid = 'retweet']/div/div/span/span/span").text
#                     taqged_to_turkcellHizmet = bool(t.find_elements(By.XPATH, ".//a[contains(@href,'/TurkcellHizmet')]"))
#                     media = t.find_elements(By.XPATH, ".//div[@data-testid='tweetPhoto'] | .//video")
#                     has_media = len(media) > 0
#                     link = t.find_element(By.XPATH, ".//a[contains(@href,'/status')]").get_attribute("href")
#
#                     with open("tweets.csv", "a", encoding="utf-8-sig", newline="") as f:
#                         writer = csv.writer(f)
#                         writer.writerow(
#                             [user, text, date, link, comment_num, like_num, retweet_num, taqged_to_turkcellHizmet,
#                              has_media])
#                     # new_tweets.append((user, text, date, link, comment_num, like_num, retweet_num, taqged_to_turkcellHizmet, has_media))
#
#                 except:
#                     pass
#         return new_tweets
#
#     for i in range(10):  # 10 kez scroll deneyelim
#         new = get_tweets()
#         tweet_data.extend(new)
#         scroll_down()
#
#     # CSV'ye yaz
#     with open("tweets.csv", "w", encoding="utf-8-sig", newline="") as f:
#         writer = csv.writer(f)
#         writer.writerow(["User", "Text", "Date", "Link", "Comments", "Likes", "Retweets", "TaggedToTurkcellHizmet", "HasMedia"])
#
#
#
#
#
#
#
#
#
#
#
#
#     # actions({"driver": driver})
#     logger.warning("Crawler Process Finished")
#     driver.quit()
#
# if __name__ == "__main__":
#     main()
