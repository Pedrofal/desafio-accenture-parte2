# DemoQA Automation (Selenium + Behave + Page Objects)

Suíte de testes de UI para **https://demoqa.com/** usando:
- **Python 3.10+** (testado em 3.12)
- **Selenium WebDriver**
- **Behave (Cucumber BDD)**
- **Page Objects**
- **webdriver-manager** (baixa o ChromeDriver automaticamente)

Os testes cobrem cenários de **Forms**, **Alerts/Windows**, **Web Tables**, **Progress Bar** e **Sortable**.

---

## 1) Pré-requisitos

- **Google Chrome** instalado.
- **Python 3.10+** (recomendado 3.12).
- **pip** (vem com o Python).
- (Opcional) **Git** para clonar o repositório.

> **Importante no macOS/Windows:** se você usa Anaconda/Conda, **desative o ambiente conda** antes de ativar a `venv` do projeto, para evitar conflitos de dependências.

---

## 2) Baixar o projeto

```bash
# via HTTPS
git clone https://github.com/<sua-conta>/<seu-repo>.git
cd <seu-repo>
```

> Se você recebeu um .zip, apenas **extraia** e entre na pasta do projeto no terminal.

---

## 3) Criar e ativar a virtualenv

### macOS / Linux (bash/zsh)
```bash
python3 -m venv .venv
# (se estiver com conda ativa)
conda deactivate 2>/dev/null || true
source .venv/bin/activate

# conferir:
which python
which pip
python -c "import sys; print(sys.executable)"
# devem apontar para .../<repo>/.venv/...
```

### Windows (PowerShell)
```powershell
py -m venv .venv
# (se estiver com conda ativa)
conda deactivate
.\.venv\Scripts\Activate.ps1

# conferir:
Get-Command python
Get-Command pip
python -c "import sys; print(sys.executable)"
# devem apontar para ...\<repo>\.venv\...
```

---

## 4) Instalar dependências

```bash
pip install -r requirements.txt
```

> Se aparecer **ModuleNotFoundError: webdriver_manager**, é porque as dependências não foram instaladas no ambiente ativo. Verifique se a `venv` está ativada (veja o prompt e os comandos de verificação acima) e rode novamente o `pip install -r requirements.txt`.

---

## 5) Colocar o arquivo de upload (.txt)

Há um cenário que faz upload de um **.txt**. Deixe um arquivo de texto dentro do repositório, por exemplo:

```
resources/uploads/arquivo_teste.txt
```

No step de Forms, o caminho do upload já deve apontar para esse arquivo. Se você mudar a localização, ajuste o caminho no step `forms_steps.py`.

---

## 6) Como rodar os testes

### Rodar tudo
```bash
python -m behave -f pretty
```

### Rodar por **tag**
Tags disponíveis: `@forms`, `@windows`, `@webtables`, `@bonus`, `@progress`, `@sortable`

```bash
python -m behave -t @forms -f pretty
python -m behave -t @windows -f pretty
python -m behave -t @webtables -f pretty
python -m behave -t @bonus -f pretty
python -m behave -t @progress -f pretty
python -m behave -t @sortable -f pretty
```

### Rodar um arquivo/feature específico
```bash
python -m behave features/scenarios/forms.feature -f pretty
```

---

## 7) Estrutura do projeto (resumo)

```
.
├── features/
│   ├── scenarios/               # .feature (Gherkin)
│   │   ├── forms.feature
│   │   ├── browser_windows.feature
│   │   ├── web_tables.feature
│   │   ├── progress_bar.feature
│   │   └── sortable.feature
│   └── steps/                   # step definitions
│       ├── common_steps.py
│       ├── forms_steps.py
│       ├── browser_windows_steps.py
│       ├── web_tables_steps.py
│       ├── progress_bar_steps.py
│       └── sortable_steps.py
├── src/
│   ├── core/
│   │   └── base_page.py         # utilitários + helpers (remove ads, clicks robustos, etc.)
│   └── pages/                   # Page Objects
│       ├── forms_page.py
│       ├── browser_windows_page.py
│       ├── web_tables_page.py
│       ├── progress_bar_page.py
│       └── sortable_page.py
├── assets/
│   └── upload/
│       └── sample.txt           # arquivo usado no upload (exemplo)
├── requirements.txt
└── README.md
```

