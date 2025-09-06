import os
from behave import when, then
from src.pages.forms_page import FormsPage

@when('acesso o menu "Forms" e o submenu "Practice Form"')
def step_impl(context):
    FormsPage(context.driver).go_to_practice_form()

@when("preencho todo o formulário com valores aleatórios e faço upload do arquivo txt")
def step_impl(context):
    page = FormsPage(context.driver)
    upload_path = os.path.join("resources", "uploads", "arquivo_teste.txt")
    page.fill_form_random(context.fake, upload_path)

@when("submeto o formulário")
def step_impl(context):
    pass

@then("devo ver o popup de sucesso e fechá-lo")
def step_impl(context):
    page = FormsPage(context.driver)
    page.submit_and_validate_modal()
