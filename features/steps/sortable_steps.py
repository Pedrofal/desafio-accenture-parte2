from behave import given, when, then
from src.pages.sortable_page import SortablePage

@given('acesso o menu "Interactions" e o submenu "Sortable"')
def step_impl(context):
    SortablePage(context.driver).go_to_sortable()

@when('arrasto o item "{src}" para antes do item "{dst}"')
def step_impl(context, src, dst):
    SortablePage(context.driver).drag_item_before(src, dst)

@then("a ordem deve refletir a mudança")
def step_impl(context):
    page = SortablePage(context.driver)
    order = page.current_order()
    assert order.index("One") < order.index("Four"), f"Ordem inesperada: {order}"
