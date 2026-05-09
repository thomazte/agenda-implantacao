"""
Programa do TÉCNICO - Agenda de Implantação.
"""
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Tuple

import agenda_shared as db


def obter_colaborador_ou_modo_gerente() -> Tuple[str, bool]:
    """
    Lê o config.txt da pasta da aplicação.
    Retorna (nome_tecnico_ou_string_vazia, modo_gerente).
    modo_gerente=True quando há linha colaborador com valor em branco (visão só leitura).
    Se a chave colaborador não existir no arquivo → levanta ValueError para exibir ajuda ao usuário.
    """
    config_path = os.path.join(db.get_app_dir(), "config.txt")
    if not os.path.exists(config_path):
        raise ValueError(
            "Não há config.txt ao lado do programa.\n\n"
            "Para TÉCNICO: colaborador=Nome do Técnico\n\n"
            "Para GERENTE (ver todos, só leitura): inclua uma linha vazia:\ncolaborador="
        )
    chave_presente = False
    valor = ""
    with open(config_path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, val = line.split("=", 1)
            if key.strip().lower() != "colaborador":
                continue
            chave_presente = True
            valor = val.strip()
            break

    if not chave_presente:
        raise ValueError(
            "No arquivo config.txt não há a linha do colaborador.\n\n"
            "Para TÉCNICO, adicione:\ncolaborador=Nome do Técnico\n\n"
            "Para GERENTE (todos os técnicos, só leitura), adicione:\ncolaborador=\n\n"
            "(a linha precisa existir; deixe o valor em branco após o igual.)"
        )
    if valor == "":
        return "", True
    return valor, False


def main():
    try:
        colaborador, modo_gerente = obter_colaborador_ou_modo_gerente()
    except ValueError as e:
        root_err = tk.Tk()
        root_err.withdraw()
        messagebox.showerror("Configuração", str(e))
        root_err.destroy()
        return

    root = tk.Tk()
    if modo_gerente:
        root.title("Agenda de Implantação — Visão gerente (somente leitura)")
        root.geometry("1060x500")
    else:
        root.title(f"Minha Agenda - {colaborador}")
        root.geometry("950x500")
    root.minsize(750, 450)

    # Toolbar
    barra = ttk.Frame(root)
    barra.pack(fill=tk.X, padx=10, pady=(10, 0))
    btn_edit = ttk.Button(barra, text="✏️ Editar anotação/valores", command=lambda: editar_anotacao_valores())
    btn_edit.pack(side=tk.LEFT, padx=2)
    if modo_gerente:
        btn_edit.configure(state="disabled")
    ttk.Button(barra, text="🔄 Atualizar agora", command=lambda: recarregar()).pack(side=tk.LEFT, padx=2)
    ttk.Button(barra, text="📊 Exportar planilha", command=exportar_planilha).pack(side=tk.LEFT, padx=2)
    ttk.Button(barra, text="📄 Exportar PDF", command=exportar_pdf).pack(side=tk.LEFT, padx=2)

    # Tabela (gerente vê coluna Colaborador; técnico não — é redundante)
    if modo_gerente:
        colunas = ("colaborador", "cliente", "data", "hora", "observacao", "status", "anotacao", "valores")
    else:
        colunas = ("cliente", "data", "hora", "observacao", "status", "anotacao", "valores")
    tree = ttk.Treeview(root, columns=colunas, show="headings", height=20, selectmode="browse")
    if modo_gerente:
        tree.heading("colaborador", text="Colaborador")
        tree.column("colaborador", width=120)
    tree.heading("cliente", text="Cliente")
    tree.heading("data", text="Data")
    tree.heading("hora", text="Hora")
    tree.heading("observacao", text="Observação")
    tree.heading("status", text="Status")
    tree.heading("anotacao", text="Anotação")
    tree.heading("valores", text="Valores")
    tree.column("cliente", width=180)
    tree.column("data", width=90)
    tree.column("hora", width=70)
    tree.column("observacao", width=200)
    tree.column("status", width=110)
    tree.column("anotacao", width=130)
    tree.column("valores", width=90)
    scroll_y = ttk.Scrollbar(root)
    scroll_x = ttk.Scrollbar(root, orient=tk.HORIZONTAL)
    tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
    scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
    scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    scroll_y.config(command=tree.yview)
    scroll_x.config(command=tree.xview)
    def on_double_click(_event):
        if modo_gerente:
            messagebox.showinfo(
                "Somente leitura",
                "Na visão gerente não é possível editar anotações ou valores. Use o programa do técnico em cada máquina de campo.",
            )
            return
        editar_anotacao_valores()

    tree.bind("<Double-1>", on_double_click)

    def recarregar():
        for item in tree.get_children():
            tree.delete(item)
        try:
            caminho = db.get_db_path()
            db.criar_banco_se_nao_existir(caminho)
            filt = None if modo_gerente else colaborador
            rows = db.listar_agendamentos(colaborador=filt, caminho=caminho)
            for r in rows:
                id_, cliente, col, data, hora, obs, status = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
                anot = (r[7] or "")[:35] if len(r) > 7 else ""
                val = (r[8] or "")[:25] if len(r) > 8 else ""
                if modo_gerente:
                    valores_linha = (col, cliente, data, hora, (obs or "")[:35], status, anot, val)
                else:
                    valores_linha = (cliente, data, hora, (obs or "")[:40], status, anot, val)
                tree.insert("", tk.END, iid=str(id_), values=valores_linha)
        except Exception as ex:
            messagebox.showerror("Erro", f"Erro ao carregar: {ex}")

    def selecionado_id():
        sel = tree.selection()
        if not sel:
            return None
        try:
            return int(sel[0])
        except ValueError:
            return None

    def editar_anotacao_valores():
        if modo_gerente:
            messagebox.showinfo(
                "Somente leitura",
                "Na visão gerente não é possível editar anotações ou valores.",
            )
            return
        id_ = selecionado_id()
        if id_ is None:
            messagebox.showinfo("Aviso", "Selecione um agendamento para editar anotação e valores.")
            return
        row = db.obter_agendamento_por_id(id_)
        if not row:
            return
        top = tk.Toplevel(root)
        top.title("Anotação e Valores")
        top.geometry("400x180")
        top.transient(root)
        top.grab_set()
        f = ttk.Frame(top, padding=15)
        f.pack(fill=tk.BOTH, expand=True)
        ttk.Label(f, text="Anotação:").grid(row=0, column=0, sticky=tk.W, pady=4)
        e_anot = tk.Text(f, width=40, height=3)
        e_anot.grid(row=0, column=1, sticky=tk.EW, pady=4, padx=5)
        e_anot.insert("1.0", row[7] if len(row) > 7 else "")
        ttk.Label(f, text="Valores:").grid(row=1, column=0, sticky=tk.W, pady=4)
        e_val = ttk.Entry(f, width=40)
        e_val.grid(row=1, column=1, sticky=tk.EW, pady=4, padx=5)
        e_val.insert(0, row[8] if len(row) > 8 else "")
        def salvar():
            try:
                db.atualizar_anotacao_valores(id_, e_anot.get("1.0", tk.END).strip(), e_val.get().strip())
                top.destroy()
                recarregar()
                messagebox.showinfo("OK", "Anotação e valores atualizados.")
            except Exception as ex:
                messagebox.showerror("Erro", str(ex))
        ttk.Button(f, text="Salvar", command=salvar).grid(row=2, column=1, pady=10, sticky=tk.E)
        top.columnconfigure(1, weight=1)

    def exportar_planilha():
        caminho = db.get_db_path()
        filt = None if modo_gerente else colaborador
        rows = db.listar_agendamentos(colaborador=filt, caminho=caminho)
        if not rows:
            messagebox.showinfo("Exportar", "Não há agendamentos para exportar.")
            return
        nome_arq = "agenda_consolidada" if modo_gerente else f"minha_agenda_{colaborador.replace(' ', '_')}"
        arquivo = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Planilha CSV", "*.csv"), ("Todos", "*.*")],
            initialfile=f"{nome_arq}.csv",
        )
        if not arquivo:
            return
        try:
            db.exportar_planilha(arquivo, rows)
            messagebox.showinfo("Exportar", f"Planilha salva em:\n{arquivo}")
        except Exception as ex:
            messagebox.showerror("Erro", str(ex))

    def exportar_pdf():
        caminho = db.get_db_path()
        filt = None if modo_gerente else colaborador
        rows = db.listar_agendamentos(colaborador=filt, caminho=caminho)
        if not rows:
            messagebox.showinfo("Exportar", "Não há agendamentos para exportar.")
            return
        nome_arq = "agenda_consolidada" if modo_gerente else f"minha_agenda_{colaborador.replace(' ', '_')}"
        arquivo = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf"), ("Todos", "*.*")],
            initialfile=f"{nome_arq}.pdf",
        )
        if not arquivo:
            return
        titulo_pdf = "Agenda consolidada — todos os técnicos" if modo_gerente else f"Minha Agenda - {colaborador}"
        err = db.exportar_pdf(arquivo, rows, titulo=titulo_pdf)
        if err:
            messagebox.showerror("Exportar PDF", err)
        else:
            messagebox.showinfo("Exportar", f"PDF salvo em:\n{arquivo}")

    def atualizar_periodicamente():
        recarregar()
        root.after(30000, atualizar_periodicamente)

    if modo_gerente:
        rodape = "Visão de todos os técnicos — somente leitura — atualização automática a cada 30 segundos"
    else:
        rodape = f"Agenda de {colaborador} — atualização automática a cada 30 segundos"
    ttk.Label(root, text=rodape, font=("Segoe UI", 9), foreground="gray").pack(pady=2)

    recarregar()
    root.after(30000, atualizar_periodicamente)
    root.mainloop()


if __name__ == "__main__":
    main()
