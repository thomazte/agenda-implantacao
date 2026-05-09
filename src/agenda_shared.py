"""
Módulo compartilhado entre o programa do supervisor e dos técnicos.
Gerencia o banco SQLite da agenda (pode ficar em pasta de rede).
"""
import sqlite3
import os
import sys
from datetime import datetime
from typing import List, Optional, Tuple


def get_app_dir() -> str:
    """Pasta do executável (.exe) ou do script. Onde ficam config.txt e implantacao.db."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    base = os.path.dirname(os.path.abspath(__file__))
    # Quando os scripts estão em src/, config e banco ficam na raiz do projeto
    if os.path.basename(base) == "src":
        return os.path.dirname(base)
    return base


def get_db_path() -> str:
    config_path = os.path.join(get_app_dir(), "config.txt")
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    if key.strip().lower() == "caminho_banco":
                        return val.strip()
    return os.path.join(get_app_dir(), "implantacao.db")


def criar_banco_se_nao_existir(caminho: str) -> None:
    os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    conn = sqlite3.connect(caminho)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS agendamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            colaborador TEXT NOT NULL,
            data TEXT NOT NULL,
            hora TEXT NOT NULL,
            observacao TEXT,
            status TEXT NOT NULL,
            anotacao TEXT,
            valores TEXT,
            criado_em TEXT,
            atualizado_em TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tecnicos (
            nome TEXT PRIMARY KEY
        )
    """)
    conn.commit()
    # Migração: adicionar colunas anotacao e valores se não existirem (banco antigo)
    cur = conn.execute("PRAGMA table_info(agendamentos)")
    colunas = [r[1] for r in cur.fetchall()]
    if "anotacao" not in colunas:
        conn.execute("ALTER TABLE agendamentos ADD COLUMN anotacao TEXT")
    if "valores" not in colunas:
        conn.execute("ALTER TABLE agendamentos ADD COLUMN valores TEXT")
    conn.commit()
    conn.close()


def obter_conexao(caminho: Optional[str] = None):
    if caminho is None:
        caminho = get_db_path()
    # timeout + busy_timeout ajudam com banco em pasta de rede (vários PCs)
    conn = sqlite3.connect(caminho, timeout=25.0)
    conn.execute("PRAGMA busy_timeout = 25000")
    return conn


def listar_tecnicos(caminho: Optional[str] = None) -> List[str]:
    conn = obter_conexao(caminho)
    cur = conn.execute("SELECT nome FROM tecnicos ORDER BY nome")
    tecnicos = [row[0] for row in cur.fetchall()]
    # Se não houver técnicos cadastrados, migrar a partir dos agendamentos
    if not tecnicos:
        cur = conn.execute(
            "SELECT DISTINCT colaborador FROM agendamentos ORDER BY colaborador"
        )
        tecnicos = [row[0] for row in cur.fetchall()]
        for t in tecnicos:
            conn.execute("INSERT OR IGNORE INTO tecnicos (nome) VALUES (?)", (t,))
        conn.commit()
    conn.close()
    return tecnicos


def adicionar_tecnico(nome: str, caminho: Optional[str] = None) -> None:
    conn = obter_conexao(caminho)
    conn.execute("INSERT OR IGNORE INTO tecnicos (nome) VALUES (?)", (nome.strip(),))
    conn.commit()
    conn.close()


def excluir_tecnico(nome: str, caminho: Optional[str] = None) -> None:
    conn = obter_conexao(caminho)
    conn.execute("DELETE FROM tecnicos WHERE nome = ?", (nome,))
    conn.execute("DELETE FROM agendamentos WHERE colaborador = ?", (nome,))
    conn.commit()
    conn.close()


def listar_agendamentos(
    colaborador: Optional[str] = None,
    caminho: Optional[str] = None,
) -> List[Tuple]:
    conn = obter_conexao(caminho)
    if colaborador:
        cur = conn.execute(
            """SELECT id, cliente, colaborador, data, hora, observacao, status, anotacao, valores, criado_em, atualizado_em
               FROM agendamentos WHERE colaborador = ? ORDER BY data, hora""",
            (colaborador,),
        )
    else:
        cur = conn.execute(
            """SELECT id, cliente, colaborador, data, hora, observacao, status, anotacao, valores, criado_em, atualizado_em
               FROM agendamentos ORDER BY colaborador, data, hora"""
        )
    rows = cur.fetchall()
    conn.close()
    return rows


