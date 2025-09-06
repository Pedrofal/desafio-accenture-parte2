from selenium.webdriver.common.by import By
from src.core.base_page import BasePage


class BrowserWindowsPage(BasePage):
    # --- mapeamento do card "Alerts, Frame & Windows" na home ---
    ALERTS_CARD = (By.XPATH, "//div[@class='category-cards']"
                   "//h5[normalize-space()='Alerts, Frame & Windows']"
                   "/ancestor::div[contains(@class,'card')]")

    # já existentes:
    NEW_WINDOW = (By.ID, "windowButton")
    SAMPLE_HEADING = (By.ID, "sampleHeading")

    # apenas clicar no card da home
    def click_alerts_frame_windows_card(self):
        # garante que está na home e remove possíveis anúncios
        self.open("/")          # BasePage.open() já chama self.remove_ads()
        self.remove_ads()       # redundância segura
        self.click(*self.ALERTS_CARD)

    # se quiser manter o fluxo completo (card -> página do recurso):
    # descomente e use navegação direta depois do clique no card:
    # def go_to_browser_windows(self):
    #     self.click_alerts_frame_windows_card()
    #     # página do recurso:
    #     self.open("/browser-windows")
    #     self.remove_ads()

    def open_new_window_and_validate(self):
        main = self.driver.current_window_handle
        self.click(*self.NEW_WINDOW)
        self.wait.until(lambda d: len(d.window_handles) > 1)

        new_handle = [h for h in self.driver.window_handles if h != main][0]
        self.driver.switch_to.window(new_handle)

        assert "This is a sample page" in self.get_text(*self.SAMPLE_HEADING)

        self.driver.close()
        self.driver.switch_to.window(main)
