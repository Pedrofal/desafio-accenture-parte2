# language: pt
Funcionalidade: Browser Windows
  Validar abertura de nova janela e mensagem

  @windows
  Cenário: Abrir nova janela e validar texto
    Dado que estou na página inicial do DemoQA
    Quando acesso o menu "Alerts, Frame & Windows" e o submenu "Browser Windows"
    E clico no botão New Window
    Então devo ver a mensagem "This is a sample page" na nova janela e fechá-la
