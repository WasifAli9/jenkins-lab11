import os
import time
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.environ.get("BASE_URL", "http://host.docker.internal:5000")


@pytest.fixture
def driver():
    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,800")
    options.add_argument("--user-data-dir=/tmp/chrome-profile")
    drv = webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=options)
    yield drv
    drv.quit()


def wait_for_app(driver, timeout: int = 60):
    end = time.time() + timeout
    last_error = None
    while time.time() < end:
        try:
            driver.get(BASE_URL)
            WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.ID, "main-heading"))
            )
            return
        except Exception as exc:  # pragma: no cover - retry helper
            last_error = exc
            time.sleep(2)
    raise AssertionError(f"Application not reachable at {BASE_URL}: {last_error}")


def test_home_page_loads(driver):
    wait_for_app(driver)
    assert driver.title == "DevOps Task Manager"
    heading = driver.find_element(By.ID, "main-heading")
    assert heading.text == "DevOps Task Manager"
    student = driver.find_element(By.ID, "student")
    assert "Wasif Ali" in student.text


def test_add_task_persists(driver):
    wait_for_app(driver)
    task_title = f"Pipeline task {uuid.uuid4().hex[:8]}"

    task_input = driver.find_element(By.ID, "task-input")
    task_input.clear()
    task_input.send_keys(task_title)
    driver.find_element(By.ID, "add-button").click()

    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "flash-message"))
    )
    flash = driver.find_element(By.ID, "flash-message").text
    assert "Task added successfully" in flash

    titles = [el.text for el in driver.find_elements(By.CSS_SELECTOR, ".task-title")]
    assert task_title in titles
    os.makedirs("reports", exist_ok=True)
    driver.save_screenshot("reports/screenshot.png")
