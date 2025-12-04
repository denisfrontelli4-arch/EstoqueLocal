import tkinter as tk
from tkinter import messagebox
from database import Database
from views.login_view import LoginView
from views.product_view import ProductView
from views.stock_entry_view import StockEntryView
from views.stock_exit_view import StockExitView
from views.stock_adjustment_view import StockAdjustmentView
from views.user_management_view import UserManagementView
from views.change_password_view import ChangePasswordView
from views.stock_report_view import StockReportView

class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SGE-Farmácia - Sistema de Gerenciamento de Estoque")
        self.geometry("800x600")
        self.current_user = None # Armazena o usuário logado
        
        # Tentar conectar ao banco de dados
        try:
            # Configurações padrão - idealmente viriam de um arquivo .env ou config
            # Por enquanto, vamos assumir valores padrão e tratar erro
            Database.initialize()
        except Exception as e:
            messagebox.showerror("Erro de Banco de Dados", 
                                 f"Não foi possível conectar ao banco de dados.\nErro: {e}\n\nVerifique se o PostgreSQL está rodando e se o banco 'sge_farmacia' existe.")
            self.destroy()
            return

        self.show_login()

    def show_login(self):
        # Limpar tela atual
        for widget in self.winfo_children():
            widget.destroy()
            
        LoginView(self)

    def show_main_interface(self):
        # Limpar tela atual (login)
        for widget in self.winfo_children():
            widget.destroy()
            
        # Menu Superior
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Arquivo", menu=file_menu)
        file_menu.add_command(label="Sair", command=self.on_closing)

        cadastros_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Cadastros", menu=cadastros_menu)
        cadastros_menu.add_command(label="Produtos", command=self.show_product_view)

        movimentacoes_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Movimentações", menu=movimentacoes_menu)
        movimentacoes_menu.add_command(label="Entrada de Nota (XML)", command=self.show_stock_entry_view)
        movimentacoes_menu.add_command(label="Saída de Estoque", command=self.show_stock_exit_view)
        movimentacoes_menu.add_command(label="Ajuste de Estoque", command=self.show_stock_adjustment_view)

        # Menu Relatórios
        reports_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Relatórios", menu=reports_menu)
        reports_menu.add_command(label="Consultas de Estoque", command=self.show_stock_report_view)

        # Menu Configurações
        config_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Configurações", menu=config_menu)
        config_menu.add_command(label="Alterar Minha Senha", command=self.show_change_password_view)
        
        # Opção de Usuários apenas para ADM
        if self.current_user['perfil'] == 'ADM':
            config_menu.add_separator()
            config_menu.add_command(label="Usuários", command=self.show_user_management_view)
        
        lbl = tk.Label(self, text=f"Bem-vindo ao Sistema, {self.current_user['nome']}", font=("Arial", 20))
        lbl.pack(pady=50)
        
        lbl_info = tk.Label(self, text="Selecione uma opção no menu.", font=("Arial", 12))
        lbl_info.pack()

    def show_product_view(self):
        # Limpar tela atual
        for widget in self.winfo_children():
            widget.destroy()
        ProductView(self)

    def show_stock_entry_view(self):
        # Limpar tela atual
        for widget in self.winfo_children():
            widget.destroy()
        StockEntryView(self)

    def show_stock_exit_view(self):
        # Limpar tela atual
        for widget in self.winfo_children():
            widget.destroy()
        StockExitView(self)

    def show_stock_adjustment_view(self):
        # Limpar tela atual
        for widget in self.winfo_children():
            widget.destroy()
        StockAdjustmentView(self)

    def show_user_management_view(self):
        # Verificar permissão
        if self.current_user['perfil'] != 'ADM':
            messagebox.showerror("Acesso Negado", "Apenas administradores podem acessar esta funcionalidade.")
            return
        
        # Limpar tela atual
        for widget in self.winfo_children():
            widget.destroy()
        UserManagementView(self)

    def show_change_password_view(self):
        # Limpar tela atual
        for widget in self.winfo_children():
            widget.destroy()
        ChangePasswordView(self)

    def show_stock_report_view(self):
        # Limpar tela atual
        for widget in self.winfo_children():
            widget.destroy()
        StockReportView(self)

    def on_closing(self):
        if messagebox.askokcancel("Sair", "Deseja realmente sair?"):
            try:
                Database.close_all_connections()
            except:
                pass
            self.destroy()

if __name__ == "__main__":
    app = MainApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
