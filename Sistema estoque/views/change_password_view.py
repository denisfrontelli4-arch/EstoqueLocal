import tkinter as tk
from tkinter import messagebox
from database import Database
import hashlib

class ChangePasswordView(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill=tk.BOTH, expand=True)
        
        print("ChangePasswordView inicializado")
        self.create_widgets()
        print("Widgets criados")

    def create_widgets(self):
        # Container principal
        container = tk.Frame(self, bg="white")
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Título
        tk.Label(container, text="Alterar Minha Senha", font=("Arial", 18, "bold"), bg="white").pack(pady=10)
        
        # Info usuário
        tk.Label(container, text=f"Usuário: {self.master.current_user['nome']}", font=("Arial", 11), bg="white").pack(pady=5)
        tk.Label(container, text=f"Login: {self.master.current_user['login']}", font=("Arial", 9), fg="gray", bg="white").pack(pady=5)
        
        # Separador
        tk.Frame(container, height=2, bg="lightgray").pack(fill=tk.X, pady=15)
        
        # Senha Atual
        tk.Label(container, text="Senha Atual:", font=("Arial", 10), bg="white").pack(anchor=tk.W, padx=20)
        self.entry_current = tk.Entry(container, show="*", font=("Arial", 11), width=40, bd=2, relief=tk.GROOVE)
        self.entry_current.pack(padx=20, pady=5)
        
        # Nova Senha
        tk.Label(container, text="Nova Senha:", font=("Arial", 10), bg="white").pack(anchor=tk.W, padx=20, pady=(10,0))
        self.entry_new = tk.Entry(container, show="*", font=("Arial", 11), width=40, bd=2, relief=tk.GROOVE)
        self.entry_new.pack(padx=20, pady=5)
        
        # Confirmar
        tk.Label(container, text="Confirmar Nova Senha:", font=("Arial", 10), bg="white").pack(anchor=tk.W, padx=20, pady=(10,0))
        self.entry_confirm = tk.Entry(container, show="*", font=("Arial", 11), width=40, bd=2, relief=tk.GROOVE)
        self.entry_confirm.pack(padx=20, pady=5)
        
        # Botões
        btn_frame = tk.Frame(container, bg="white")
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Alterar Senha", command=self.change_password, 
                 bg="#28a745", fg="white", font=("Arial", 11, "bold"), 
                 width=15, height=2, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Cancelar", command=self.cancel, 
                 bg="#6c757d", fg="white", font=("Arial", 11), 
                 width=15, height=2, cursor="hand2").pack(side=tk.LEFT, padx=5)

    def change_password(self):
        current_password = self.entry_current.get()
        new_password = self.entry_new.get()
        confirm_password = self.entry_confirm.get()

        if not current_password or not new_password or not confirm_password:
            messagebox.showwarning("Aviso", "Preencha todos os campos.")
            return

        if new_password != confirm_password:
            messagebox.showerror("Erro", "A nova senha e a confirmação não coincidem.")
            return

        if len(new_password) < 6:
            messagebox.showwarning("Aviso", "A nova senha deve ter no mínimo 6 caracteres.")
            return

        current_hash = hashlib.sha256(current_password.encode()).hexdigest()
        
        try:
            query = "SELECT senha_hash FROM usuarios WHERE id = %s"
            result = Database.fetch_one(query, (self.master.current_user['id'],))
            
            if not result or result[0] != current_hash:
                messagebox.showerror("Erro", "Senha atual incorreta.")
                return

            new_hash = hashlib.sha256(new_password.encode()).hexdigest()
            update_query = "UPDATE usuarios SET senha_hash = %s WHERE id = %s"
            Database.execute_query(update_query, (new_hash, self.master.current_user['id']))
            
            messagebox.showinfo("Sucesso", "Senha alterada com sucesso!")
            self.master.show_main_interface()

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao alterar senha: {e}")

    def cancel(self):
        self.master.show_main_interface()
