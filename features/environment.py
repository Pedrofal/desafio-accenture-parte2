import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from faker import Faker
from behave.model_core import Status

def before_all(context):
    options = Options()
    # options.add_argument("--headless=new")  # descomente para rodar em headless
    options.add_argument("--window-size=1366,768")
    service = Service(ChromeDriverManager().install())
    context.driver = webdriver.Chrome(service=service, options=options)
    context.driver.implicitly_wait(2)
    context.fake = Faker()
    context.base_url = "https://demoqa.com/"

def after_scenario(context, scenario):
    if scenario.status == Status.failed:
        os.makedirs("artifacts", exist_ok=True)
        safe_name = "".join(c if c.isalnum() or c in (" ", "_", "-") else "_" for c in scenario.name)
        path = os.path.join("artifacts", f"{safe_name}.png")
        context.driver.save_screenshot(path)

def after_all(context):
    context.driver.quit()
