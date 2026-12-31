"""Smoke tests for a running JKAN site."""

import os
import unittest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class CatalogueTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_url = os.getenv("JKAN_URL", "http://localhost:4000").rstrip("/")
        browser, options = {
            "chrome": (webdriver.Chrome, webdriver.ChromeOptions),
            "edge": (webdriver.Edge, webdriver.EdgeOptions),
            "firefox": (webdriver.Firefox, webdriver.FirefoxOptions),
        }[os.getenv("JKAN_BROWSER", "chrome")]
        opts = options()
        opts.add_argument("--headless")
        cls.driver = browser(options=opts)
        cls.addClassCleanup(cls.driver.quit)
        cls.driver.set_window_size(1366, 1000)
        cls.wait = WebDriverWait(cls.driver, 15)

    def visible(self, selector):
        return self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, selector)),
            message=f"Expected {selector} on {self.driver.current_url}",
        )

    def test_datasets(self):
        self.driver.get(f"{self.base_url}/datasets/")
        # Wait for results from datasets.json, not the loading placeholders.
        link = self.visible('[data-hook="datasets-items"] dataset h3 a[href]')
        title = link.text
        self.assertTrue(title)
        link.click()
        self.assertEqual(self.visible('h1 [property="dct:title"]').text, title)

    def test_organizations(self):
        self.driver.get(f"{self.base_url}/organizations/")
        link = self.visible('#org-list [data-has-datasets="true"] h3 a[href]')
        name = link.text
        self.assertTrue(name)
        link.click()
        self.assertIn(name, self.visible('[data-hook="main"] h1').text)
        self.visible(
            '[data-component="datasets-list"][data-organization] dataset h3 a[href]'
        )
