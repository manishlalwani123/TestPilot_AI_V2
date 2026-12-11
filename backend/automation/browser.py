
import os

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service


def create_browser(headless: bool = True):
    options = Options()

    # Chrome / Chromium binary
    chrome_binary = os.getenv("CHROME_BIN")
    if chrome_binary:
        options.binary_location = chrome_binary

    # Headless mode for Docker and production
    if headless:
        options.add_argument("--headless=new")

    # Docker-compatible Chrome settings
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--disable-notifications")
    options.add_argument("--ignore-certificate-errors")

    options.page_load_strategy = "eager"

    # ChromeDriver configuration
    driver_path = os.getenv("CHROMEDRIVER_PATH")

    if driver_path:
        service = Service(executable_path=driver_path)
    else:
        service = Service()

    driver = webdriver.Chrome(
        options=options,
        service=service
    )

    driver.set_page_load_timeout(35)
    driver.implicitly_wait(2)

    return driver
