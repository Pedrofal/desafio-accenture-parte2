from behave import given, when, then
from src.pages.progress_bar_page import ProgressBarPage

@given('acesso o menu "Widgets" e o submenu "Progress Bar"')
def step_impl(context):
    ProgressBarPage(context.driver).go_to_progress_bar()

@when("inicio a progress bar e paro antes dos 25 por cento")
def step_impl(context):
    ProgressBarPage(context.driver).stop_before_25_and_validate()

@then("o valor deve ser menor ou igual a 25 por cento")
def step_impl(context):
    pass

@then("inicio novamente até completar 100 por cento")
def step_impl(context):
    ProgressBarPage(context.driver).start_again_until_complete()
