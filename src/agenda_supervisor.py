"""
Programa do SUPERVISOR - Agenda de Implantação.
Uma aba (planilha) para cada técnico. Atualizações aparecem nas máquinas dos técnicos.
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import agenda_shared as db
from datetime import datetime

STATUS_OPCOES = ["Agendado", "Em andamento", "Concluído", "Cancelado"]


class AbaTecnico(ttk.Frame):
    """Uma aba com a planilha de um técnico."""

    def __init__(self, parent, nome_tecnico, on_excluir_tecnico=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.nome_tecnico = nome_tecnico
        self.on_excluir_tecnico = on_excluir_tecnico
        self.criar_widgets()

    def criar_widgets(self):
        # Toolbar
        barra = ttk.Frame(self)
        barra.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(barra, text="➕ Novo", command=self.novo).pack(side=tk.LEFT, padx=2)
        ttk.Button(barra, text="✏️ Editar", command=self.editar).pack(side=tk.LEFT, padx=2)
        ttk.Button(barra, text="🗑️ Excluir", command=self.excluir).pack(side=tk.LEFT, padx=2)
        ttk.Button(barra, text="🔄 Atualizar", command=self.recarregar).pack(side=tk.LEFT, padx=2)
        if self.on_excluir_tecnico:
            ttk.Button(barra, text="❌ Excluir técnico", command=self.excluir_tecnico).pack(side=tk.LEFT, padx=2)
        ttk.Button(barra, text="📊 Exportar planilha", command=self.exportar_planilha).pack(side=tk.LEFT, padx=2)
        ttk.Button(barra, text="📄 Exportar PDF", command=self.exportar_pdf).pack(side=tk.LEFT, padx=2)

        # Treeview (tabela)
        colunas = ("cliente", "data", "hora", "observacao", "status", "anotacao", "valores")
        self.tree = ttk.Treeview(self, columns=colunas, show="headings", height=18, selectmode="browse")
        self.tree.heading("cliente", text="Cliente")
        self.tree.heading("data", text="Data")
        self.tree.heading("hora", text="Hora")
        self.tree.heading("observacao", text="Observação")
        self.tree.heading("status", text="Status")
        self.tree.heading("anotacao", text="Anotação")
        self.tree.heading("valores", text="Valores")
        self.tree.column("cliente", width=160)
        self.tree.column("data", width=90)
        self.tree.column("hora", width=60)
        self.tree.column("observacao", width=180)
        self.tree.column("status", width=100)
        self.tree.column("anotacao", width=140)
        self.tree.column("valores", width=100)
        scroll_y = ttk.Scrollbar(self)
        scroll_x = ttk.Scrollbar(self, orient=tk.HORIZONTAL)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=(0, 5))
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)
        self.tree.bind("<Double-1>", lambda e: self.editar())
        self.recarregar()

    def recarregar(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            caminho = db.get_db_path()
            db.criar_banco_se_nao_existir(caminho)
            rows = db.listar_agendamentos(colaborador=self.nome_tecnico, caminho=caminho)
            for r in rows:
                id_, cliente, col, data, hora, obs, status = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
                anot = (r[7] or "")[:30] if len(r) > 7 else ""
                val = (r[8] or "")[:20] if len(r) > 8 else ""
                self.tree.insert("", tk.END, iid=str(id_), values=(cliente, data, hora, (obs or "")[:30], status, anot, val))
        except Exception as ex:
            messagebox.showerror("Erro", f"Erro ao carregar: {ex}")

    def selecionado(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return int(self.tree.selection()[0])

    def novo(self):
        self.dialogo_registro(None)

    def editar(self):
        id_ = self.selecionado()
        if id_ is None:
            messagebox.showinfo("Aviso", "Selecione um agendamento para editar.")
            return
        try:
            row = db.obter_agendamento_por_id(id_)
            if row:
                self.dialogo_registro(row)
        except Exception as ex:
            messagebox.showerror("Erro", str(ex))

    def dialogo_registro(self, row=None):
        is_edicao = row is not None
        top = tk.Toplevel(self)
        top.title("Editar agendamento" if is_edicao else "Novo agendamento")
        top.geometry("440x420")
        top.transient(self.winfo_toplevel())
        top.grab_set()

        f = ttk.Frame(top, padding=15)
        f.pack(fill=tk.BOTH, expand=True)

        ttk.Label(f, text="Cliente:").grid(row=0, column=0, sticky=tk.W, pady=4)
        e_cliente = ttk.Entry(f, width=40)
        e_cliente.grid(row=0, column=1, sticky=tk.EW, pady=4, padx=5)

        ttk.Label(f, text="Colaborador (técnico):").grid(row=1, column=0, sticky=tk.W, pady=4)
        e_colab = ttk.Entry(f, width=40)
        e_colab.insert(0, self.nome_tecnico)
        e_colab.grid(row=1, column=1, sticky=tk.EW, pady=4, padx=5)

        ttk.Label(f, text="Data (ex: 2025-02-28):").grid(row=2, column=0, sticky=tk.W, pady=4)
        e_data = ttk.Entry(f, width=40)
        e_data.grid(row=2, column=1, sticky=tk.EW, pady=4, padx=5)

        ttk.Label(f, text="Hora (ex: 14:00):").grid(row=3, column=0, sticky=tk.W, pady=4)
        e_hora = ttk.Entry(f, width=40)
        e_hora.grid(row=3, column=1, sticky=tk.EW, pady=4, padx=5)

        ttk.Label(f, text="Observação:").grid(row=4, column=0, sticky=tk.NW, pady=4)
        e_obs = tk.Text(f, width=35, height=3)
        e_obs.grid(row=4, column=1, sticky=tk.EW, pady=4, padx=5)

        ttk.Label(f, text="Status:").grid(row=5, column=0, sticky=tk.W, pady=4)
        status_var = tk.StringVar(value=STATUS_OPCOES[0])
        cb_status = ttk.Combobox(f, textvariable=status_var, values=STATUS_OPCOES, state="readonly", width=37)
        cb_status.grid(row=5, column=1, sticky=tk.EW, pady=4, padx=5)

        ttk.Label(f, text="Anotação (só técnico edita):").grid(row=6, column=0, sticky=tk.W, pady=4)
        e_anotacao = ttk.Entry(f, width=40, state="readonly")
        e_anotacao.grid(row=6, column=1, sticky=tk.EW, pady=4, padx=5)

        ttk.Label(f, text="Valores (só técnico edita):").grid(row=7, column=0, sticky=tk.W, pady=4)
        e_valores = ttk.Entry(f, width=40, state="readonly")
        e_valores.grid(row=7, column=1, sticky=tk.EW, pady=4, padx=5)

        if row:
            e_cliente.insert(0, row[1])
            e_colab.delete(0, tk.END)
            e_colab.insert(0, row[2])
            e_data.insert(0, row[3])
            e_hora.insert(0, row[4])
            e_obs.insert("1.0", row[5] or "")
            status_var.set(row[6])
            # Anotação e Valores somente leitura (preenchidos para exibição)
            e_anotacao.config(state="normal")
            e_anotacao.insert(0, row[7] if len(row) > 7 else "")
            e_anotacao.config(state="readonly")
            e_valores.config(state="normal")
            e_valores.insert(0, row[8] if len(row) > 8 else "")
            e_valores.config(state="readonly")

        def salvar():
            cliente = e_cliente.get().strip()
            colab = e_colab.get().strip()
            data = e_data.get().strip()
            hora = e_hora.get().strip()
            obs = e_obs.get("1.0", tk.END).strip()
            status = status_var.get().strip()
            anotacao = (row[7] if is_edicao and len(row) > 7 else "") or ""
            valores = (row[8] if is_edicao and len(row) > 8 else "") or ""
            if not cliente or not colab or not data or not hora or not status:
                messagebox.showwarning("Aviso", "Preencha Cliente, Colaborador, Data, Hora e Status.")
                return
            try:
                caminho = db.get_db_path()
                if is_edicao:
                    db.atualizar_agendamento(row[0], cliente, colab, data, hora, obs, status, anotacao, valores, caminho)
                    messagebox.showinfo("OK", "Agendamento atualizado. As máquinas dos técnicos podem atualizar a lista.")
                else:
                    db.inserir_agendamento(cliente, colab, data, hora, obs, status, "", "", caminho)
                    messagebox.showinfo("OK", "Agendamento incluído.")
                top.destroy()
                self.recarregar()
            except Exception as ex:
                messagebox.showerror("Erro", str(ex))

        ttk.Button(f, text="Salvar", command=salvar).grid(row=8, column=1, pady=15, sticky=tk.E)
        top.columnconfigure(1, weight=1)
        top.mainloop()

    def excluir(self):
        id_ = self.selecionado()
        if id_ is None:
            messagebox.showinfo("Aviso", "Selecione um agendamento para excluir.")
            return
        if not messagebox.askyesno("Confirmar", "Excluir este agendamento?"):
            return
        try:
            db.excluir_agendamento(id_)
            self.recarregar()
        except Exception as ex:
            messagebox.showerror("Erro", str(ex))

    def excluir_tecnico(self):
        if not self.on_excluir_tecnico:
            return
        if not messagebox.askyesno(
            "Excluir técnico",
            f"Excluir o técnico \"{self.nome_tecnico}\"? Todos os agendamentos dele serão removidos e a aba será fechada.",
        ):
            return
        try:
            caminho = db.get_db_path()
            db.excluir_tecnico(self.nome_tecnico, caminho)
            self.on_excluir_tecnico(self)
        except Exception as ex:
            messagebox.showerror("Erro", str(ex))

    def exportar_planilha(self):
        caminho = db.get_db_path()
        rows = db.listar_agendamentos(colaborador=self.nome_tecnico, caminho=caminho)
        if not rows:
            messagebox.showinfo("Exportar", "Não há agendamentos para exportar nesta aba.")
            return
        arquivo = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Planilha CSV", "*.csv"), ("Todos", "*.*")],
            initialfile=f"agenda_{self.nome_tecnico.replace(' ', '_')}.csv",
        )
        if not arquivo:
            return
        try:
            db.exportar_planilha(arquivo, rows)
            messagebox.showinfo("Exportar", f"Planilha salva em:\n{arquivo}")
        except Exception as ex:
            messagebox.showerror("Erro", str(ex))

    def exportar_pdf(self):
        caminho = db.get_db_path()
        rows = db.listar_agendamentos(colaborador=self.nome_tecnico, caminho=caminho)
        if not rows:
            messagebox.showinfo("Exportar", "Não há agendamentos para exportar nesta aba.")
            return
        arquivo = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf"), ("Todos", "*.*")],
            initialfile=f"agenda_{self.nome_tecnico.replace(' ', '_')}.pdf",
        )
        if not arquivo:
            return
        err = db.exportar_pdf(arquivo, rows, titulo=f"Agenda de Implantação - {self.nome_tecnico}")
        if err:
            messagebox.showerror("Exportar PDF", err)
        else:
            messagebox.showinfo("Exportar", f"PDF salvo em:\n{arquivo}")


def main():
    root = tk.Tk()
    root.title("Agenda de Implantação - Supervisor")
    root.minsize(800, 500)
    root.geometry("900x550")

    caminho = db.get_db_path()
    db.criar_banco_se_nao_existir(caminho)
    tecnicos = db.listar_tecnicos(caminho)
    if not tecnicos:
        tecnicos = ["Técnico 1"]
        db.adicionar_tecnico("Técnico 1", caminho)
    # Sempre permitir adicionar novo técnico via nova aba
    notebook = ttk.Notebook(root)
    notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    abas = {}

    def remover_aba(aba_frame):
        nome = aba_frame.nome_tecnico
        if nome in abas:
            notebook.forget(abas[nome])
            del abas[nome]

    def abrir_aba(nome):
        if nome not in abas:
            frame = AbaTecnico(notebook, nome, on_excluir_tecnico=remover_aba)
            notebook.add(frame, text=nome)
            abas[nome] = frame
        else:
            notebook.select(abas[nome])

    for t in tecnicos:
        abrir_aba(t)

    def nova_aba():
        nome = simpledialog.askstring("Nova aba", "Nome do técnico para nova planilha:")
        if nome and nome.strip():
            nome = nome.strip()
            caminho = db.get_db_path()
            db.adicionar_tecnico(nome, caminho)
            abrir_aba(nome)

    ttk.Button(root, text="➕ Nova aba (novo técnico)", command=nova_aba).pack(pady=5)
    ttk.Label(root, text="Banco: " + caminho, font=("Segoe UI", 8), foreground="gray").pack(pady=2)

    root.mainloop()


if __name__ == "__main__":
    main()
