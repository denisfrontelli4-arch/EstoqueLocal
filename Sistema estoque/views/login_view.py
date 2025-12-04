import tkinter as tk
from tkinter import messagebox
import hashlib
from database import Database

class LoginView(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill=tk.BOTH, expand=True)
        self.create_widgets()

    def create_widgets(self):
        # Frame centralizado
        frame_login = tk.Frame(self)
        frame_login.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(frame_login, text="SGE - Farmácia", font=("Arial", 24, "bold")).pack(pady=20)

        tk.Label(frame_login, text="Usuário:").pack(anchor=tk.W)
        self.entry_user = tk.Entry(frame_login, font=("Arial", 12))
        self.entry_user.pack(fill=tk.X, pady=5)

        tk.Label(frame_login, text="Senha:").pack(anchor=tk.W)
        self.entry_password = tk.Entry(frame_login, show="*", font=("Arial", 12))
        self.entry_password.pack(fill=tk.X, pady=5)

        btn_login = tk.Button(frame_login, text="Entrar", command=self.login, font=("Arial", 12), bg="#007bff", fg="white")
        btn_login.pack(fill=tk.X, pady=20)

        self.entry_password.bind('<Return>', lambda event: self.login())

    def login(self):
        username = self.entry_user.get()
        password = self.entry_password.get()

        if not username or not password:
            messagebox.showwarning("Aviso", "Preencha todos os campos.")
            return

        # Hash da senha para comparação
        password_hash = hashlib.sha256(password.encode()).hexdigest()

        try:
            query = "SELECT id, nome, perfil, login FROM usuarios WHERE login = %s AND senha_hash = %s"
            user = Database.fetch_one(query, (username, password_hash))

            if user:
                # Login bem sucedido
                self.master.current_user = {'id': user[0], 'nome': user[1], 'perfil': user[2], 'login': user[3]}
                messagebox.showinfo("Sucesso", f"Bem-vindo, {user[1]}!")
                self.destroy()
                self.master.show_main_interface()
            else:
                messagebox.showerror("Erro", "Usuário ou senha incorretos.")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao tentar realizar login: {e}")
