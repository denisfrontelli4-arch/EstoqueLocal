import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from database import Database

class StockAdjustmentView(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill=tk.BOTH, expand=True)
        
        self.selected_lot = None
        self.create_widgets()

    def create_widgets(self):
        # Título
        tk.Label(self, text="Ajuste de Estoque (Inventário)", font=("Arial", 18, "bold")).pack(pady=10)

        # Área de Seleção de Produto
        selection_frame = tk.LabelFrame(self, text="Selecionar Produto e Lote", padx=10, pady=10)
        selection_frame.pack(fill=tk.X, padx=10)

        tk.Label(selection_frame, text="Cód. Produto:").grid(row=0, column=0, sticky=tk.W)
        self.entry_code = tk.Entry(selection_frame, width=15)
        self.entry_code.grid(row=0, column=1, padx=5)
        self.entry_code.bind("<FocusOut>", self.search_product_lots)

        self.lbl_desc = tk.Label(selection_frame, text="---", fg="gray", width=30, anchor="w")
        self.lbl_desc.grid(row=0, column=2, padx=5)

        tk.Label(selection_frame, text="Lote:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.combo_lots = ttk.Combobox(selection_frame, width=40, state="readonly")
        self.combo_lots.grid(row=1, column=1, columnspan=2, padx=5, pady=5)
        self.combo_lots.bind("<<ComboboxSelected>>", self.on_lot_selected)

        # Área de Ajuste
        adjustment_frame = tk.LabelFrame(self, text="Dados do Ajuste", padx=10, pady=10)
        adjustment_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        tk.Label(adjustment_frame, text="Quantidade Atual:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.lbl_current_qty = tk.Label(adjustment_frame, text="0", font=("Arial", 12), fg="blue")
        self.lbl_current_qty.grid(row=0, column=1, sticky=tk.W, pady=5)

        tk.Label(adjustment_frame, text="Nova Quantidade:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_new_qty = tk.Entry(adjustment_frame, width=15, font=("Arial", 12))
        self.entry_new_qty.grid(row=1, column=1, sticky=tk.W, pady=5)

        tk.Label(adjustment_frame, text="Diferença:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.lbl_diff = tk.Label(adjustment_frame, text="0", font=("Arial", 12, "bold"), fg="gray")
        self.lbl_diff.grid(row=2, column=1, sticky=tk.W, pady=5)

        self.entry_new_qty.bind("<KeyRelease>", self.calculate_difference)

        tk.Label(adjustment_frame, text="Motivo do Ajuste:", font=("Arial", 10, "bold")).grid(row=3, column=0, sticky=tk.NW, pady=5)
        self.txt_reason = scrolledtext.ScrolledText(adjustment_frame, width=40, height=4)
        self.txt_reason.grid(row=3, column=1, columnspan=2, pady=5, sticky=tk.W)

        # Botões Finais
        btn_final_frame = tk.Frame(self)
        btn_final_frame.pack(pady=10)
        
        tk.Button(btn_final_frame, text="Confirmar Ajuste", command=self.save_adjustment, bg="#ffc107", fg="black", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_final_frame, text="Voltar", command=lambda: self.master.show_main_interface(), bg="#6c757d", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)

    def search_product_lots(self, event=None):
        code = self.entry_code.get().strip()
        if not code:
            return

        try:
            # Buscar produto e todos os lotes (mesmo com saldo 0)
            query = """
                SELECT p.id, p.descricao, l.id, l.numero_lote, l.quantidade_atual, l.validade
                FROM produtos p
                JOIN lotes l ON p.id = l.produto_id
                WHERE p.codigo = %s
                ORDER BY l.validade ASC
            """
            rows = Database.fetch_all(query, (code,))
            
            if rows:
                self.lbl_desc.config(text=rows[0][1], fg="black")
                
                # Preencher combobox
                lot_values = []
                self.lot_map = {}
                
                for row in rows:
                    validade = row[5].strftime('%d/%m/%Y') if row[5] else "Indef."
                    lot_str = f"Lote: {row[3]} | Qtd: {row[4]} | Val: {validade}"
                    lot_values.append(lot_str)
                    self.lot_map[lot_str] = {
                        'lote_id': row[2],
                        'numero_lote': row[3],
                        'qtd_atual': row[4],
                        'prod_id': row[0],
                        'descricao': row[1]
                    }
                
                self.combo_lots['values'] = lot_values
                if lot_values:
                    self.combo_lots.current(0)
                    self.on_lot_selected()
            else:
                # Verificar se produto existe mas sem lote
                prod = Database.fetch_one("SELECT descricao FROM produtos WHERE codigo = %s", (code,))
                if prod:
                    self.lbl_desc.config(text=prod[0], fg="black")
                    self.combo_lots['values'] = ["Produto sem lotes cadastrados"]
                    self.combo_lots.current(0)
                else:
                    self.lbl_desc.config(text="Produto não encontrado", fg="red")
                    self.combo_lots['values'] = []
                    self.combo_lots.set('')

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao buscar lotes: {e}")

    def on_lot_selected(self, event=None):
        selected_lot_str = self.combo_lots.get()
        if not selected_lot_str or selected_lot_str == "Produto sem lotes cadastrados":
            self.selected_lot = None
            self.lbl_current_qty.config(text="0")
            return

        self.selected_lot = self.lot_map[selected_lot_str]
        self.lbl_current_qty.config(text=str(self.selected_lot['qtd_atual']))
        self.entry_new_qty.delete(0, tk.END)
        self.entry_new_qty.insert(0, str(self.selected_lot['qtd_atual']))
        self.calculate_difference()

    def calculate_difference(self, event=None):
        if not self.selected_lot:
            return

        try:
            new_qty = int(self.entry_new_qty.get())
            diff = new_qty - self.selected_lot['qtd_atual']
            
            if diff > 0:
                self.lbl_diff.config(text=f"+{diff}", fg="green")
            elif diff < 0:
                self.lbl_diff.config(text=str(diff), fg="red")
            else:
                self.lbl_diff.config(text="0", fg="gray")
        except ValueError:
            self.lbl_diff.config(text="Inválido", fg="orange")

    def save_adjustment(self):
        if not self.selected_lot:
            messagebox.showwarning("Aviso", "Selecione um lote válido.")
            return

        try:
            new_qty = int(self.entry_new_qty.get())
            if new_qty < 0:
                raise ValueError("Quantidade não pode ser negativa")
        except ValueError as e:
            messagebox.showerror("Erro", f"Quantidade inválida: {e}")
            return

        diff = new_qty - self.selected_lot['qtd_atual']
        
        if diff == 0:
            messagebox.showinfo("Info", "Nenhum ajuste necessário (quantidade igual).")
            return

        reason = self.txt_reason.get("1.0", tk.END).strip()
        if not reason:
            messagebox.showwarning("Aviso", "Informe o motivo do ajuste.")
            return

        # Confirmar com o usuário
        msg = f"Confirmar ajuste?\n\nLote: {self.selected_lot['numero_lote']}\n"
        msg += f"Quantidade Atual: {self.selected_lot['qtd_atual']}\n"
        msg += f"Nova Quantidade: {new_qty}\n"
        msg += f"Diferença: {diff:+d}\n\n"
        msg += f"Motivo: {reason}"
        
        if not messagebox.askyesno("Confirmar Ajuste", msg):
            return

        try:
            conn = Database.get_connection()
            cursor = conn.cursor()

            # 1. Criar Movimentação (tipo AJUSTE)
            cursor.execute(
                "INSERT INTO movimentacoes (tipo, usuario_id, nota_fiscal) VALUES (%s, %s, %s) RETURNING id",
                ('AJUSTE', self.master.current_user['id'], reason)
            )
            mov_id = cursor.fetchone()[0]

            # 2. Atualizar Lote
            cursor.execute(
                "UPDATE lotes SET quantidade_atual = %s WHERE id = %s",
                (new_qty, self.selected_lot['lote_id'])
            )

            # 3. Item da Movimentação (quantidade = diferença)
            cursor.execute(
                "INSERT INTO itens_movimentacao (movimentacao_id, lote_id, quantidade) VALUES (%s, %s, %s)",
                (mov_id, self.selected_lot['lote_id'], diff)
            )

            conn.commit()
            cursor.close()
            Database.return_connection(conn)
            
            messagebox.showinfo("Sucesso", "Ajuste de estoque realizado com sucesso!")
            
            # Limpar campos
            self.entry_code.delete(0, tk.END)
            self.entry_new_qty.delete(0, tk.END)
            self.txt_reason.delete("1.0", tk.END)
            self.lbl_desc.config(text="---")
            self.lbl_current_qty.config(text="0")
            self.lbl_diff.config(text="0", fg="gray")
            self.combo_lots.set('')
            self.selected_lot = None

        except Exception as e:
            if conn:
                conn.rollback()
                Database.return_connection(conn)
            messagebox.showerror("Erro", f"Erro ao salvar ajuste: {e}")
