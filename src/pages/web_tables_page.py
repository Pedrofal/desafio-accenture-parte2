# src/pages/web_tables_page.py
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    ElementClickInterceptedException,
)
from src.core.base_page import BasePage


class WebTablesPage(BasePage):
    # ---------- CARDS (home e página de Elements) ----------
    ELEMENTS_CARD = (
        By.XPATH,
        "//div[@class='category-cards']//h5[normalize-space()='Elements']/ancestor::div[contains(@class,'card')]",
    )
    WEB_TABLES_CARD = (
        By.XPATH,
        "//h5[normalize-space()='Web Tables']/ancestor::div[contains(@class,'card')]",
    )

    # ---------- BOTÕES/FORM DO MODAL ----------
    ADD_BTN = (By.ID, "addNewRecordButton")
    SAVE_BTN = (By.ID, "submit")

    F_FIRST = (By.ID, "firstName")
    F_LAST = (By.ID, "lastName")
    F_EMAIL = (By.ID, "userEmail")
    F_AGE = (By.ID, "age")
    F_SAL = (By.ID, "salary")
    F_DEP = (By.ID, "department")

    def go_to_web_tables(self):
        """Abre a home, clica no card 'Elements' e depois no card 'Web Tables'.
        Se algo bloquear, faz fallback por URL direto (/webtables).
        """
        # Home -> card "Elements"
        self.open("/")      # BasePage.open() já remove anúncios
        self.remove_ads()
        try:
            self.click(*self.ELEMENTS_CARD)
        except (TimeoutException, ElementClickInterceptedException, NoSuchElementException):
            # fallback: abre a página de Elements (se existir) ou vai direto
            # Alguns ambientes não têm rota de /elements; então já caímos para /webtables
            self.open("/webtables")

        # Página de Elements -> card "Web Tables"
        self.remove_ads()
        try:
            self.click(*self.WEB_TABLES_CARD)
        except (TimeoutException, ElementClickInterceptedException, NoSuchElementException):
            # fallback final: endpoint direto
            self.open("/webtables")

        self.remove_ads()

    # ---------- Helpers de linha ----------
    def _row_by_email_xpath(self, email):
        return (
            f"//div[@class='rt-td' and normalize-space()='{email}']"
            f"/ancestor::div[contains(@class,'rt-tr-group')]"
        )

    # ---------- Operações ----------
    def create_record(self, first, last, email, age, salary, dept):
        self.click(*self.ADD_BTN)
        self.type(*self.F_FIRST, first)
        self.type(*self.F_LAST, last)
        self.type(*self.F_EMAIL, email)
        self.type(*self.F_AGE, str(age))
        self.type(*self.F_SAL, str(salary))
        self.type(*self.F_DEP, dept)
        self.click(*self.SAVE_BTN)

    def edit_record_by_email(self, email, **changes):
        row_xpath = self._row_by_email_xpath(email)
        # abre o modal de edição
        self.click(By.XPATH, row_xpath + "//span[@title='Edit']")

        if "first" in changes:
            self.type(*self.F_FIRST, changes["first"])
        if "last" in changes:
            self.type(*self.F_LAST, changes["last"])
        if "age" in changes:
            self.type(*self.F_AGE, str(changes["age"]))
        if "salary" in changes:
            self.type(*self.F_SAL, str(changes["salary"]))
        if "dept" in changes:
            self.type(*self.F_DEP, changes["dept"])

        self.click(*self.SAVE_BTN)

    def delete_record_by_email(self, email):
        row_xpath = self._row_by_email_xpath(email)
        self.click(By.XPATH, row_xpath + "//span[@title='Delete']")
