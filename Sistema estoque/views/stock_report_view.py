import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from datetime import datetime, timedelta

class StockReportView(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill=tk.BOTH, expand=True)
        
        self.create_widgets()

    def create_widgets(self):
        # Título e botão voltar
        top_frame = tk.Frame(self)
        top_frame.pack(pady=10, fill=tk.X, padx=10)
        
        tk.Label(top_frame, text="Relatórios e Consultas de Estoque", font=("Arial", 18, "bold")).pack(side=tk.LEFT)
        tk.Button(top_frame, text="Voltar", command=lambda: self.master.show_main_interface(), 
                 bg="#6c757d", fg="white", font=("Arial", 10)).pack(side=tk.RIGHT)

        # Notebook (abas)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Aba 1: Estoque Atual
        self.tab_current = tk.Frame(self.notebook)
        self.notebook.add(self.tab_current, text="Estoque Atual")
        self.create_current_stock_tab()

        # Aba 2: Estoque Baixo
        self.tab_low = tk.Frame(self.notebook)
        self.notebook.add(self.tab_low, text="Estoque Baixo")
        self.create_low_stock_tab()

        # Aba 3: Histórico
        self.tab_history = tk.Frame(self.notebook)
        self.notebook.add(self.tab_history, text="Histórico")
        self.create_history_tab()

        # Aba 4: Vencimento
        self.tab_expiry = tk.Frame(self.notebook)
        self.notebook.add(self.tab_expiry, text="Próximos ao Vencimento")
        self.create_expiry_tab()

    def create_current_stock_tab(self):
        # Filtro
        filter_frame = tk.Frame(self.tab_current)
        filter_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(filter_frame, text="Filtrar por Código/Descrição:").pack(side=tk.LEFT, padx=5)
        self.entry_filter_current = tk.Entry(filter_frame, width=30)
        self.entry_filter_current.pack(side=tk.LEFT, padx=5)
        tk.Button(filter_frame, text="Buscar", command=self.load_current_stock).pack(side=tk.LEFT, padx=5)
        tk.Button(filter_frame, text="Limpar", command=lambda: [self.entry_filter_current.delete(0, tk.END), self.load_current_stock()]).pack(side=tk.LEFT, padx=5)
        tk.Button(filter_frame, text="Exportar para Excel", command=self.export_current_stock, bg="#28a745", fg="white").pack(side=tk.LEFT, padx=5)

        # Tabela
        columns = ("codigo", "descricao", "lote", "validade", "quantidade")
        self.tree_current = ttk.Treeview(self.tab_current, columns=columns, show="headings")
        self.tree_current.heading("codigo", text="Código")
        self.tree_current.heading("descricao", text="Descrição")
        self.tree_current.heading("lote", text="Lote")
        self.tree_current.heading("validade", text="Validade")
        self.tree_current.heading("quantidade", text="Quantidade")

        self.tree_current.column("codigo", width=80)
        self.tree_current.column("descricao", width=250)
        self.tree_current.column("lote", width=100)
        self.tree_current.column("validade", width=100)
        self.tree_current.column("quantidade", width=80)

        self.tree_current.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.load_current_stock()

    def load_current_stock(self):
        for item in self.tree_current.get_children():
            self.tree_current.delete(item)

        filter_text = self.entry_filter_current.get().strip()

        try:
            if filter_text:
                query = """
                    SELECT p.codigo, p.descricao, l.numero_lote, l.validade, l.quantidade_atual
                    FROM produtos p
                    JOIN lotes l ON p.id = l.produto_id
                    WHERE l.quantidade_atual > 0 
                    AND (p.codigo ILIKE %s OR p.descricao ILIKE %s)
                    ORDER BY p.codigo, l.validade
                """
                rows = Database.fetch_all(query, (f'%{filter_text}%', f'%{filter_text}%'))
            else:
                query = """
                    SELECT p.codigo, p.descricao, l.numero_lote, l.validade, l.quantidade_atual
                    FROM produtos p
                    JOIN lotes l ON p.id = l.produto_id
                    WHERE l.quantidade_atual > 0
                    ORDER BY p.codigo, l.validade
                """
                rows = Database.fetch_all(query)

            for row in rows:
                validade = row[3].strftime('%d/%m/%Y') if row[3] else "Indefinida"
                self.tree_current.insert("", tk.END, values=(row[0], row[1], row[2], validade, row[4]))

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar estoque: {e}")

    def create_low_stock_tab(self):
        # Botões
        btn_frame = tk.Frame(self.tab_low)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Atualizar", command=self.load_low_stock, bg="#ffc107").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Exportar para Excel", command=self.export_to_excel, bg="#28a745", fg="white").pack(side=tk.LEFT, padx=5)

        # Tabela
        columns = ("codigo", "descricao", "qtd_atual", "estoque_min", "diferenca")
        self.tree_low = ttk.Treeview(self.tab_low, columns=columns, show="headings")
        self.tree_low.heading("codigo", text="Código")
        self.tree_low.heading("descricao", text="Descrição")
        self.tree_low.heading("qtd_atual", text="Qtd Atual")
        self.tree_low.heading("estoque_min", text="Estoque Mínimo")
        self.tree_low.heading("diferenca", text="Diferença")

        self.tree_low.column("codigo", width=80)
        self.tree_low.column("descricao", width=300)
        self.tree_low.column("qtd_atual", width=100)
        self.tree_low.column("estoque_min", width=120)
        self.tree_low.column("diferenca", width=100)

        self.tree_low.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Configurar tag para destaque vermelho
        self.tree_low.tag_configure('low', background='#ffcccc')

        self.load_low_stock()

    def load_low_stock(self):
        for item in self.tree_low.get_children():
            self.tree_low.delete(item)

        try:
            query = """
                SELECT p.codigo, p.descricao, 
                       COALESCE(SUM(l.quantidade_atual), 0) as qtd_total,
                       p.estoque_minimo
                FROM produtos p
                LEFT JOIN lotes l ON p.id = l.produto_id
                WHERE p.estoque_minimo > 0
                GROUP BY p.id, p.codigo, p.descricao, p.estoque_minimo
                HAVING COALESCE(SUM(l.quantidade_atual), 0) < p.estoque_minimo
                ORDER BY (p.estoque_minimo - COALESCE(SUM(l.quantidade_atual), 0)) DESC
            """
            rows = Database.fetch_all(query)

            for row in rows:
                diferenca = row[2] - row[3]
                self.tree_low.insert("", tk.END, values=(row[0], row[1], row[2], row[3], diferenca), tags=('low',))

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar estoque baixo: {e}")

    def create_history_tab(self):
        # Filtros
        filter_frame = tk.Frame(self.tab_history)
        filter_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(filter_frame, text="Tipo:").pack(side=tk.LEFT, padx=5)
        self.combo_type = ttk.Combobox(filter_frame, values=["TODOS", "ENTRADA", "SAIDA", "AJUSTE"], state="readonly", width=12)
        self.combo_type.pack(side=tk.LEFT, padx=5)
        self.combo_type.current(0)

        tk.Button(filter_frame, text="Buscar", command=self.load_history).pack(side=tk.LEFT, padx=5)
        tk.Button(filter_frame, text="Exportar para Excel", command=self.export_history, bg="#28a745", fg="white").pack(side=tk.LEFT, padx=5)

        # Tabela
        columns = ("data", "tipo", "produto", "lote", "quantidade", "usuario")
        self.tree_history = ttk.Treeview(self.tab_history, columns=columns, show="headings")
        self.tree_history.heading("data", text="Data")
        self.tree_history.heading("tipo", text="Tipo")
        self.tree_history.heading("produto", text="Produto")
        self.tree_history.heading("lote", text="Lote")
        self.tree_history.heading("quantidade", text="Quantidade")
        self.tree_history.heading("usuario", text="Usuário")

        self.tree_history.column("data", width=120)
        self.tree_history.column("tipo", width=80)
        self.tree_history.column("produto", width=200)
        self.tree_history.column("lote", width=100)
        self.tree_history.column("quantidade", width=80)
        self.tree_history.column("usuario", width=120)

        self.tree_history.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.load_history()

    def load_history(self):
        for item in self.tree_history.get_children():
            self.tree_history.delete(item)

        tipo_filter = self.combo_type.get()

        try:
            if tipo_filter == "TODOS":
                query = """
                    SELECT m.data, m.tipo, p.descricao, l.numero_lote, im.quantidade, u.nome
                    FROM movimentacoes m
                    JOIN itens_movimentacao im ON m.id = im.movimentacao_id
                    JOIN lotes l ON im.lote_id = l.id
                    JOIN produtos p ON l.produto_id = p.id
                    LEFT JOIN usuarios u ON m.usuario_id = u.id
                    ORDER BY m.data DESC
                    LIMIT 100
                """
                rows = Database.fetch_all(query)
            else:
                query = """
                    SELECT m.data, m.tipo, p.descricao, l.numero_lote, im.quantidade, u.nome
                    FROM movimentacoes m
                    JOIN itens_movimentacao im ON m.id = im.movimentacao_id
                    JOIN lotes l ON im.lote_id = l.id
                    JOIN produtos p ON l.produto_id = p.id
                    LEFT JOIN usuarios u ON m.usuario_id = u.id
                    WHERE m.tipo = %s
                    ORDER BY m.data DESC
                    LIMIT 100
                """
                rows = Database.fetch_all(query, (tipo_filter,))

            for row in rows:
                data = row[0].strftime('%d/%m/%Y %H:%M') if row[0] else ""
                usuario = row[5] if row[5] else "Sistema"
                self.tree_history.insert("", tk.END, values=(data, row[1], row[2], row[3], row[4], usuario))

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar histórico: {e}")

    def create_expiry_tab(self):
        # Filtro de dias
        filter_frame = tk.Frame(self.tab_expiry)
        filter_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(filter_frame, text="Vencimento em:").pack(side=tk.LEFT, padx=5)
        self.combo_days = ttk.Combobox(filter_frame, values=["30 dias", "60 dias", "90 dias"], state="readonly", width=12)
        self.combo_days.pack(side=tk.LEFT, padx=5)
        self.combo_days.current(0)

        tk.Button(filter_frame, text="Buscar", command=self.load_expiry).pack(side=tk.LEFT, padx=5)
        tk.Button(filter_frame, text="Exportar para Excel", command=self.export_expiry, bg="#28a745", fg="white").pack(side=tk.LEFT, padx=5)

        # Tabela
        columns = ("codigo", "descricao", "lote", "validade", "quantidade", "dias")
        self.tree_expiry = ttk.Treeview(self.tab_expiry, columns=columns, show="headings")
        self.tree_expiry.heading("codigo", text="Código")
        self.tree_expiry.heading("descricao", text="Descrição")
        self.tree_expiry.heading("lote", text="Lote")
        self.tree_expiry.heading("validade", text="Validade")
        self.tree_expiry.heading("quantidade", text="Quantidade")
        self.tree_expiry.heading("dias", text="Dias p/ Vencer")

        self.tree_expiry.column("codigo", width=80)
        self.tree_expiry.column("descricao", width=200)
        self.tree_expiry.column("lote", width=100)
        self.tree_expiry.column("validade", width=100)
        self.tree_expiry.column("quantidade", width=80)
        self.tree_expiry.column("dias", width=100)

        self.tree_expiry.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Tags para cores
        self.tree_expiry.tag_configure('expired', background='#ffcccc')
        self.tree_expiry.tag_configure('warning', background='#fff3cd')

        self.load_expiry()

    def load_expiry(self):
        for item in self.tree_expiry.get_children():
            self.tree_expiry.delete(item)

        days_text = self.combo_days.get()
        days = int(days_text.split()[0])
        limit_date = datetime.now().date() + timedelta(days=days)

        try:
            query = """
                SELECT p.codigo, p.descricao, l.numero_lote, l.validade, l.quantidade_atual
                FROM produtos p
                JOIN lotes l ON p.id = l.produto_id
                WHERE l.validade IS NOT NULL 
                AND l.validade <= %s
                AND l.quantidade_atual > 0
                ORDER BY l.validade ASC
            """
            rows = Database.fetch_all(query, (limit_date,))

            today = datetime.now().date()

            for row in rows:
                validade = row[3]
                validade_str = validade.strftime('%d/%m/%Y')
                days_to_expire = (validade - today).days

                tag = ''
                if days_to_expire < 0:
                    tag = 'expired'
                    days_str = f"VENCIDO ({abs(days_to_expire)} dias)"
                elif days_to_expire <= 30:
                    tag = 'warning'
                    days_str = str(days_to_expire)
                else:
                    days_str = str(days_to_expire)

                self.tree_expiry.insert("", tk.END, values=(row[0], row[1], row[2], validade_str, row[4], days_str), tags=(tag,))

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar produtos próximos ao vencimento: {e}")

    def export_current_stock(self):
        """Exporta os dados de estoque atual para CSV (compatível com Excel)"""
        try:
            from tkinter import filedialog
            import csv
            from datetime import datetime
            
            # Verificar se há dados
            if not self.tree_current.get_children():
                messagebox.showwarning("Aviso", "Não há dados para exportar.")
                return
            
            # Solicitar local para salvar
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=f"estoque_atual_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            
            if not filename:
                return
            
            # Escrever dados no CSV
            with open(filename, 'w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file, delimiter=';')
                
                # Cabeçalhos
                writer.writerow(['Código', 'Descrição', 'Lote', 'Validade', 'Quantidade'])
                
                # Dados
                for item in self.tree_current.get_children():
                    values = self.tree_current.item(item)['values']
                    writer.writerow(values)
            
            messagebox.showinfo("Sucesso", f"Dados exportados com sucesso para:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar dados: {e}")

    def export_to_excel(self):
        """Exporta os dados de estoque baixo para CSV (compatível com Excel)"""
        try:
            from tkinter import filedialog
            import csv
            from datetime import datetime
            
            # Verificar se há dados
            if not self.tree_low.get_children():
                messagebox.showwarning("Aviso", "Não há dados para exportar.")
                return
            
            # Solicitar local para salvar
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=f"estoque_baixo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            
            if not filename:
                return
            
            # Escrever dados no CSV
            with open(filename, 'w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file, delimiter=';')
                
                # Cabeçalhos
                writer.writerow(['Código', 'Descrição', 'Qtd Atual', 'Estoque Mínimo', 'Diferença'])
                
                # Dados
                for item in self.tree_low.get_children():
                    values = self.tree_low.item(item)['values']
                    writer.writerow(values)
            
            messagebox.showinfo("Sucesso", f"Dados exportados com sucesso para:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar dados: {e}")

    def export_history(self):
        """Exporta os dados de histórico de movimentações para CSV (compatível com Excel)"""
        try:
            from tkinter import filedialog
            import csv
            from datetime import datetime
            
            # Verificar se há dados
            if not self.tree_history.get_children():
                messagebox.showwarning("Aviso", "Não há dados para exportar.")
                return
            
            # Solicitar local para salvar
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=f"historico_movimentacoes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            
            if not filename:
                return
            
            # Escrever dados no CSV
            with open(filename, 'w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file, delimiter=';')
                
                # Cabeçalhos
                writer.writerow(['Data', 'Tipo', 'Produto', 'Lote', 'Quantidade', 'Usuário'])
                
                # Dados
                for item in self.tree_history.get_children():
                    values = self.tree_history.item(item)['values']
                    writer.writerow(values)
            
            messagebox.showinfo("Sucesso", f"Dados exportados com sucesso para:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar dados: {e}")

    def export_expiry(self):
        """Exporta os dados de produtos próximos ao vencimento para CSV (compatível com Excel)"""
        try:
            from tkinter import filedialog
            import csv
            from datetime import datetime
            
            # Verificar se há dados
            if not self.tree_expiry.get_children():
                messagebox.showwarning("Aviso", "Não há dados para exportar.")
                return
            
            # Solicitar local para salvar
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=f"produtos_vencimento_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            
            if not filename:
                return
            
            # Escrever dados no CSV
            with open(filename, 'w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file, delimiter=';')
                
                # Cabeçalhos
                writer.writerow(['Código', 'Descrição', 'Lote', 'Validade', 'Quantidade', 'Dias p/ Vencer'])
                
                # Dados
                for item in self.tree_expiry.get_children():
                    values = self.tree_expiry.item(item)['values']
                    writer.writerow(values)
            
            messagebox.showinfo("Sucesso", f"Dados exportados com sucesso para:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar dados: {e}")

