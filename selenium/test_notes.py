"""Selenium functional tests for the Notes App."""
import os
import time
import unittest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.support.ui import WebDriverWait

APP_URL = os.environ.get("APP_URL", "http://localhost:5000")


class NotesAppTests(unittest.TestCase):
    """End-to-end tests run in headless Chrome."""

    @classmethod
    def setUpClass(cls):
        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        cls.driver = webdriver.Chrome(options=options)
        cls.driver.implicitly_wait(10)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

    def test_1_home_page_loads(self):
        """The home page opens and shows the app heading and form."""
        self.driver.get(APP_URL)
        self.assertIn("Notes App", self.driver.title)
        heading = self.driver.find_element(By.ID, "heading").text
        self.assertEqual(heading, "Notes App")
        self.assertTrue(self.driver.find_element(By.ID, "add-form").is_displayed())

    def test_2_add_note(self):
        """A submitted note is saved in MySQL and listed on the page."""
        title = f"Selenium note {int(time.time())}"
        self.driver.get(APP_URL)
        self.driver.find_element(By.ID, "title").send_keys(title)
        self.driver.find_element(By.ID, "body").send_keys("Added by automated test")
        self.driver.find_element(By.ID, "add-btn").click()
        WebDriverWait(self.driver, 10, ignored_exceptions=(WebDriverException,)).until(
            lambda d: title in [e.text for e in d.find_elements(By.CLASS_NAME, "note-title")]
        )
        titles = [e.text for e in self.driver.find_elements(By.CLASS_NAME, "note-title")]
        self.assertIn(title, titles)

    def test_3_delete_note(self):
        """Deleting a note removes it from the list."""
        title = f"Delete me {int(time.time())}"
        self.driver.get(APP_URL)
        self.driver.find_element(By.ID, "title").send_keys(title)
        self.driver.find_element(By.ID, "add-btn").click()
        WebDriverWait(self.driver, 10, ignored_exceptions=(WebDriverException,)).until(
            lambda d: title in [e.text for e in d.find_elements(By.CLASS_NAME, "note-title")]
        )
        self.driver.find_elements(By.CLASS_NAME, "delete-btn")[0].click()
        WebDriverWait(self.driver, 10, ignored_exceptions=(WebDriverException,)).until(
            lambda d: title not in [e.text for e in d.find_elements(By.CLASS_NAME, "note-title")]
        )
        titles = [e.text for e in self.driver.find_elements(By.CLASS_NAME, "note-title")]
        self.assertNotIn(title, titles)


if __name__ == "__main__":
    unittest.main()
