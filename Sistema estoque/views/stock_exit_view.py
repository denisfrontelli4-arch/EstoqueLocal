import tkinter as tk
from tkinter import ttk, messagebox
from database import Database

class StockExitView(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill=tk.BOTH, expand=True)
        
        self.exit_items = [] # Lista de itens a serem removidos
        self.create_widgets()

    def create_widgets(self):
        # Título
        tk.Label(self, text="Saída de Estoque", font=("Arial", 18, "bold")).pack(pady=10)

        # Área de Seleção de Produto
        selection_frame = tk.LabelFrame(self, text="Selecionar Produto e Lote", padx=10, pady=10)
        selection_frame.pack(fill=tk.X, padx=10)

        tk.Label(selection_frame, text="Cód. Produto:").grid(row=0, column=0, sticky=tk.W)
        self.entry_code = tk.Entry(selection_frame, width=15)
        self.entry_code.grid(row=0, column=1, padx=5)
        self.entry_code.bind("<FocusOut>", self.search_product_lots)

        self.lbl_desc = tk.Label(selection_frame, text="---", fg="gray", width=30, anchor="w")
        self.lbl_desc.grid(row=0, column=2, padx=5)

        tk.Label(selection_frame, text="Lote Disponível:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.combo_lots = ttk.Combobox(selection_frame, width=40, state="readonly")
        self.combo_lots.grid(row=1, column=1, columnspan=2, padx=5, pady=5)

        tk.Label(selection_frame, text="Qtd Saída:").grid(row=2, column=0, sticky=tk.W)
        self.entry_qtd = tk.Entry(selection_frame, width=10)
        self.entry_qtd.grid(row=2, column=1, padx=5, sticky=tk.W)

        tk.Button(selection_frame, text="Adicionar à Lista", command=self.add_item, bg="#007bff", fg="white").grid(row=2, column=2, padx=10, sticky=tk.E)

        # Lista de Itens de Saída
        list_frame = tk.LabelFrame(self, text="Itens para Saída", padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        columns = ("codigo", "descricao", "lote", "qtd")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        self.tree.heading("codigo", text="Código")
        self.tree.heading("descricao", text="Descrição")
        self.tree.heading("lote", text="Lote")
        self.tree.heading("qtd", text="Qtd")
        
        self.tree.column("codigo", width=80)
        self.tree.column("descricao", width=300)
        self.tree.column("lote", width=100)
        self.tree.column("qtd", width=50)

        self.tree.pack(fill=tk.BOTH, expand=True)

        tk.Button(list_frame, text="Remover Item Selecionado", command=self.remove_item, bg="#dc3545", fg="white").pack(pady=5)

        # Botões Finais
        btn_final_frame = tk.Frame(self)
        btn_final_frame.pack(pady=10)
        
        tk.Button(btn_final_frame, text="Confirmar Saída", command=self.save_exit, bg="#28a745", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_final_frame, text="Voltar", command=lambda: self.master.show_main_interface(), bg="#6c757d", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)

    def search_product_lots(self, event=None):
        code = self.entry_code.get().strip()
        if not code:
            return

        try:
            # Buscar produto e lotes com saldo
            query = """
                SELECT p.id, p.descricao, l.id, l.numero_lote, l.quantidade_atual, l.validade
                FROM produtos p
                JOIN lotes l ON p.id = l.produto_id
                WHERE p.codigo = %s AND l.quantidade_atual > 0
                ORDER BY l.validade ASC
            """
            rows = Database.fetch_all(query, (code,))
            
            if rows:
                self.lbl_desc.config(text=rows[0][1], fg="black")
                
                # Preencher combobox
                lot_values = []
                self.lot_map = {} # Mapear string do combo para ID do lote e Qtd Max
                
                for row in rows:
                    validade = row[5].strftime('%d/%m/%Y') if row[5] else "Indef."
                    lot_str = f"Lote: {row[3]} | Qtd: {row[4]} | Val: {validade}"
                    lot_values.append(lot_str)
                    self.lot_map[lot_str] = {
                        'lote_id': row[2],
                        'numero_lote': row[3],
                        'qtd_max': row[4],
                        'prod_id': row[0],
                        'descricao': row[1]
                    }
                
                self.combo_lots['values'] = lot_values
                if lot_values:
                    self.combo_lots.current(0)
            else:
                # Verificar se produto existe mas sem lote
                prod = Database.fetch_one("SELECT descricao FROM produtos WHERE codigo = %s", (code,))
                if prod:
                    self.lbl_desc.config(text=prod[0], fg="black")
                    self.combo_lots['values'] = ["Sem lotes com saldo"]
                    self.combo_lots.current(0)
                else:
                    self.lbl_desc.config(text="Produto não encontrado", fg="red")
                    self.combo_lots['values'] = []
                    self.combo_lots.set('')

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao buscar lotes: {e}")

    def add_item(self):
        selected_lot_str = self.combo_lots.get()
        if not selected_lot_str or selected_lot_str == "Sem lotes com saldo":
            messagebox.showwarning("Aviso", "Selecione um lote válido.")
            return

        qtd_str = self.entry_qtd.get().strip()
        if not qtd_str:
            messagebox.showwarning("Aviso", "Informe a quantidade.")
            return

        try:
            qtd = int(qtd_str)
            if qtd <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Quantidade inválida.")
            return

        lot_data = self.lot_map[selected_lot_str]
        
        if qtd > lot_data['qtd_max']:
            messagebox.showerror("Erro", f"Quantidade indisponível no lote. Máximo: {lot_data['qtd_max']}")
            return

        # Adicionar à lista
        self.exit_items.append({
            'lote_id': lot_data['lote_id'],
            'codigo': self.entry_code.get(),
            'descricao': lot_data['descricao'],
            'numero_lote': lot_data['numero_lote'],
            'qtd': qtd
        })

        self.refresh_tree()
        
        # Limpar campos
        self.entry_code.delete(0, tk.END)
        self.entry_qtd.delete(0, tk.END)
        self.lbl_desc.config(text="---")
        self.combo_lots.set('')
        self.entry_code.focus()

    def refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for item in self.exit_items:
            self.tree.insert("", tk.END, values=(item['codigo'], item['descricao'], item['numero_lote'], item['qtd']))

    def remove_item(self):
        selected = self.tree.selection()
        if not selected:
            return
        
        index = self.tree.index(selected[0])
        del self.exit_items[index]
        self.refresh_tree()

    def save_exit(self):
        if not self.exit_items:
            messagebox.showwarning("Aviso", "Nenhum item para saída.")
            return

        try:
            conn = Database.get_connection()
            cursor = conn.cursor()

            # 1. Criar Movimentação
            cursor.execute(
                "INSERT INTO movimentacoes (tipo, usuario_id) VALUES (%s, %s) RETURNING id",
                ('SAIDA', self.master.current_user['id'])
            )
            mov_id = cursor.fetchone()[0]

            for item in self.exit_items:
                # 2. Atualizar Lote (Verificar saldo novamente para garantir concorrência básica)
                cursor.execute("SELECT quantidade_atual FROM lotes WHERE id = %s FOR UPDATE", (item['lote_id'],))
                current_qtd = cursor.fetchone()[0]
                
                if current_qtd < item['qtd']:
                    raise Exception(f"Saldo insuficiente para o lote {item['numero_lote']} durante o processamento.")

                cursor.execute(
                    "UPDATE lotes SET quantidade_atual = quantidade_atual - %s WHERE id = %s",
                    (item['qtd'], item['lote_id'])
                )

                # 3. Item da Movimentação
                cursor.execute(
                    "INSERT INTO itens_movimentacao (movimentacao_id, lote_id, quantidade) VALUES (%s, %s, %s)",
                    (mov_id, item['lote_id'], item['qtd'])
                )

            conn.commit()
            cursor.close()
            Database.return_connection(conn)
            
            messagebox.showinfo("Sucesso", "Saída de estoque realizada com sucesso!")
            self.exit_items = []
            self.refresh_tree()

        except Exception as e:
            if conn:
                conn.rollback()
                Database.return_connection(conn)
            messagebox.showerror("Erro", f"Erro ao salvar saída: {e}")
