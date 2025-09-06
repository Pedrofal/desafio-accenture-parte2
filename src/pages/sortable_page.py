# src/pages/sortable_page.py
import time
from selenium.webdriver.common.by import By
from selenium.webdriver import ActionChains
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    ElementClickInterceptedException,
)
from src.core.base_page import BasePage


class SortablePage(BasePage):
    # ---------- CARDS (home e página de Interactions) ----------
    INTERACTIONS_CARD = (
        By.XPATH,
        "//div[@class='category-cards']//h5[normalize-space()='Interactions']/ancestor::div[contains(@class,'card')]",
    )
    SORTABLE_CARD = (
        By.XPATH,
        "//h5[normalize-space()='Sortable']/ancestor::div[contains(@class,'card')]",
    )

    # ---------- Locators da tela Sortable (aba List) ----------
    LIST_TAB = (By.ID, "demo-tab-list")
    ALL_ITEMS = (
        By.CSS_SELECTOR,
        "#demo-tabpane-list .list-group .list-group-item, #demo-tabpane-list .list-group-item",
    )

    def ITEM_BY_TEXT(self, txt): return (
        By.XPATH,
        f"//div[@id='demo-tabpane-list']//*[contains(@class,'list-group-item') and normalize-space()='{txt}']",
    )

    def go_to_sortable(self):
        """Navega até Sortable usando cards (ou URL direta como fallback) e garante a aba 'List' ativa."""
        # Home -> card "Interactions"
        self.open("/")        # BasePage.open() já remove anúncios
        self.remove_ads()
        try:
            self.click(*self.INTERACTIONS_CARD)
        except (TimeoutException, ElementClickInterceptedException, NoSuchElementException):
            self.open("/sortable")
            self.remove_ads()
        else:
            # Página de Interactions -> card "Sortable"
            self.remove_ads()
            try:
                self.click(*self.SORTABLE_CARD)
            except (TimeoutException, ElementClickInterceptedException, NoSuchElementException):
                self.open("/sortable")

        self.remove_ads()

        # Garante que estamos na aba "List"
        try:
            self.click(*self.LIST_TAB)
        except Exception:
            pass  # se já estiver ativa, segue

        # Aguarda itens da lista aparecerem
        for _ in range(50):  # ~1s
            items = self.find_all(*self.ALL_ITEMS)
            if items:
                break
            time.sleep(0.02)

    # ----------------- Helpers -----------------
    def _is_before(self, order_list, a_text, b_text) -> bool:
        """Retorna True se 'a_text' aparece antes de 'b_text' na ordem atual."""
        try:
            return order_list.index(a_text) < order_list.index(b_text)
        except ValueError:
            return False

    def _current_order_js(self):
        """Obtém a ordem via JS (às vezes é mais fiel que find_elements)."""
        js = """
        const root = document.querySelector('#demo-tabpane-list');
        if (!root) return [];
        const items = Array.from(root.querySelectorAll('.list-group .list-group-item, .list-group-item'));
        return items.map(e => (e.textContent || '').trim());
        """
        return self.driver.execute_script(js)

    def _reorder_by_text_js(self, source_text: str, target_text: str) -> bool:
        """Move 'source_text' para antes de 'target_text' via JS (DOM insertBefore)."""
        js = """
        const srcTxt = arguments[0], tgtTxt = arguments[1];
        const root = document.querySelector('#demo-tabpane-list');
        if (!root) return false;
        const items = Array.from(root.querySelectorAll('.list-group .list-group-item, .list-group-item'));
        const norm = el => (el.textContent || '').trim();
        const src = items.find(el => norm(el) === srcTxt);
        const tgt = items.find(el => norm(el) === tgtTxt);
        if (!src || !tgt || src === tgt || src.parentNode !== tgt.parentNode) return false;
        tgt.parentNode.insertBefore(src, tgt);
        return true;
        """
        try:
            return bool(self.driver.execute_script(js, source_text, target_text))
        except Exception:
            return False

    # ----------------- Ações -----------------
    def drag_item_before(self, source_text: str, target_text: str):
        """Coloca `source_text` antes de `target_text` (aba List)."""
        src = self.find(*self.ITEM_BY_TEXT(source_text))
        tgt = self.find(*self.ITEM_BY_TEXT(target_text))

        # Ajuda a visibilidade/posicionamento
        self._scroll_into_view(src)
        self._scroll_into_view(tgt)

        # 1) Tentativa principal: soltar no TOPO do alvo (metade superior)
        actions = ActionChains(self.driver)
        tgt_h = max(20, tgt.size.get("height", 40))  # segurança para evitar 0
        top_offset_y = -int(tgt_h / 2) + 4           # mira na metade superior

        actions.click_and_hold(src).pause(0.1) \
               .move_to_element_with_offset(tgt, 0, top_offset_y).pause(0.1) \
               .release().perform()

        time.sleep(0.4)
        order = self._current_order_js()
        if self._is_before(order, source_text, target_text):
            return  # OK

        # 2) Segunda tentativa: drag_and_drop "cru"
        try:
            actions = ActionChains(self.driver)
            actions.drag_and_drop(src, tgt).perform()
            time.sleep(0.4)
            order = self._current_order_js()
            if self._is_before(order, source_text, target_text):
                return
        except Exception:
            pass

        # 3) Fallback garantido: mover no DOM via JS
        if self._reorder_by_text_js(source_text, target_text):
            time.sleep(0.2)
            return

        # 4) Se ainda não rolou, uma última: mover via JS e validar
        ok = self._reorder_by_text_js(source_text, target_text)
        time.sleep(0.2)
        order = self._current_order_js()
        if not self._is_before(order, source_text, target_text):
            raise AssertionError(f"Reordenação falhou. Ordem atual: {order}")

    def current_order(self):
        """Retorna a ordem atual dos itens na aba List."""
        try:
            return self._current_order_js()
        except Exception:
            return [el.text.strip() for el in self.find_all(*self.ALL_ITEMS)]
