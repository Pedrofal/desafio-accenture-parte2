# src/pages/progress_bar_page.py
import time
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    ElementClickInterceptedException,
)
from src.core.base_page import BasePage


class ProgressBarPage(BasePage):
    # ---------- CARDS (home e página de Widgets) ----------
    WIDGETS_CARD = (
        By.XPATH,
        "//div[@class='category-cards']//h5[normalize-space()='Widgets']/ancestor::div[contains(@class,'card')]",
    )
    PROGRESS_BAR_CARD = (
        By.XPATH,
        "//h5[normalize-space()='Progress Bar']/ancestor::div[contains(@class,'card')]",
    )

    # ---------- CONTROLES DA PROGRESS BAR ----------
    START_STOP = (By.ID, "startStopButton")
    RESET_BTN = (By.ID, "resetButton")
    BAR = (By.CSS_SELECTOR, "#progressBar .progress-bar")

    def go_to_progress_bar(self):
        """Abre a home, clica no card 'Widgets' e depois no card 'Progress Bar'.
        Se algo bloquear (ads/timing), navega direto para /progress-bar.
        """
        # Home -> card "Widgets"
        self.open("/")      # BasePage.open() já remove anúncios
        self.remove_ads()
        try:
            self.click(*self.WIDGETS_CARD)
        except (TimeoutException, ElementClickInterceptedException, NoSuchElementException):
            self.open("/progress-bar")
            self.remove_ads()
            return

        # Página de Widgets -> card "Progress Bar"
        self.remove_ads()
        try:
            self.click(*self.PROGRESS_BAR_CARD)
        except (TimeoutException, ElementClickInterceptedException, NoSuchElementException):
            self.open("/progress-bar")

        self.remove_ads()

    # ---------- Ações/validações ----------
    def _value(self) -> int:
        el = self.find(*self.BAR)
        val = el.get_attribute("aria-valuenow")
        # fallback: às vezes o texto mostra "42%"
        if not val:
            txt = (el.text or "").strip().replace("%", "")
            if txt.isdigit():
                val = txt
        return int(val or "0")

    def start(self):
        self.click(*self.START_STOP)

    def stop_before_25_and_validate(self):
        """Inicia e para quando o valor estiver < 25 (ou exatamente 25 como fallback)."""
        self.start()
        # polling rápido para parar antes/até 25
        while True:
            v = self._value()
            if 15 <= v < 25:
                self.click(*self.START_STOP)
                break
            if v >= 25:
                # fallback: se passou muito rápido, ainda para aqui
                self.click(*self.START_STOP)
                break
            time.sleep(0.02)
        v_final = self._value()
        assert v_final <= 25, f"Esperado <= 25, obtido {v_final}"

    def start_again_until_complete(self):
        """Retoma e aguarda até 100% (botão Reset aparece)."""
        self.start()
        # aguarda chegar a 100
        while self._value() < 100:
            time.sleep(0.02)
        # presença do botão Reset confirma conclusão
        self.find(*self.RESET_BTN)
