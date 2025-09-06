# language: pt
Funcionalidade: Sortable
  Reordenar itens da lista

  @sortable
  Cenário: Reordenar itens usando drag and drop
    Dado que estou na página inicial do DemoQA
    E acesso o menu "Interactions" e o submenu "Sortable"
    Quando arrasto o item "One" para antes do item "Four"
    Então a ordem deve refletir a mudança
