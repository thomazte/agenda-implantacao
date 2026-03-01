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
   Crie uma pasta na rede (ex.: `\\servidor\agenda`) com permissão de leitura/escrita para supervisor e leitura para técnicos.  
   No `config.txt` de **todas** as máquinas (supervisor e técnicos), descomente e ajuste:

   ```text
   caminho_banco=\\servidor\agenda\implantacao.db
   ```

   Assim o banco fica centralizado e qualquer atualização do supervisor é vista por todos.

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
4. **Técnico:** no `config.txt` dessa máquina defina `colaborador=Nome do Técnico` e execute **AgendaTecnico.exe**.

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

1. No `config.txt` **dessa máquina**, defina o nome do técnico:
   ```text
   colaborador=João Silva
   ```
   (Use o mesmo nome que o supervisor usa no campo "Colaborador".)

2. Se usar banco em rede, coloque também no `config.txt` o mesmo `caminho_banco` do supervisor.

3. Abra o programa do técnico (Python ou .exe):
   ```text
   python src\agenda_tecnico.py
   ```
   Ou **scripts\iniciar_tecnico.bat** / **AgendaTecnico.exe**.
4. Só aparecem os agendamentos **desse** técnico. A tela atualiza automaticamente a cada 30 segundos; também pode clicar em **"🔄 Atualizar agora"**.
5. O técnico pode **editar Anotação e Valores**: selecione um agendamento e use **"✏️ Editar anotação/valores"** (ou duplo clique na linha). Apenas esses dois campos são editáveis pelo técnico.
6. **Compartilhar:** use **📊 Exportar planilha** (CSV) ou **📄 Exportar PDF** para enviar sua agenda.

### Gerente

O gerente pode usar o **programa do técnico** com `colaborador=` em branco **ou** você pode criar um `config_gerente.txt` e um atalho que use um colaborador fixo, se quiser que o gerente veja apenas um técnico.  
Para ver todos, use o **programa do supervisor** (só leitura nas abas, se não quiser que o gerente edite).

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

Assim cada um usa só o seu programa: supervisor com todas as planilhas, técnicos só a sua agenda.
