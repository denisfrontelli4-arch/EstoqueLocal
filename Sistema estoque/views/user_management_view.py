import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
import hashlib

class UserManagementView(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill=tk.BOTH, expand=True)
        
        self.current_id = None
        self.create_widgets()
        self.load_users()

    def create_widgets(self):
        # Título
        tk.Label(self, text="Gestão de Usuários", font=("Arial", 18, "bold")).pack(pady=10)

        # Frame de Formulário
        form_frame = tk.LabelFrame(self, text="Dados do Usuário", padx=10, pady=10)
        form_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(form_frame, text="Nome:").grid(row=0, column=0, padx=5, sticky=tk.W)
        self.entry_name = tk.Entry(form_frame, width=40)
        self.entry_name.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)

        tk.Label(form_frame, text="Login:").grid(row=1, column=0, padx=5, sticky=tk.W)
        self.entry_login = tk.Entry(form_frame, width=30)
        self.entry_login.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)

        tk.Label(form_frame, text="Senha:").grid(row=2, column=0, padx=5, sticky=tk.W)
        self.entry_password = tk.Entry(form_frame, show="*", width=30)
        self.entry_password.grid(row=2, column=1, padx=5, pady=5, sticky=tk.W)
        
        self.lbl_password_hint = tk.Label(form_frame, text="(deixe vazio para manter a senha atual ao editar)", fg="gray", font=("Arial", 8))
        self.lbl_password_hint.grid(row=2, column=2, padx=5, sticky=tk.W)

        tk.Label(form_frame, text="Perfil:").grid(row=3, column=0, padx=5, sticky=tk.W)
        self.combo_profile = ttk.Combobox(form_frame, values=["ADM", "GERENTE", "OPERADOR"], state="readonly", width=27)
        self.combo_profile.grid(row=3, column=1, padx=5, pady=5, sticky=tk.W)
        self.combo_profile.current(0)

        # Botões
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Salvar", command=self.save_user, bg="#28a745", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Limpar", command=self.clear_form).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Excluir", command=self.delete_user, bg="#dc3545", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Voltar", command=lambda: self.master.show_main_interface(), bg="#6c757d", fg="white").pack(side=tk.LEFT, padx=5)

        # Lista de Usuários (Treeview)
        list_frame = tk.LabelFrame(self, text="Usuários Cadastrados", padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        columns = ("id", "nome", "login", "perfil")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("nome", text="Nome")
        self.tree.heading("login", text="Login")
        self.tree.heading("perfil", text="Perfil")
        
        self.tree.column("id", width=50)
        self.tree.column("nome", width=200)
        self.tree.column("login", width=150)
        self.tree.column("perfil", width=100)

        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def load_users(self):
        # Limpar tabela
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            rows = Database.fetch_all("SELECT id, nome, login, perfil FROM usuarios ORDER BY id")
            if rows:
                for row in rows:
                    self.tree.insert("", tk.END, values=row)
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar usuários: {e}")

    def save_user(self):
        name = self.entry_name.get().strip()
        login = self.entry_login.get().strip()
        password = self.entry_password.get()
        profile = self.combo_profile.get()

        if not name or not login or not profile:
            messagebox.showwarning("Aviso", "Preencha nome, login e perfil.")
            return

        try:
            if self.current_id:
                # Atualizar usuário existente
                if password:
                    # Se senha foi preenchida, atualizar com novo hash
                    password_hash = hashlib.sha256(password.encode()).hexdigest()
                    query = "UPDATE usuarios SET nome = %s, login = %s, senha_hash = %s, perfil = %s WHERE id = %s"
                    Database.execute_query(query, (name, login, password_hash, profile, self.current_id))
                else:
                    # Senha vazia, manter a atual
                    query = "UPDATE usuarios SET nome = %s, login = %s, perfil = %s WHERE id = %s"
                    Database.execute_query(query, (name, login, profile, self.current_id))
                
                messagebox.showinfo("Sucesso", "Usuário atualizado!")
            else:
                # Inserir novo usuário
                if not password:
                    messagebox.showwarning("Aviso", "Senha é obrigatória para novo usuário.")
                    return
                
                password_hash = hashlib.sha256(password.encode()).hexdigest()
                query = "INSERT INTO usuarios (nome, login, senha_hash, perfil) VALUES (%s, %s, %s, %s)"
                Database.execute_query(query, (name, login, password_hash, profile))
                messagebox.showinfo("Sucesso", "Usuário cadastrado!")
            
            self.clear_form()
            self.load_users()
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar usuário: {e}")

    def delete_user(self):
        if not self.current_id:
            messagebox.showwarning("Aviso", "Selecione um usuário para excluir.")
            return

        # Não pode excluir a si mesmo
        if self.current_id == self.master.current_user['id']:
            messagebox.showerror("Erro", "Você não pode excluir seu próprio usuário!")
            return

        if messagebox.askyesno("Confirmar", "Deseja realmente excluir este usuário?"):
            try:
                Database.execute_query("DELETE FROM usuarios WHERE id = %s", (self.current_id,))
                messagebox.showinfo("Sucesso", "Usuário excluído!")
                self.clear_form()
                self.load_users()
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao excluir usuário: {e}")

    def on_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            item = self.tree.item(selected_item)
            values = item['values']
            
            self.current_id = values[0]
            self.entry_name.delete(0, tk.END)
            self.entry_name.insert(0, values[1])
            self.entry_login.delete(0, tk.END)
            self.entry_login.insert(0, values[2])
            self.entry_password.delete(0, tk.END)
            
            # Selecionar perfil no combobox
            profile = values[3]
            if profile in ["ADM", "GERENTE", "OPERADOR"]:
                self.combo_profile.set(profile)

    def clear_form(self):
        self.current_id = None
        self.entry_name.delete(0, tk.END)
        self.entry_login.delete(0, tk.END)
        self.entry_password.delete(0, tk.END)
        self.combo_profile.current(0)
        self.tree.selection_remove(self.tree.selection())
