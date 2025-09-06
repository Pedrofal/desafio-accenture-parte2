import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    JavascriptException,
    TimeoutException,
)


class BasePage:
    def __init__(self, driver, base_url="https://demoqa.com/"):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)
        self.base_url = base_url

    # -------- Utilidades gerais --------
    def open(self, path=""):
        self.driver.get(self.base_url + path.lstrip("/"))
        self.remove_ads()  # limpa banners assim que entrar

    def remove_ads(self):
        """Remove banners/iframes de ads que interceptam cliques no DemoQA."""
        js = """
        (function(){
          const sel = [
            '#fixedban',            // banner fixo inferior
            '#adplus-anchor',       // âncora do Ad.Plus
          ];
          sel.forEach(s => { const el = document.querySelector(s); if (el) el.remove(); });
          document.querySelectorAll("iframe[id^='google_ads_iframe'], iframe[src*='adplus'], img[alt='Ad.Plus Advertising']").forEach(e => {
            try { e.remove(); } catch(_){}
          });
        })();
        """
        try:
            self.driver.execute_script(js)
        except JavascriptException:
            pass

    def _scroll_into_view(self, el):
        try:
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block:'center'});", el)
        except JavascriptException:
            pass
        time.sleep(0.1)

    # -------- Ações robustas --------
    def click(self, by, locator):
        """Clique com retries + remoção de ads + fallback em JS click."""
        last_el = None
        for attempt in range(3):
            el = self.wait.until(EC.element_to_be_clickable((by, locator)))
            last_el = el
            try:
                el.click()
                return el
            except ElementClickInterceptedException:
                self.remove_ads()
                self._scroll_into_view(el)
                time.sleep(0.1)
            except Exception:
                # tenta rolar e tentar de novo
                self._scroll_into_view(el)
                time.sleep(0.1)
        # fallback final via JS
        if last_el:
            self.driver.execute_script("arguments[0].click();", last_el)
            return last_el
        raise TimeoutException(f"Não foi possível clicar em: {(by, locator)}")

    def type(self, by, locator, text, clear=True):
        el = self.wait.until(EC.visibility_of_element_located((by, locator)))
        self._scroll_into_view(el)
        if clear:
            el.clear()
        el.send_keys(text)
        return el

    def get_text(self, by, locator):
        el = self.wait.until(EC.visibility_of_element_located((by, locator)))
        self._scroll_into_view(el)
        return el.text

    def find(self, by, locator):
        el = self.wait.until(EC.presence_of_element_located((by, locator)))
        return el

    def find_all(self, by, locator):
        self.wait.until(EC.presence_of_element_located((by, locator)))
        return self.driver.find_elements(by, locator)

    # -------- Atalhos específicos do DemoQA --------
    def click_card_by_name(self, name):
        xpath = f"//h5[normalize-space()='{name}']/ancestor::div[contains(@class,'card')]"
        # antes de clicar, garanta que os anúncios foram removidos
        self.remove_ads()
        el = self.find(By.XPATH, xpath)
        self._scroll_into_view(el)
        return self.click(By.XPATH, xpath)

    def click_left_menu(self, item_text):
        xpath = f"//span[normalize-space()='{item_text}']"
        self.remove_ads()
        el = self.find(By.XPATH, xpath)
        self._scroll_into_view(el)
        return self.click(By.XPATH, xpath)