---

## 8) Sobre os cenários

- **Forms**  
  Abre **Forms → Practice Form**, preenche com dados aleatórios (Faker), faz upload do `.txt`, seleciona **State/City** via `react-select`, submete e valida o modal de sucesso.

- **Alerts, Frame & Windows → Browser Windows**  
  Abre nova janela e valida a mensagem “This is a sample page”.

- **Elements → Web Tables**  
  Cria, edita e deleta registros. Cenário bônus cria 12 registros dinamicamente e deleta todos.

- **Widgets → Progress Bar**  
  Inicia, para antes/até 25%, valida, e depois completa até 100%.

- **Interactions → Sortable**  
  Drag-and-drop para mudar a ordem dos itens (usa tentativa com DnD e fallback por JS para estabilidade).

---

## 9) Dicas de execução (VS Code)

- Abra o projeto no VS Code e selecione o **Python Interpreter** da pasta `.venv` (`Ctrl/Cmd + Shift + P` → *Python: Select Interpreter* → escolha o que aponta para `.venv`).
- Terminal integrado do VS Code já abrirá na pasta do projeto; ative a `venv` conforme o seu sistema.

---

## 10) Solução de problemas comuns

### 1) `ModuleNotFoundError: webdriver_manager`
Você instalou as dependências fora da `venv`. Ative a `venv` e rode:
```bash
pip install -r requirements.txt
```

### 2) Clique interceptado por anúncios (`ElementClickInterceptedException`)
O **DemoQA** exibe banners/iframes de ads. O projeto já remove overlays via `BasePage.remove_ads()`. Se ainda ocorrer:
- maximize a janela do navegador,
- evite extensões de bloqueio que mudem o DOM,
- rode novamente (há tentativas com fallback/JS click).

### 3) `TimeoutException` ao procurar "left menu"
O site mudou: **não há left menu** nas seções principais. Os Page Objects foram atualizados para clicar nos **cards por `<h5>`** e possuem **fallback por URL**.

### 4) `react-select` em State/City (Forms)
Algumas vezes o input está invisível/sem foco. Os helpers clicam **na opção da lista** e têm fallback para digitar no **activeElement**. Caso mude a opção/UF, ajuste o texto passado nos métodos.

### 5) Modal de sucesso (Forms) sem título visível
O método de submit espera sinais do Bootstrap (`body.modal-open`, `.modal-content`) e lê o **título** ou o **conteúdo** do modal. Em ambientes lentos pode demorar alguns segundos — o código já possui *waits* e *fallbacks*.

### 6) Drag-and-drop não determinístico (Sortable)
O DnD pode soltar no lugar errado dependendo do *timing*. Implementamos:
- Mira no topo do alvo,
- Tenta `drag_and_drop`,
- **Fallback por JavaScript** movendo o nó no DOM, garantindo o assert de ordem.

### 7) Chrome/Driver desatualizado
O `webdriver-manager` baixa e gerencia automaticamente. Se algo quebrar após atualização do Chrome, apague o cache do driver:
```bash
# macOS/Linux:
rm -rf ~/.wdm

# Windows (PowerShell):
Remove-Item -Recurse -Force $env:USERPROFILE\.wdm
```
E rode os testes novamente.

---

## 11) Execução headless (opcional)

Se o projeto tiver uma flag de **headless** no setup do driver (ex.: via variável `HEADLESS=1` em `environment.py`), você pode rodar:

```bash
export HEADLESS=1        # macOS/Linux
setx HEADLESS 1          # Windows (novo terminal)
python -m behave -f pretty
```

> Caso seu `environment.py` não implemente isso, ignore esta seção ou ajuste o setup do WebDriver conforme desejar.

---

## 12) Suporte / Contribuição

- Abra issues/PRs com descrições claras.
- Ao contribuir, mantenha o padrão de **Page Objects**, locators robustos e *waits* explícitos.

---

## 13) Licença

Defina a licença do seu projeto aqui (ex.: MIT).

---

### Atalhos úteis

```bash
# criar/ativar venv + instalar deps (macOS/Linux)
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt

# rodar todas as features
python -m behave -f pretty

# rodar só Forms
python -m behave -t @forms -f pretty

# limpar caches Python
find . -name "__pycache__" -type d -exec rm -rf {} +
```
