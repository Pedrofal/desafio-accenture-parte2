# language: pt
Funcionalidade: Progress Bar
  Controlar e validar progresso

  @progress
  Cenário: Parar antes de 25%, validar e completar
    Dado que estou na página inicial do DemoQA
    E acesso o menu "Widgets" e o submenu "Progress Bar"
    Quando inicio a progress bar e paro antes dos 25 por cento
    Então o valor deve ser menor ou igual a 25 por cento
    E inicio novamente até completar 100 por cento
