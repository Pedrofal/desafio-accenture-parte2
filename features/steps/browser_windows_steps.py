from behave import when, then
from src.pages.browser_windows_page import BrowserWindowsPage


@when('acesso o menu "Alerts, Frame & Windows" e o submenu "Browser Windows"')
def step_impl(context):
    BrowserWindowsPage(context.driver).click_alerts_frame_windows_card()
    BrowserWindowsPage(context.driver).open("/browser-windows")


@when("clico no botão New Window")
def step_impl(context):
    pass


@then('devo ver a mensagem "This is a sample page" na nova janela e fechá-la')
def step_impl(context):
    BrowserWindowsPage(context.driver).open_new_window_and_validate()
