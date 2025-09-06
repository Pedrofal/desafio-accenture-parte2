# src/pages/forms_page.py
import os
import random
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    ElementClickInterceptedException,
    JavascriptException,
)
from src.core.base_page import BasePage


class FormsPage(BasePage):
    # ---------- CARDS (home e página de Forms) ----------
    FORMS_CARD = (
        By.XPATH,
        "//div[@class='category-cards']//h5[normalize-space()='Forms']/ancestor::div[contains(@class,'card')]",
    )
    PRACTICE_FORM_CARD = (
        By.XPATH,
        "//h5[normalize-space()='Practice Form']/ancestor::div[contains(@class,'card')]",
    )

    # ---------- CAMPOS DO FORM ----------
    FIRST = (By.ID, "firstName")
    LAST = (By.ID, "lastName")
    EMAIL = (By.ID, "userEmail")

    def GENDER_LABEL(self, txt): return (
        By.XPATH, f"//label[normalize-space()='{txt}']")
    MOBILE = (By.ID, "userNumber")
    SUBJECT_INPUT = (By.ID, "subjectsInput")

    def HOBBY_LABEL(self, txt): return (
        By.XPATH, f"//label[normalize-space()='{txt}']")
    UPLOAD = (By.ID, "uploadPicture")
    ADDRESS = (By.ID, "currentAddress")
    STATE = (By.ID, "state")  # container do react-select (State)
    CITY = (By.ID, "city")    # container do react-select (City)
    SUBMIT = (By.ID, "submit")
    MODAL_TITLE = (By.ID, "example-modal-sizes-title-lg")
    MODAL_CLOSE = (By.ID, "closeLargeModal")

    # ---------- Navegação ----------
    def go_to_practice_form(self):
        """Abre a home, clica no card 'Forms' e depois no card 'Practice Form'.
        Se algo bloquear (ads/timing), faz fallback por URL direta.
        """
        # Home -> card "Forms"
        self.open("/")           # BasePage.open() já remove ads
        self.remove_ads()        # redundância segura
        try:
            self.click(*self.FORMS_CARD)
        except (TimeoutException, ElementClickInterceptedException, NoSuchElementException):
            self.open("/forms")

        # Página de Forms -> card "Practice Form"
        self.remove_ads()
        try:
            self.click(*self.PRACTICE_FORM_CARD)
        except (TimeoutException, ElementClickInterceptedException, NoSuchElementException):
            self.open("/automation-practice-form")

        self.remove_ads()

    # ---------- Helpers react-select ----------
    def _wait_enabled(self, container_locator, timeout: int = 10):
        """Espera o react-select (container) ficar habilitado (sem 'is-disabled')."""
        end = time.time() + timeout
        container = None
        while time.time() < end:
            container = self.find(*container_locator)  # presença
            cls = (container.get_attribute("class") or "")
            if "is-disabled" not in cls and "disabled" not in cls:
                return container
            time.sleep(0.1)
        return container

    def _select_react_option(self, container_locator, id_prefix: str, option_text: str):
        """Abre o dropdown e seleciona a opção:
           1) clica na opção visível (div[id^='{id_prefix}-option-'])
           2) fallback: digita no elemento ativo (activeElement) e ENTER
           3) fallback final: encontra o input por id e digita
        """
        container = self._wait_enabled(container_locator, timeout=10)
        self._scroll_into_view(container)
        self.click(*container_locator)  # abre dropdown
        self.remove_ads()

        # 1) Tenta clicar na opção da lista
        try:
            self.wait.until(
                lambda d: len(d.find_elements(By.CSS_SELECTOR,
                              f"div[id^='{id_prefix}-option-']")) > 0
            )
            options = self.find_all(
                By.CSS_SELECTOR, f"div[id^='{id_prefix}-option-']")
            for opt in options:
                if (opt.text or "").strip() == option_text:
                    self._scroll_into_view(opt)
                    opt.click()
                    return
            # Se não achou por texto, tenta a primeira opção disponível
            if options:
                self._scroll_into_view(options[0])
                options[0].click()
                return
            raise TimeoutException("Lista abriu, mas sem opções.")
        except TimeoutException:
            # 2) Fallback: digitar no elemento ativo (input oculto do react-select)
            try:
                try:
                    self.driver.execute_script(
                        "arguments[0].click();", container)
                except Exception:
                    pass
                ae = self.driver.switch_to.active_element
                ae.send_keys(option_text)
                ae.send_keys(Keys.ENTER)
                return
            except Exception:
                # 3) Último recurso: procurar input por id e digitar
                inp = self.find(By.CSS_SELECTOR,
                                f"input[id^='{id_prefix}-input']")
                inp.send_keys(option_text)
                inp.send_keys(Keys.ENTER)

    # ---------- Fluxo de preenchimento ----------
    def fill_form_random(self, fake, upload_path):
        # Nome / Sobrenome / Email
        self.type(*self.FIRST, fake.first_name())
        self.type(*self.LAST, fake.last_name())
        self.type(*self.EMAIL, fake.unique.email())

        # Gênero
        gender = random.choice(["Male", "Female", "Other"])
        self.click(*self.GENDER_LABEL(gender))

        # Mobile (garante 10 dígitos)
        only_digits = "".join(c for c in fake.msisdn() if c.isdigit())
        self.type(*self.MOBILE,
                  (only_digits[:10] or "0000000000").ljust(10, "0"))

        # Subjects (chips)
        subj_el = self.find(*self.SUBJECT_INPUT)
        subj_el.send_keys("Maths")
        subj_el.send_keys(Keys.ENTER)

        # Hobbies (1 ou 2 aleatórios)
        for h in random.sample(["Sports", "Reading", "Music"], k=random.randint(1, 2)):
            self.click(*self.HOBBY_LABEL(h))

        # Upload (caminho absoluto)
        abs_path = os.path.abspath(upload_path)
        self.find(*self.UPLOAD).send_keys(abs_path)

        # Endereço
        self.type(*self.ADDRESS, fake.address().replace("\n", " "))

        # ---------- State & City (react-select robusto) ----------
        # State (react-select-3): "NCR"
        self._select_react_option(self.STATE, "react-select-3", "NCR")

        # City (react-select-4) habilita após escolher o State
        self._wait_enabled(self.CITY, timeout=10)
        # Para NCR: escolher "Gurgaon"
        self._select_react_option(self.CITY, "react-select-4", "Gurgaon")

    # ---------- Helpers do Modal ----------
    def _wait_modal_open(self, timeout: int = 10):
        """Espera evidências de modal aberto (Bootstrap)."""
        end = time.time() + timeout
        while time.time() < end:
            try:
                modal_open = self.driver.execute_script(
                    "return document.body.classList.contains('modal-open');"
                )
            except Exception:
                modal_open = False

            title_el = None
            modal_el = None
            try:
                title_el = self.driver.find_element(
                    By.ID, "example-modal-sizes-title-lg")
            except Exception:
                pass
            try:
                modal_el = self.driver.find_element(
                    By.CSS_SELECTOR, ".modal-content")
            except Exception:
                pass

            if modal_open or (title_el and title_el.is_displayed()) or (modal_el and modal_el.is_displayed()):
                return True
            time.sleep(0.1)
        return False

    def _read_modal_title(self) -> str:
        """Lê o texto do título do modal com fallbacks (text/innerText/textContent)."""
        # Tenta via elemento direto
        try:
            el = self.driver.find_element(
                By.ID, "example-modal-sizes-title-lg")
            txt = (el.text or "").strip()
            if not txt:
                txt = (el.get_attribute("innerText") or "").strip()
            if not txt:
                txt = (el.get_attribute("textContent") or "").strip()
            if txt:
                return txt
        except Exception:
            pass

        # Busca por possíveis seletores de título dentro do modal
        try:
            modal = self.driver.find_element(By.CSS_SELECTOR, ".modal-content")
            for sel in [".modal-title", "#example-modal-sizes-title-lg", "h4", "h5"]:
                try:
                    el = modal.find_element(By.CSS_SELECTOR, sel)
                    txt = ((el.text or el.get_attribute("innerText")
                           or el.get_attribute("textContent")) or "").strip()
                    if txt:
                        return txt
                except Exception:
                    continue
            # Fallback: devolve todo o texto do modal
            txt = (modal.text or modal.get_attribute("innerText")
                   or modal.get_attribute("textContent") or "").strip()
            return txt
        except Exception:
            return ""

    # ---------- Submit/validação ----------
    def submit_and_validate_modal(self):
        # Garante que o botão Submit está visível e clicável
        btn = self.find(*self.SUBMIT)
        self._scroll_into_view(btn)
        self.remove_ads()

        # 1) Tentativa padrão (usa o BasePage.click com retries e fallback)
        try:
            self.click(*self.SUBMIT)
        except Exception:
            pass

        # 2) Se nada aconteceu, tenta clicar diretamente no elemento
        try:
            btn.click()
        except Exception:
            pass

        # 3) Fallback final: clique via JavaScript
        try:
            self.driver.execute_script("arguments[0].click();", btn)
        except JavascriptException:
            pass

        # ---- Espera robusta pelo modal aberto ----
        if not self._wait_modal_open(timeout=12):
            # Tenta submeter via JS como último recurso e re-espera
            try:
                self.driver.execute_script(
                    "document.querySelector('#submit')?.click();")
            except Exception:
                try:
                    self.driver.execute_script(
                        "document.querySelector('#userForm')?.dispatchEvent(new Event('submit', {bubbles:true,cancelable:true}));")
                except Exception:
                    pass
            if not self._wait_modal_open(timeout=6):
                raise AssertionError("Modal não abriu após o submit.")

        # ---- Aguarda o título (ou conteúdo) ter texto não-vazio ----
        title_text = ""
        end = time.time() + 6
        while time.time() < end and not title_text:
            title_text = self._read_modal_title()
            if title_text:
                break
            time.sleep(0.1)

        # Se ainda vier vazio, tenta último fallback: lê todo o modal/body
        if not title_text:
            try:
                modal = self.driver.find_element(
                    By.CSS_SELECTOR, ".modal-content")
                title_text = (modal.text or modal.get_attribute(
                    "innerText") or modal.get_attribute("textContent") or "").strip()
            except Exception:
                try:
                    body_txt = (self.driver.find_element(
                        By.TAG_NAME, "body").text or "").strip()
                    title_text = body_txt
                except Exception:
                    title_text = ""

        # Aceita o texto no título OU no conteúdo do modal
        assert "Thanks for submitting the form" in title_text, f"Título inesperado do modal: '{title_text}'"

        # ---- Fecha o modal (várias formas) ----
        try:
            self.click(*self.MODAL_CLOSE)  # id closeLargeModal
            return
        except Exception:
            pass

        # botão "Close" por texto
        try:
            self.click(By.XPATH, "//button[normalize-space()='Close']")
            return
        except Exception:
            pass

        # clique no backdrop (overlay)
        try:
            self.driver.execute_script("""
                const backdrop = document.querySelector('.modal-backdrop');
                if (backdrop) backdrop.click();
            """)
        except Exception:
            pass

        # remove via JS se ainda ficar preso (garantia para seguir o teste)
        try:
            self.driver.execute_script("""
                const m = document.querySelector('.modal, .modal-content');
                if (m && m.parentElement) m.parentElement.removeChild(m);
                document.body.classList.remove('modal-open');
            """)
        except Exception:
            pass
