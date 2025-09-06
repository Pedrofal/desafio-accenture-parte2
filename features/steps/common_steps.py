from behave import given
from src.pages.home_page import HomePage

@given("que estou na página inicial do DemoQA")
def step_impl(context):
    HomePage(context.driver).open_home()
