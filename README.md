# Agenda de Implantação

Sistema de agenda compartilhada para implantação: **um programa para o supervisor** (com planilha por técnico) e **um programa para cada técnico** (só a agenda dele). Quando o supervisor atualiza, as máquinas dos técnicos passam a mostrar as alterações.

## Campos

- **Cliente**
- **Colaborador** (técnico responsável)
- **Data**
- **Hora**
- **Observação**
- **Status** (Agendado, Em andamento, Concluído, Cancelado)
- **Anotação** — apenas o **técnico** pode editar (o supervisor só visualiza).
- **Valores** — apenas o **técnico** pode editar (o supervisor só visualiza).

---

## Instalação

1. **Python**  
   Instale o [Python 3](https://www.python.org/downloads/) (3.8 ou superior). Na instalação, marque a opção "Add Python to PATH".

2. **Dependências**  
   Na pasta do projeto, execute:
   ```text
   pip install -r requirements.txt
   ```
   (Necessário para exportar em PDF; a planilha CSV usa só a biblioteca padrão.)

3. **Copiar a pasta**  
   Copie a pasta `agenda-implantacao` para um local acessível:
   - **Supervisor:** na sua máquina (ou em pasta de rede).
   - **Técnicos e gerente:** em cada máquina de suporte/gerente (ou em rede, desde que todas apontem para o mesmo banco).

4. **Banco em rede (recomendado)**  
   Crie uma pasta na rede (ex.: `\\servidor\agenda`) e defina permissões assim:
   - **Supervisor:** leitura e escrita na pasta e no arquivo `implantacao.db`.
   - **Técnicos** (programa AgendaTecnico): também **leitura e escrita** no mesmo arquivo — são necessários para gravar **Anotação** e **Valores**.
   - **Gerente**, se usar só o modo “visão consolidada” (somente leitura no uso normal): pode ter só **leitura** no arquivo, desde que ninguém nessa máquina precise gravar pela agenda — na prática, muitas equipes concedem escrita igual à dos técnicos para evitar erro de permissão em atualizações do SQLite ao abrir o banco em rede.

   No `config.txt` de **todas** as máquinas (supervisor, técnicos e gerente), descomente e ajuste o mesmo caminho:

   ```text
   caminho_banco=\\servidor\agenda\implantacao.db
   ```

   Assim o banco fica centralizado e qualquer atualização é vista por todos.

---

## Implantação em outras empresas — checklist rápido

**Modelo indicado**

- Excelente para equipas **pequenas e médias** (por exemplo até cerca de **5–25 utilizadores**, em escritório ou rede LAN estável).
- **Um único arquivo** `implantacao.db` como fonte oficial; programa do supervisor para planear; programa do técnico em cada campo (e opcionalmente visão gerente).

**TI / administrador**

1. Garantir o **mesmo** `caminho_banco` em todos os `config.txt`.
2. Permissões de pasta: escrita para quem **cria/edita dados** no banco (supervisor + técnicos).
3. **Backup**: copiar o `implantacao.db` com rotina definida (diária/semanal) e testar uma restauração.
4. Encorajar **rede estável**: Wi‑Fi agressivo, VPN lentíssima ou link instável aumentam falhas típicas de SQLite em arquivo partilhado (bloqueios, “database is locked”, timeouts). O programa usa espera mais longa em conexão; ainda assim a rede boa evita suporte desnecessário.
5. Antivírus: exclusão ou política que não bloqueie o `.db` em uso (quando aplicável).

**Limitações a comunicar ao cliente**

- Não há **login** na aplicação: o controlo é por **quem tem o executável** e **acesso à pasta** do banco.
- Muitas **escritas simultâneas** em cima do mesmo ficheiro em rede podem, em alguns cenários, exigir repetir a ação ou rever arquitetura (serviço dedicado) — pouco comum em equipas do tamanho típico desta ferramenta.

---

## Executáveis (.exe) — não precisa instalar Python

Você pode gerar **AgendaSupervisor.exe** e **AgendaTecnico.exe** e distribuir para as máquinas. Quem recebe não precisa ter Python instalado.

### Como gerar os .exe (uma vez, na sua máquina)

1. Instale as dependências do projeto (incluindo reportlab, para PDF):
   ```text
   pip install -r requirements.txt
   ```
2. Na pasta do projeto, execute:
   ```text
   scripts\build_exe.bat
   ```
   (Ou instale o PyInstaller e rode manualmente os comandos do script.)
3. Os executáveis serão criados em:
   - `dist\AgendaSupervisor.exe`
   - `dist\AgendaTecnico.exe`

### Como distribuir e usar os .exe

1. Copie para cada máquina a pasta **dist** (ou só os .exe que for usar).
2. Na **mesma pasta** do executável, coloque o **config.txt** (e, se for banco local, o arquivo **implantacao.db** ficará na mesma pasta ao ser criado).
3. **Supervisor:** execute **AgendaSupervisor.exe** (duplo clique).
4. **Técnico ou gerente:** use **AgendaTecnico.exe** com o `config.txt` adequado (veja seções abaixo):  
   - **Técnico:** `colaborador=Nome do Técnico` (igual ao nome nas abas do supervisor).  
   - **Gerente (todos, só leitura):** linha `colaborador=` com valor em branco após o `=` (a linha tem de existir).

O programa procura sempre o `config.txt` e o banco na pasta onde está o .exe (ou no caminho indicado em `caminho_banco` no config).

---

## Uso com Python (alternativa ao .exe)

1. Abra o programa do supervisor (Python instalado):
   ```text
   python src\agenda_supervisor.py
   ```
   Ou use **scripts\iniciar_supervisor.bat** / **AgendaSupervisor.exe** (se já tiver gerado).
2. Cada **aba** é a planilha de um técnico.
3. Use **"➕ Nova aba (novo técnico)"** para criar a planilha de outro técnico.
4. Em cada aba: **➕ Novo**, **✏️ Editar**, **🗑️ Excluir**, **🔄 Atualizar**, **❌ Excluir técnico**, **📊 Exportar planilha**, **📄 Exportar PDF**.
5. Ao salvar, as alterações ficam no banco; nas máquinas dos técnicos a lista atualiza sozinha (a cada 30 segundos) ou quando clicarem em "Atualizar agora".
6. **Compartilhar:** use **Exportar planilha** (CSV, abre no Excel) ou **Exportar PDF** para enviar a agenda da aba atual.

### Em cada computador de TÉCNICO

1. No `config.txt` **dessa máquina**, defina o nome do técnico (a linha `colaborador` **tem** de existir):
   ```text
   colaborador=João Silva
   ```
   (Use **exatamente** o mesmo nome que o supervisor usa no campo Colaborador e nas abas.)

2. Se usar banco em rede, use no `config.txt` o **mesmo** `caminho_banco` que o supervisor.

3. Abra o programa do técnico (Python ou .exe):
   ```text
   python src\agenda_tecnico.py
   ```
   Ou **scripts\iniciar_tecnico.bat** / **AgendaTecnico.exe**.

4. Só aparecem os agendamentos **desse** técnico. A tela atualiza automaticamente a cada 30 segundos; também pode clicar em **"🔄 Atualizar agora"**.

5. O técnico pode **editar Anotação e Valores**: selecione um agendamento e use **"✏️ Editar anotação/valores"** (ou duplo clique na linha). Apenas esses dois campos são editáveis pelo técnico.

6. **Compartilhar:** use **📊 Exportar planilha** (CSV) ou **📄 Exportar PDF** para enviar sua agenda.

### Gerente (visão consolidada, só leitura)

Para o gerente ver **todos** os agendamentos de todos os técnicos **sem editar**:

1. No `config.txt` da máquina do gerente, inclua a linha `colaborador` com **valor vazio** (nada após o `=`):
   ```text
   colaborador=
   ```

2. Abra **AgendaTecnico.exe** (ou `agenda_tecnico.py`). A janela mostra a lista completa com coluna **Colaborador**, exportação CSV/PDF continua disponível e a edição de anotação/valores fica **desabilitada**.

**Alternativas**

- Para ver apenas **um** técnico pelo mesmo programa: use `colaborador=Nome específico` como qualquer técnico.
- O **programa do supervisor** continua disponível para quem deve **criar/editar/cancelar** agendamentos; não o distribua ao gerente se não quiser que altere dados.

---

## Resumo dos arquivos

Estrutura do projeto:

```text
agenda-implantacao/
  config.txt           # Configuração (caminho_banco, colaborador no técnico)
  requirements.txt    # Dependências (reportlab para PDF)
  README.md
  src/
    agenda_shared.py    # Módulo compartilhado (banco, exportação)
    agenda_supervisor.py
    agenda_tecnico.py
  scripts/
    build_exe.bat      # Gera os .exe (AgendaSupervisor, AgendaTecnico)
    iniciar_supervisor.bat
    iniciar_tecnico.bat
  dist/                # Criada ao gerar .exe
  build/               # Temporários do PyInstaller
```

| Arquivo / Pasta   | Função |
|-------------------|--------|
| `src/`            | Código Python (supervisor, técnico, shared) |
| `scripts/`        | Atalhos .bat para rodar e para gerar .exe |
| `config.txt`      | `caminho_banco` e (no técnico) `colaborador` |
| `implantacao.db`  | Banco SQLite (local ou em rede) |

---

## Atalhos no Windows (quando usa Python)

Para não precisar abrir o terminal, use os `.bat` ou, de preferência, os **.exe** gerados por `build_exe.bat` (duplo clique).

Com Python instalado:

- **Supervisor:** crie um atalho com destino:
  `python "C:\caminho\agenda-implantacao\src\agenda_supervisor.py"`
- **Técnico:** mesmo caminho, mas `agenda_tecnico.py`.

Ou use os `.bat` na pasta **scripts**:

- **Supervisor:** `scripts\iniciar_supervisor.bat`
- **Técnico:** `scripts\iniciar_tecnico.bat`

Assim cada papel usa o programa adequado: supervisor com todas as planilhas; técnicos com a agenda própria; gerente opcionalmente com **AgendaTecnico** e `colaborador=` vazio para visão consolidada só leitura.
