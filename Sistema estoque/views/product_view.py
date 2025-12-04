import tkinter as tk
from tkinter import ttk, messagebox
from database import Database

class ProductView(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill=tk.BOTH, expand=True)
        
        self.create_widgets()
        self.load_products()

    def create_widgets(self):
        # Título
        tk.Label(self, text="Cadastro de Produtos", font=("Arial", 18, "bold")).pack(pady=10)

        # Frame de Formulário
        form_frame = tk.Frame(self)
        form_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(form_frame, text="Código:").grid(row=0, column=0, padx=5, sticky=tk.W)
        self.entry_code = tk.Entry(form_frame)
        self.entry_code.grid(row=0, column=1, padx=5, sticky=tk.W)

        tk.Label(form_frame, text="Descrição:").grid(row=1, column=0, padx=5, sticky=tk.W)
        self.entry_desc = tk.Entry(form_frame, width=50)
        self.entry_desc.grid(row=1, column=1, padx=5, sticky=tk.W)

        tk.Label(form_frame, text="Estoque Mínimo:").grid(row=2, column=0, padx=5, sticky=tk.W)
        self.entry_min_stock = tk.Entry(form_frame, width=15)
        self.entry_min_stock.grid(row=2, column=1, padx=5, sticky=tk.W)
        self.entry_min_stock.insert(0, "0")
        
        # ID oculto para edição
        self.current_id = None

        # Botões
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Salvar", command=self.save_product, bg="#28a745", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Limpar", command=self.clear_form).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Excluir", command=self.delete_product, bg="#dc3545", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Voltar", command=lambda: self.master.show_main_interface(), bg="#6c757d", fg="white").pack(side=tk.LEFT, padx=5)

        # Lista de Produtos (Treeview)
        columns = ("id", "codigo", "descricao", "estoque_min")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("codigo", text="Código")
        self.tree.heading("descricao", text="Descrição")
        self.tree.heading("estoque_min", text="Estoque Mín.")
        
        self.tree.column("id", width=50)
        self.tree.column("codigo", width=100)
        self.tree.column("descricao", width=350)
        self.tree.column("estoque_min", width=100)

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def load_products(self):
        # Limpar tabela
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            rows = Database.fetch_all("SELECT id, codigo, descricao, estoque_minimo FROM produtos ORDER BY id")
            if rows:
                for row in rows:
                    self.tree.insert("", tk.END, values=row)
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar produtos: {e}")

    def save_product(self):
        code = self.entry_code.get().strip()
        desc = self.entry_desc.get().strip()
        min_stock_str = self.entry_min_stock.get().strip()

        if not code or not desc:
            messagebox.showwarning("Aviso", "Preencha código e descrição.")
            return

        try:
            min_stock = int(min_stock_str) if min_stock_str else 0
        except ValueError:
            messagebox.showerror("Erro", "Estoque mínimo deve ser um número.")
            return

        try:
            if self.current_id:
                # Atualizar
                query = "UPDATE produtos SET codigo = %s, descricao = %s, estoque_minimo = %s WHERE id = %s"
                Database.execute_query(query, (code, desc, min_stock, self.current_id))
                messagebox.showinfo("Sucesso", "Produto atualizado!")
            else:
                # Inserir
                query = "INSERT INTO produtos (codigo, descricao, estoque_minimo) VALUES (%s, %s, %s)"
                Database.execute_query(query, (code, desc, min_stock))
                messagebox.showinfo("Sucesso", "Produto cadastrado!")
            
            self.clear_form()
            self.load_products()
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar produto: {e}")

    def delete_product(self):
        if not self.current_id:
            messagebox.showwarning("Aviso", "Selecione um produto para excluir.")
            return

        if messagebox.askyesno("Confirmar", "Deseja realmente excluir este produto?"):
            try:
                Database.execute_query("DELETE FROM produtos WHERE id = %s", (self.current_id,))
                messagebox.showinfo("Sucesso", "Produto excluído!")
                self.clear_form()
                self.load_products()
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao excluir produto: {e}")

    def on_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            item = self.tree.item(selected_item)
            values = item['values']
            
            self.current_id = values[0]
            
            # Buscar dados completos do produto
            try:
                product = Database.fetch_one("SELECT codigo, descricao, estoque_minimo FROM produtos WHERE id = %s", (self.current_id,))
                if product:
                    self.entry_code.delete(0, tk.END)
                    self.entry_code.insert(0, product[0])
                    self.entry_desc.delete(0, tk.END)
                    self.entry_desc.insert(0, product[1])
                    self.entry_min_stock.delete(0, tk.END)
                    self.entry_min_stock.insert(0, str(product[2] if product[2] else 0))
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao carregar produto: {e}")

    def clear_form(self):
        self.current_id = None
        self.entry_code.delete(0, tk.END)
        self.entry_desc.delete(0, tk.END)
        self.entry_min_stock.delete(0, tk.END)
        self.entry_min_stock.insert(0, "0")
        self.tree.selection_remove(self.tree.selection())
