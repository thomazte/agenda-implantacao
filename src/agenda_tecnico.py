"""
Programa do TÉCNICO - Agenda de Implantação.
"""
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import agenda_shared as db


def get_colaborador_config() -> str:
    """Lê o nome do colaborador (técnico) do config.txt."""
    config_path = os.path.join(db.get_app_dir(), "config.txt")
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    if key.strip().lower() == "colaborador":
                        return val.strip()
    return ""


def main():
    colaborador = get_colaborador_config()
    if not colaborador:
        messagebox.showerror(
            "Configuração",
            "No arquivo config.txt não foi encontrado o nome do técnico.\n\n"
            "Adicione uma linha:\ncolaborador=Nome do Técnico\n\n"
            "Cada máquina de técnico deve ter seu próprio config.txt com o nome correto."
        )
        return

    root = tk.Tk()
    root.title(f"Minha Agenda - {colaborador}")
    root.minsize(750, 450)
    root.geometry("950x500")

    # Toolbar
    barra = ttk.Frame(root)
    barra.pack(fill=tk.X, padx=10, pady=(10, 0))
    ttk.Button(barra, text="✏️ Editar anotação/valores", command=lambda: editar_anotacao_valores()).pack(side=tk.LEFT, padx=2)
    ttk.Button(barra, text="🔄 Atualizar agora", command=lambda: recarregar()).pack(side=tk.LEFT, padx=2)
    ttk.Button(barra, text="📊 Exportar planilha", command=exportar_planilha).pack(side=tk.LEFT, padx=2)
    ttk.Button(barra, text="📄 Exportar PDF", command=exportar_pdf).pack(side=tk.LEFT, padx=2)

    # Tabela
    colunas = ("cliente", "data", "hora", "observacao", "status", "anotacao", "valores")
    tree = ttk.Treeview(root, columns=colunas, show="headings", height=20, selectmode="browse")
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
    tree.column("observacao", width=220)
    tree.column("status", width=110)
    tree.column("anotacao", width=150)
    tree.column("valores", width=100)
    scroll_y = ttk.Scrollbar(root)
    scroll_x = ttk.Scrollbar(root, orient=tk.HORIZONTAL)
    tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
    scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
    scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    scroll_y.config(command=tree.yview)
    scroll_x.config(command=tree.xview)
    tree.bind("<Double-1>", lambda e: editar_anotacao_valores())

    def recarregar():
        for item in tree.get_children():
            tree.delete(item)
        try:
            caminho = db.get_db_path()
            db.criar_banco_se_nao_existir(caminho)
            rows = db.listar_agendamentos(colaborador=colaborador, caminho=caminho)
            for r in rows:
                id_, cliente, col, data, hora, obs, status = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
                anot = (r[7] or "")[:35] if len(r) > 7 else ""
                val = (r[8] or "")[:25] if len(r) > 8 else ""
                tree.insert("", tk.END, iid=str(id_), values=(cliente, data, hora, (obs or "")[:40], status, anot, val))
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
        rows = db.listar_agendamentos(colaborador=colaborador, caminho=caminho)
        if not rows:
            messagebox.showinfo("Exportar", "Não há agendamentos para exportar.")
            return
        arquivo = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Planilha CSV", "*.csv"), ("Todos", "*.*")],
            initialfile=f"minha_agenda_{colaborador.replace(' ', '_')}.csv",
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
        rows = db.listar_agendamentos(colaborador=colaborador, caminho=caminho)
        if not rows:
            messagebox.showinfo("Exportar", "Não há agendamentos para exportar.")
            return
        arquivo = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf"), ("Todos", "*.*")],
            initialfile=f"minha_agenda_{colaborador.replace(' ', '_')}.pdf",
        )
        if not arquivo:
            return
        err = db.exportar_pdf(arquivo, rows, titulo=f"Minha Agenda - {colaborador}")
        if err:
            messagebox.showerror("Exportar PDF", err)
        else:
            messagebox.showinfo("Exportar", f"PDF salvo em:\n{arquivo}")

    def atualizar_periodicamente():
        recarregar()
        root.after(30000, atualizar_periodicamente)

    ttk.Label(
        root,
        text=f"Agenda de {colaborador} — atualização automática a cada 30 segundos",
        font=("Segoe UI", 9),
        foreground="gray",
    ).pack(pady=2)

    recarregar()
    root.after(30000, atualizar_periodicamente)
    root.mainloop()


if __name__ == "__main__":
    main()
