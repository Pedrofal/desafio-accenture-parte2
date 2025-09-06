# language: pt
Funcionalidade: Forms - Practice Form
  Como um QA
  Quero preencher e enviar o Practice Form
  Para validar o fluxo com dados aleatórios

  @forms
  Cenário: Preencher e enviar formulário com upload e fechá-lo
    Dado que estou na página inicial do DemoQA
    Quando acesso o menu "Forms" e o submenu "Practice Form"
    E preencho todo o formulário com valores aleatórios e faço upload do arquivo txt
    E submeto o formulário
    Então devo ver o popup de sucesso e fechá-lo
