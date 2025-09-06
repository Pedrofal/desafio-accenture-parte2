from src.core.base_page import BasePage


class HomePage(BasePage):
    def open_home(self):
        self.open("/")      # já chama remove_ads() dentro de open()
        self.remove_ads()   # redundância segura (alguns ads carregam um pouco depois)