def inserir_agendamento(
    cliente: str,
    colaborador: str,
    data: str,
    hora: str,
    observacao: str,
    status: str,
    anotacao: Optional[str] = None,
    valores: Optional[str] = None,
    caminho: Optional[str] = None,
) -> int:
    agora = datetime.now().isoformat()
    conn = obter_conexao(caminho)
    cur = conn.execute(
        """INSERT INTO agendamentos (cliente, colaborador, data, hora, observacao, status, anotacao, valores, criado_em, atualizado_em)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (cliente, colaborador, data, hora, observacao or "", status, anotacao or "", valores or "", agora, agora),
    )
    conn.commit()
    id_ = cur.lastrowid
    conn.close()
    return id_


def atualizar_agendamento(
    id_: int,
    cliente: str,
    colaborador: str,
    data: str,
    hora: str,
    observacao: str,
    status: str,
    anotacao: Optional[str] = None,
    valores: Optional[str] = None,
    caminho: Optional[str] = None,
) -> None:
    agora = datetime.now().isoformat()
    conn = obter_conexao(caminho)
    conn.execute(
        """UPDATE agendamentos SET cliente=?, colaborador=?, data=?, hora=?, observacao=?, status=?, anotacao=?, valores=?, atualizado_em=?
           WHERE id=?""",
        (cliente, colaborador, data, hora, observacao or "", status, anotacao or "", valores or "", agora, id_),
    )
    conn.commit()
    conn.close()


def atualizar_anotacao_valores(
    id_: int,
    anotacao: str,
    valores: str,
    caminho: Optional[str] = None,
) -> None:
    """Atualiza apenas anotação e valores (para uso pelo técnico)."""
    agora = datetime.now().isoformat()
    conn = obter_conexao(caminho)
    conn.execute(
        "UPDATE agendamentos SET anotacao=?, valores=?, atualizado_em=? WHERE id=?",
        (anotacao or "", valores or "", agora, id_),
    )
    conn.commit()
    conn.close()


def excluir_agendamento(id_: int, caminho: Optional[str] = None) -> None:
    conn = obter_conexao(caminho)
    conn.execute("DELETE FROM agendamentos WHERE id=?", (id_,))
    conn.commit()
    conn.close()


def obter_agendamento_por_id(id_: int, caminho: Optional[str] = None) -> Optional[Tuple]:
    conn = obter_conexao(caminho)
    cur = conn.execute(
        "SELECT id, cliente, colaborador, data, hora, observacao, status, anotacao, valores FROM agendamentos WHERE id=?",
        (id_,),
    )
    row = cur.fetchone()
    conn.close()
    return row


def exportar_planilha(caminho_arquivo: str, rows: List[Tuple]) -> None:
    """Exporta agendamentos para CSV (abre no Excel). rows = listar_agendamentos()."""
    import csv
    cabecalho = ["Cliente", "Colaborador", "Data", "Hora", "Observação", "Status", "Anotação", "Valores"]
    with open(caminho_arquivo, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(cabecalho)
        for r in rows:
            # r: id, cliente, col, data, hora, obs, status, anotacao, valores, ...
            w.writerow([
                r[1] or "", r[2] or "", r[3] or "", r[4] or "",
                (r[5] or ""), r[6] or "", (r[7] or ""), (r[8] or ""),
            ])


def exportar_pdf(caminho_arquivo: str, rows: List[Tuple], titulo: str = "Agenda de Implantação") -> Optional[str]:
    """Exporta agendamentos para PDF. Retorna None se OK, ou mensagem de erro se reportlab não estiver instalado."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
    except ImportError:
        return "Para exportar em PDF instale: pip install reportlab"

    doc = SimpleDocTemplate(caminho_arquivo, pagesize=A4, rightMargin=1.5*cm, leftMargin=1.5*cm, topMargin=1.5*cm, bottomMargin=1.5*cm)
    estilo = getSampleStyleSheet()
    elementos = [Paragraph(titulo, ParagraphStyle(name="Titulo", fontName="Helvetica-Bold", fontSize=14)), Spacer(1, 12)]

    cabecalho = ["Cliente", "Colaborador", "Data", "Hora", "Observação", "Status", "Anotação", "Valores"]
    dados = [cabecalho]
    for r in rows:
        dados.append([
            (r[1] or "")[:25], (r[2] or "")[:15], r[3] or "", r[4] or "",
            (r[5] or "")[:30], (r[6] or "")[:12], (r[7] or "")[:25], (r[8] or "")[:15],
        ])
    t = Table(dados, colWidths=[4*cm, 3*cm, 2.2*cm, 1.5*cm, 4*cm, 2.5*cm, 3.5*cm, 2.5*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4472C4")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#E7E6E6")]),
    ]))
    elementos.append(t)
    doc.build(elementos)
    return None
