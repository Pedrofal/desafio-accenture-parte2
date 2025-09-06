# language: pt
Funcionalidade: Web Tables
  Criar, editar e deletar registros

  @webtables
  Cenário: Criar, editar e deletar um registro
    Dado que estou na página inicial do DemoQA
    E acesso o menu "Elements" e o submenu "Web Tables"
    Quando crio um novo registro
    E edito o registro criado
    Então deleto o registro criado

  @bonus
  Cenário: Criar 12 registros dinamicamente e deletar todos
    Dado que estou na página inicial do DemoQA
    E acesso o menu "Elements" e o submenu "Web Tables"
    Quando crio 12 novos registros dinamicamente
    Então deleto todos os registros criados dinamicamente
