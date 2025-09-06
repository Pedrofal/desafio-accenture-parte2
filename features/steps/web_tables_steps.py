from behave import given, when, then
from src.pages.web_tables_page import WebTablesPage

@given('acesso o menu "Elements" e o submenu "Web Tables"')
def step_impl(context):
    WebTablesPage(context.driver).go_to_web_tables()
    context.created_emails = []

@when("crio um novo registro")
def step_impl(context):
    page = WebTablesPage(context.driver)
    f = context.fake
    email = f.unique.email()
    page.create_record(f.first_name(), f.last_name(), email, f.random_int(18, 65), f.random_int(2000, 15000), "QA")
    context.created_emails.append(email)

@when("edito o registro criado")
def step_impl(context):
    page = WebTablesPage(context.driver)
    email = context.created_emails[-1]
    page.edit_record_by_email(email, dept="Automation", salary=9999)

@then("deleto o registro criado")
def step_impl(context):
    page = WebTablesPage(context.driver)
    email = context.created_emails.pop()
    page.delete_record_by_email(email)

@when("crio 12 novos registros dinamicamente")
def step_impl(context):
    page = WebTablesPage(context.driver)
    f = context.fake
    for _ in range(12):
        email = f.unique.email()
        page.create_record(f.first_name(), f.last_name(), email, f.random_int(18, 65), f.random_int(2000, 15000), "QA")
        context.created_emails.append(email)

@then("deleto todos os registros criados dinamicamente")
def step_impl(context):
    page = WebTablesPage(context.driver)
    for email in list(context.created_emails):
        page.delete_record_by_email(email)
        context.created_emails.remove(email)
