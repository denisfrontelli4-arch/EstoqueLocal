import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from database import Database
import xml.etree.ElementTree as ET
from datetime import datetime

class StockEntryView(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill=tk.BOTH, expand=True)
        
        self.items = [] # Lista de dicionários para armazenar os itens temporariamente
        self.create_widgets()

    def create_widgets(self):
        # Título
        tk.Label(self, text="Entrada de Nota Fiscal (XML)", font=("Arial", 18, "bold")).pack(pady=10)

        # Cabeçalho da Nota
        header_frame = tk.LabelFrame(self, text="Dados da Nota", padx=10, pady=10)
        header_frame.pack(fill=tk.X, padx=10)

        tk.Label(header_frame, text="Nº Nota:").grid(row=0, column=0, sticky=tk.W)
        self.entry_nfe = tk.Entry(header_frame)
        self.entry_nfe.grid(row=0, column=1, padx=5, sticky=tk.W)

        tk.Label(header_frame, text="Fornecedor:").grid(row=0, column=2, sticky=tk.W)
        self.entry_supplier = tk.Entry(header_frame, width=40)
        self.entry_supplier.grid(row=0, column=3, padx=5, sticky=tk.W)

        tk.Button(header_frame, text="Carregar XML", command=self.load_xml, bg="#17a2b8", fg="white").grid(row=0, column=4, padx=10)

        # Área de Inserção Manual
        manual_frame = tk.LabelFrame(self, text="Adicionar Item Manualmente", padx=10, pady=10)
        manual_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(manual_frame, text="Cód. Produto:").grid(row=0, column=0, sticky=tk.W)
        self.manual_code = tk.Entry(manual_frame, width=15)
        self.manual_code.grid(row=0, column=1, padx=5)
        self.manual_code.bind("<FocusOut>", self.search_product_desc)

        self.lbl_manual_desc = tk.Label(manual_frame, text="---", fg="gray")
        self.lbl_manual_desc.grid(row=0, column=2, padx=5)

        tk.Label(manual_frame, text="Qtd:").grid(row=0, column=3, sticky=tk.W)
        self.manual_qtd = tk.Entry(manual_frame, width=10)
        self.manual_qtd.grid(row=0, column=4, padx=5)

        tk.Label(manual_frame, text="Lote:").grid(row=0, column=5, sticky=tk.W)
        self.manual_lote = tk.Entry(manual_frame, width=15)
        self.manual_lote.grid(row=0, column=6, padx=5)

        tk.Label(manual_frame, text="Validade:").grid(row=0, column=7, sticky=tk.W)
        self.manual_validade = tk.Entry(manual_frame, width=15)
        self.manual_validade.grid(row=0, column=8, padx=5)

        tk.Button(manual_frame, text="Adicionar", command=self.add_manual_item, bg="#007bff", fg="white").grid(row=0, column=9, padx=10)

        # Lista de Itens
        list_frame = tk.LabelFrame(self, text="Itens da Nota / Entrada", padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        columns = ("codigo", "descricao", "qtd", "lote", "validade")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        self.tree.heading("codigo", text="Código")
        self.tree.heading("descricao", text="Descrição")
        self.tree.heading("qtd", text="Qtd")
        self.tree.heading("lote", text="Lote")
        self.tree.heading("validade", text="Validade")
        
        self.tree.column("codigo", width=80)
        self.tree.column("descricao", width=300)
        self.tree.column("qtd", width=50)
        self.tree.column("lote", width=100)
        self.tree.column("validade", width=100)

        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select_item)

        # Área de Edição do Item Selecionado
        edit_frame = tk.LabelFrame(self, text="Editar Item Selecionado (Lote/Validade)", padx=10, pady=10)
        edit_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(edit_frame, text="Lote:").pack(side=tk.LEFT)
        self.entry_lote = tk.Entry(edit_frame, width=15)
        self.entry_lote.pack(side=tk.LEFT, padx=5)

        tk.Label(edit_frame, text="Validade (AAAA-MM-DD):").pack(side=tk.LEFT)
        self.entry_validade = tk.Entry(edit_frame, width=15)
        self.entry_validade.pack(side=tk.LEFT, padx=5)

        tk.Button(edit_frame, text="Atualizar Item", command=self.update_item).pack(side=tk.LEFT, padx=10)
        tk.Button(edit_frame, text="Remover Item", command=self.remove_item, bg="#dc3545", fg="white").pack(side=tk.LEFT, padx=10)

        # Botões Finais
        btn_final_frame = tk.Frame(self)
        btn_final_frame.pack(pady=10)
        
        tk.Button(btn_final_frame, text="Confirmar Entrada", command=self.save_entry, bg="#28a745", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_final_frame, text="Voltar", command=lambda: self.master.show_main_interface(), bg="#6c757d", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)

    def search_product_desc(self, event=None):
        code = self.manual_code.get().strip()
        if not code:
            self.lbl_manual_desc.config(text="---")
            return
        
        try:
            res = Database.fetch_one("SELECT descricao FROM produtos WHERE codigo = %s", (code,))
            if res:
                self.lbl_manual_desc.config(text=res[0], fg="black")
            else:
                self.lbl_manual_desc.config(text="Produto não encontrado (será criado)", fg="blue")
        except:
            pass

    def add_manual_item(self):
        code = self.manual_code.get().strip()
        qtd = self.manual_qtd.get().strip()
        lote = self.manual_lote.get().strip()
        validade = self.manual_validade.get().strip()
        
        if not code or not qtd:
            messagebox.showwarning("Aviso", "Código e Quantidade são obrigatórios.")
            return
            
        try:
            qtd = int(qtd)
        except ValueError:
            messagebox.showerror("Erro", "Quantidade deve ser um número inteiro.")
            return

        # Buscar descrição se não tiver
        desc = "Novo Produto"
        try:
            res = Database.fetch_one("SELECT descricao FROM produtos WHERE codigo = %s", (code,))
            if res:
                desc = res[0]
        except:
            pass

        self.items.append({
            "codigo": code,
            "descricao": desc,
            "qtd": qtd,
            "lote": lote,
            "validade": validade
        })
        
        self.refresh_tree()
        
        # Limpar campos manuais
        self.manual_code.delete(0, tk.END)
        self.manual_qtd.delete(0, tk.END)
        self.manual_lote.delete(0, tk.END)
        self.manual_validade.delete(0, tk.END)
        self.lbl_manual_desc.config(text="---")
        self.manual_code.focus()

    def remove_item(self):
        selected = self.tree.selection()
        if not selected:
            return
        
        index = self.tree.index(selected[0])
        del self.items[index]
        self.refresh_tree()

    def load_xml(self):
        filename = filedialog.askopenfilename(filetypes=[("Arquivos XML", "*.xml")])
        if not filename:
            return

        try:
            tree = ET.parse(filename)
            root = tree.getroot()
            
            # Namespaces da NFe costumam ser chatos. Vamos tentar ignorar ou pegar dinamicamente.
            # O padrão costuma ser {http://www.portalfiscal.inf.br/nfe}
            ns = {'nfe': 'http://www.portalfiscal.inf.br/nfe'}

            # Tentar encontrar infNFe
            inf_nfe = root.find('.//nfe:infNFe', ns)
            if inf_nfe is None:
                # Tentar sem namespace se falhar
                inf_nfe = root.find('.//infNFe')
                ns = {} # Resetar namespace se achou sem
            
            if inf_nfe is None:
                messagebox.showerror("Erro", "Formato de XML inválido ou não é uma NFe.")
                return

            # Dados da Nota
            ide = inf_nfe.find('nfe:ide', ns) if ns else inf_nfe.find('ide')
            emit = inf_nfe.find('nfe:emit', ns) if ns else inf_nfe.find('emit')
            
            nNF = ide.find('nfe:nNF', ns).text if ide is not None and ide.find('nfe:nNF', ns) is not None else ""
            xNome = emit.find('nfe:xNome', ns).text if emit is not None and emit.find('nfe:xNome', ns) is not None else ""

            self.entry_nfe.delete(0, tk.END)
            self.entry_nfe.insert(0, nNF)
            self.entry_supplier.delete(0, tk.END)
            self.entry_supplier.insert(0, xNome)

            # Itens
            self.items = []
            dets = inf_nfe.findall('nfe:det', ns) if ns else inf_nfe.findall('det')
            
            for det in dets:
                prod = det.find('nfe:prod', ns) if ns else det.find('prod')
                cProd = prod.find('nfe:cProd', ns).text if prod.find('nfe:cProd', ns) is not None else ""
                xProd = prod.find('nfe:xProd', ns).text if prod.find('nfe:xProd', ns) is not None else ""
                qCom = prod.find('nfe:qCom', ns).text if prod.find('nfe:qCom', ns) is not None else "0"
                
                # Tentar pegar rastro (Lote/Validade) se existir
                rastro = prod.find('nfe:rastro', ns) if ns else prod.find('rastro')
                nLote = ""
                dVal = ""
                if rastro is not None:
                    nLote = rastro.find('nfe:nLote', ns).text if rastro.find('nfe:nLote', ns) is not None else ""
                    dVal = rastro.find('nfe:dVal', ns).text if rastro.find('nfe:dVal', ns) is not None else ""

                self.items.append({
                    "codigo": cProd,
                    "descricao": xProd,
                    "qtd": int(float(qCom)), # qCom pode vir como 1.0000
                    "lote": nLote,
                    "validade": dVal
                })

            self.refresh_tree()

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao ler XML: {e}")

    def refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for item in self.items:
            self.tree.insert("", tk.END, values=(item['codigo'], item['descricao'], item['qtd'], item['lote'], item['validade']))

    def on_select_item(self, event):
        selected = self.tree.selection()
        if selected:
            # Pegar índice
            index = self.tree.index(selected[0])
            item = self.items[index]
            
            self.entry_lote.delete(0, tk.END)
            self.entry_lote.insert(0, item['lote'])
            self.entry_validade.delete(0, tk.END)
            self.entry_validade.insert(0, item['validade'])

    def update_item(self):
        selected = self.tree.selection()
        if not selected:
            return
        
        index = self.tree.index(selected[0])
        self.items[index]['lote'] = self.entry_lote.get()
        self.items[index]['validade'] = self.entry_validade.get()
        
        self.refresh_tree()
        # Reselecionar
        child_id = self.tree.get_children()[index]
        self.tree.selection_set(child_id)

    def save_entry(self):
        if not self.items:
            messagebox.showwarning("Aviso", "Nenhum item para dar entrada.")
            return

        nfe = self.entry_nfe.get()
        fornecedor = self.entry_supplier.get()

        try:
            conn = Database.get_connection()
            cursor = conn.cursor()

            # 1. Criar Movimentação
            cursor.execute(
                "INSERT INTO movimentacoes (tipo, usuario_id, nota_fiscal, fornecedor) VALUES (%s, %s, %s, %s) RETURNING id",
                ('ENTRADA', self.master.current_user['id'], nfe, fornecedor)
            )
            mov_id = cursor.fetchone()[0]

            for item in self.items:
                # 2. Verificar/Criar Produto
                cursor.execute("SELECT id FROM produtos WHERE codigo = %s", (item['codigo'],))
                res_prod = cursor.fetchone()
                
                prod_id = None
                if res_prod:
                    prod_id = res_prod[0]
                else:
                    # Produto novo, cria automaticamente
                    cursor.execute(
                        "INSERT INTO produtos (codigo, descricao) VALUES (%s, %s) RETURNING id",
                        (item['codigo'], item['descricao'])
                    )
                    prod_id = cursor.fetchone()[0]

                # 3. Gerenciar Lote
                lote_numero = item['lote'] if item['lote'] else "S/L"
                validade = item['validade'] if item['validade'] else None
                
                # Verifica se lote existe para esse produto
                cursor.execute(
                    "SELECT id, quantidade_atual FROM lotes WHERE produto_id = %s AND numero_lote = %s",
                    (prod_id, lote_numero)
                )
                res_lote = cursor.fetchone()
                
                lote_id = None
                if res_lote:
                    lote_id = res_lote[0]
                    # Atualiza quantidade
                    cursor.execute(
                        "UPDATE lotes SET quantidade_atual = quantidade_atual + %s WHERE id = %s",
                        (item['qtd'], lote_id)
                    )
                else:
                    # Cria lote
                    cursor.execute(
                        "INSERT INTO lotes (produto_id, numero_lote, validade, quantidade_atual) VALUES (%s, %s, %s, %s) RETURNING id",
                        (prod_id, lote_numero, validade, item['qtd'])
                    )
                    lote_id = cursor.fetchone()[0]

                # 4. Item da Movimentação
                cursor.execute(
                    "INSERT INTO itens_movimentacao (movimentacao_id, lote_id, quantidade) VALUES (%s, %s, %s)",
                    (mov_id, lote_id, item['qtd'])
                )

            conn.commit()
            cursor.close()
            Database.return_connection(conn)
            
            messagebox.showinfo("Sucesso", "Entrada de estoque realizada com sucesso!")
            self.items = []
            self.refresh_tree()
            self.entry_nfe.delete(0, tk.END)
            self.entry_supplier.delete(0, tk.END)

        except Exception as e:
            if conn:
                conn.rollback()
                Database.return_connection(conn)
            messagebox.showerror("Erro", f"Erro ao salvar entrada: {e}")
