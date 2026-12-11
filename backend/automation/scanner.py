
from urllib.parse import urljoin

from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, WebDriverException

from .browser import create_browser


def _text(element):
    try:
        return (element.text or "").strip()[:180]
    except WebDriverException:
        return ""


def scan_website(url: str, run_id: str, screenshots_dir):
    driver = create_browser(headless=True)
    screenshot_path = screenshots_dir / f"{run_id}.png"

    try:
        try:
            driver.get(url)
        except TimeoutException:
            pass

        title = driver.title or "(No page title)"
        current_url = driver.current_url

        links = []

        for element in driver.find_elements(By.TAG_NAME, "a"):
            href = element.get_attribute("href")

            if href:
                links.append({
                    "text": _text(element),
                    "url": urljoin(current_url, href)
                })

        buttons = []

        for element in driver.find_elements(
            By.CSS_SELECTOR,
            "button, input[type='button'], input[type='submit'], [role='button']"
        ):
            buttons.append({
                "text": _text(element) or element.get_attribute("value") or "(unnamed)",
                "enabled": element.is_enabled(),
                "displayed": element.is_displayed()
            })

        forms = []

        for form in driver.find_elements(By.TAG_NAME, "form"):
            fields = []

            for field in form.find_elements(
                By.CSS_SELECTOR,
                "input, textarea, select"
            ):
                fields.append({
                    "type": field.get_attribute("type") or field.tag_name,
                    "name": field.get_attribute("name"),
                    "placeholder": field.get_attribute("placeholder"),
                    "required": field.get_attribute("required") is not None
                })

            forms.append({
                "action": urljoin(
                    current_url,
                    form.get_attribute("action") or current_url
                ),
                "method": (form.get_attribute("method") or "get").upper(),
                "fields": fields
            })

        driver.save_screenshot(str(screenshot_path))

        return {
            "title": title,
            "final_url": current_url,
            "links": links[:250],
            "buttons": buttons[:100],
            "forms": forms[:50],
            "screenshot": screenshot_path.name
        }

    finally:
        driver.quit()
