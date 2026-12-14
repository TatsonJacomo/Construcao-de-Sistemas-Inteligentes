import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from auth import ROLE_ADMIN, ROLE_USER, VALID_ROLES, User, UserStore
from models import OrdemServico


class SistemaGerenciamentoAssistencia:
    def __init__(self, janela: tk.Tk) -> None:
        self.janela = janela
        self.janela.title("HelpYouOut - Gerenciamento de Ordens de Serviço")
        self.janela.geometry("980x820")
        self.janela.minsize(820, 620)
        self.janela.protocol("WM_DELETE_WINDOW", self._encerrar_sistema)

        self.user_store = UserStore()
        self.usuario_atual: User | None = None
        self.ordens: list[OrdemServico] = []
        self.proximo_numero = 1

        self._criar_interface()
        self._atualizar_interface()
        self.janela.withdraw()
        self._mostrar_login_ou_cadastro()

    def _mostrar_login_ou_cadastro(self) -> None:
        if self.user_store.user_count() == 0:
            self._mostrar_cadastro_inicial()
        else:
            self._mostrar_login()

    def _mostrar_cadastro_inicial(self) -> None:
        janela = tk.Toplevel(self.janela)
        janela.title("Configuração inicial")
        janela.geometry("390x330")
        janela.resizable(False, False)
        janela.protocol("WM_DELETE_WINDOW", self._encerrar_sistema)

        formulario = ttk.Frame(janela, padding=18)
        formulario.pack(fill="both", expand=True)
        formulario.columnconfigure(1, weight=1)
        ttk.Label(
            formulario,
            text="Crie a primeira conta para acessar o sistema.",
            wraplength=340,
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        usuario = ttk.Entry(formulario)
        senha = ttk.Entry(formulario, show="*")
        confirmar_senha = ttk.Entry(formulario, show="*")
        papel = ttk.Combobox(
            formulario,
            values=list(VALID_ROLES),
            state="readonly",
        )
        papel.set(ROLE_USER)
        for linha, texto, campo in (
            (1, "Usuário:", usuario),
            (2, "Senha:", senha),
            (3, "Confirmar senha:", confirmar_senha),
            (4, "Tipo de conta:", papel),
        ):
            ttk.Label(formulario, text=texto).grid(
                row=linha, column=0, sticky="w", padx=(0, 8), pady=6
            )
            campo.grid(row=linha, column=1, sticky="ew", pady=6)

        mensagem = ttk.Label(formulario, foreground="red", wraplength=340)
        mensagem.grid(row=5, column=0, columnspan=2, sticky="w", pady=5)

        def criar_conta() -> None:
            if senha.get() != confirmar_senha.get():
                mensagem.config(text="As senhas não conferem.")
                return
            try:
                novo_usuario = self.user_store.create_user(
                    usuario.get(),
                    senha.get(),
                    papel.get(),
                )
            except ValueError as erro:
                mensagem.config(text=str(erro))
                return
            except sqlite3.Error as erro:
                messagebox.showerror(
                    "Erro de armazenamento",
                    f"Não foi possível criar a conta: {erro}",
                    parent=janela,
                )
                return
            self._entrar_no_sistema(novo_usuario, janela)

        ttk.Button(
            formulario,
            text="Criar conta e entrar",
            command=criar_conta,
        ).grid(row=6, column=0, columnspan=2, pady=(10, 0))
        confirmar_senha.bind("<Return>", lambda _evento: criar_conta())
        janela.grab_set()
        usuario.focus_set()

    def _mostrar_login(self) -> None:
        janela = tk.Toplevel(self.janela)
        janela.title("Entrar - HelpYouOut")
        janela.geometry("360x230")
        janela.resizable(False, False)
        janela.protocol("WM_DELETE_WINDOW", self._encerrar_sistema)

        formulario = ttk.Frame(janela, padding=18)
        formulario.pack(fill="both", expand=True)
        formulario.columnconfigure(1, weight=1)
        ttk.Label(
            formulario,
            text="Entre com seu usuário e senha.",
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        usuario = ttk.Entry(formulario)
        senha = ttk.Entry(formulario, show="*")
        for linha, texto, campo in (
            (1, "Usuário:", usuario),
            (2, "Senha:", senha),
        ):
            ttk.Label(formulario, text=texto).grid(
                row=linha, column=0, sticky="w", padx=(0, 8), pady=6
            )
            campo.grid(row=linha, column=1, sticky="ew", pady=6)

        mensagem = ttk.Label(formulario, foreground="red")
        mensagem.grid(row=3, column=0, columnspan=2, sticky="w", pady=5)

        def entrar() -> None:
            try:
                autenticado = self.user_store.authenticate(usuario.get(), senha.get())
            except sqlite3.Error as erro:
                messagebox.showerror(
                    "Erro de autenticação",
                    f"Não foi possível verificar a conta: {erro}",
                    parent=janela,
                )
                return
            if autenticado is None:
                mensagem.config(text="Usuário ou senha incorretos.")
                senha.delete(0, tk.END)
                senha.focus_set()
                return
            self._entrar_no_sistema(autenticado, janela)

        ttk.Button(formulario, text="Entrar", command=entrar).grid(
            row=4, column=0, columnspan=2, pady=(8, 0)
        )
        senha.bind("<Return>", lambda _evento: entrar())
        janela.grab_set()
        usuario.focus_set()

    def _entrar_no_sistema(self, usuario: User, janela_login: tk.Toplevel) -> None:
        self.usuario_atual = usuario
        janela_login.destroy()
        self._atualizar_area_usuario()
        self.janela.deiconify()
        self.janela.lift()

    def _atualizar_area_usuario(self) -> None:
        for componente in self.area_usuario.winfo_children():
            componente.destroy()
        if self.usuario_atual is None:
            return

        ttk.Label(
            self.area_usuario,
            text=f"{self.usuario_atual.username} ({self.usuario_atual.role})",
        ).pack(side="left", padx=5)
        if self._pode_alterar_propria_conta(self.usuario_atual) is True:
            ttk.Button(
                self.area_usuario,
                text="Minha conta",
                command=self.abrir_minhas_configuracoes,
            ).pack(side="left", padx=3)
        if self.usuario_atual.role == ROLE_ADMIN:
            ttk.Button(
                self.area_usuario,
                text="Usuários",
                command=self.abrir_gerenciador_usuarios,
            ).pack(side="left", padx=3)
        ttk.Button(
            self.area_usuario,
            text="Sair",
            command=self.sair_da_conta,
        ).pack(side="left", padx=3)

    def _pode_alterar_propria_conta(self, usuario: User) -> bool | None:
        if usuario.role == ROLE_ADMIN:
            return True
        try:
            return not self.user_store.has_administrator()
        except sqlite3.Error as erro:
            messagebox.showerror(
                "Erro de armazenamento",
                f"Não foi possível verificar as permissões da conta: {erro}",
                parent=self.janela,
            )
            return None

    def sair_da_conta(self) -> None:
        self.usuario_atual = None
        self.janela.withdraw()
        self._mostrar_login_ou_cadastro()

    def _encerrar_sistema(self) -> None:
        self.user_store.close()
        self.janela.destroy()

    def _rolar_tabela(self, evento: tk.Event) -> str:
        passos = int(-evento.delta / 120)
        if passos == 0 and evento.delta:
            passos = -1 if evento.delta > 0 else 1
        self.tabela.yview_scroll(passos, "units")
        return "break"

    def abrir_minhas_configuracoes(self) -> None:
        if self.usuario_atual is None:
            return
        usuario = self.usuario_atual
        pode_alterar = self._pode_alterar_propria_conta(usuario)
        if pode_alterar is None:
            return
        if not pode_alterar:
            messagebox.showerror(
                "Acesso restrito",
                "Como há um administrador, somente ele pode alterar ou remover contas.",
                parent=self.janela,
            )
            return
        janela = tk.Toplevel(self.janela)
        janela.title("Minha conta")
        janela.geometry("410x330")
        janela.resizable(False, False)
        janela.transient(self.janela)

        formulario = ttk.Frame(janela, padding=18)
        formulario.pack(fill="both", expand=True)
        formulario.columnconfigure(1, weight=1)
        atual = ttk.Entry(formulario, show="*")
        novo_usuario = ttk.Entry(formulario)
        nova_senha = ttk.Entry(formulario, show="*")
        confirmar_senha = ttk.Entry(formulario, show="*")
        novo_usuario.insert(0, usuario.username)

        for linha, texto, campo in (
            (0, "Senha atual:", atual),
            (1, "Novo usuário:", novo_usuario),
            (2, "Nova senha:", nova_senha),
            (3, "Confirmar nova senha:", confirmar_senha),
        ):
            ttk.Label(formulario, text=texto).grid(
                row=linha, column=0, sticky="w", padx=(0, 8), pady=7
            )
            campo.grid(row=linha, column=1, sticky="ew", pady=7)

        mensagem = ttk.Label(formulario, foreground="red", wraplength=360)
        mensagem.grid(row=4, column=0, columnspan=2, sticky="w", pady=5)

        def verificar_senha_atual() -> bool:
            try:
                autenticado = self.user_store.authenticate(usuario.username, atual.get())
            except sqlite3.Error as erro:
                messagebox.showerror(
                    "Erro de conta",
                    f"Não foi possível verificar a senha: {erro}",
                    parent=janela,
                )
                return False
            if autenticado is None:
                mensagem.config(text="A senha atual está incorreta.")
                atual.focus_set()
                return False
            return True

        def salvar_alteracoes() -> None:
            if not verificar_senha_atual():
                return
            if nova_senha.get() != confirmar_senha.get():
                mensagem.config(text="As novas senhas não conferem.")
                return
            try:
                usuario_atualizado = self.user_store.update_user(
                    usuario.id,
                    novo_usuario.get(),
                    usuario.role,
                    nova_senha.get(),
                )
            except ValueError as erro:
                mensagem.config(text=str(erro))
                return
            except sqlite3.Error as erro:
                messagebox.showerror(
                    "Erro de conta",
                    f"Não foi possível atualizar a conta: {erro}",
                    parent=janela,
                )
                return
            self.usuario_atual = usuario_atualizado
            self._atualizar_area_usuario()
            self.mostrar_mensagem("Dados da conta atualizados.")
            janela.destroy()

        def remover_conta() -> None:
            if not verificar_senha_atual():
                return
            if not messagebox.askyesno(
                "Remover conta",
                "Deseja remover sua conta? Esta ação não pode ser desfeita.",
                parent=janela,
            ):
                return
            try:
                self.user_store.delete_user(usuario.id)
            except (ValueError, sqlite3.Error) as erro:
                messagebox.showerror(
                    "Erro de conta",
                    f"Não foi possível remover a conta: {erro}",
                    parent=janela,
                )
                return
            janela.destroy()
            self.mostrar_mensagem("Conta removida.")
            self.sair_da_conta()

        botoes = ttk.Frame(formulario)
        botoes.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        ttk.Button(
            botoes,
            text="Salvar",
            command=salvar_alteracoes,
        ).pack(side="left", padx=4)
        ttk.Button(
            botoes,
            text="Remover minha conta",
            command=remover_conta,
        ).pack(side="left", padx=4)
        ttk.Button(
            botoes,
            text="Cancelar",
            command=janela.destroy,
        ).pack(side="right", padx=4)
        janela.grab_set()
        atual.focus_set()

    def abrir_gerenciador_usuarios(self) -> None:
        if self.usuario_atual is None or self.usuario_atual.role != ROLE_ADMIN:
            messagebox.showerror(
                "Acesso negado",
                "Somente administradores podem gerenciar outras contas.",
                parent=self.janela,
            )
            return

        janela = tk.Toplevel(self.janela)
        janela.title("Gerenciar usuários")
        janela.geometry("460x360")
        janela.minsize(400, 300)
        janela.transient(self.janela)

        conteudo = ttk.Frame(janela, padding=12)
        conteudo.pack(fill="both", expand=True)
        tabela_usuarios = ttk.Treeview(
            conteudo,
            columns=("usuario", "tipo"),
            show="headings",
            height=10,
        )
        tabela_usuarios.heading("usuario", text="Usuário")
        tabela_usuarios.heading("tipo", text="Tipo de conta")
        tabela_usuarios.column("usuario", width=220)
        tabela_usuarios.column("tipo", width=160)
        tabela_usuarios.pack(fill="both", expand=True)

        def atualizar_lista() -> None:
            for item in tabela_usuarios.get_children():
                tabela_usuarios.delete(item)
            try:
                usuarios = self.user_store.list_users()
            except sqlite3.Error as erro:
                messagebox.showerror(
                    "Erro de armazenamento",
                    f"Não foi possível carregar as contas: {erro}",
                    parent=janela,
                )
                return
            for usuario in usuarios:
                tabela_usuarios.insert(
                    "",
                    tk.END,
                    iid=str(usuario.id),
                    values=(usuario.username, usuario.role),
                )

        def usuario_selecionado() -> User | None:
            selecao = tabela_usuarios.selection()
            if not selecao:
                messagebox.showerror(
                    "Nenhum usuário selecionado",
                    "Selecione uma conta na lista.",
                    parent=janela,
                )
                return None
            try:
                return self.user_store.get_user(int(selecao[0]))
            except sqlite3.Error as erro:
                messagebox.showerror(
                    "Erro de armazenamento",
                    f"Não foi possível carregar a conta: {erro}",
                    parent=janela,
                )
                return None

        def adicionar_usuario() -> None:
            self._abrir_formulario_novo_usuario(janela, atualizar_lista)

        def editar_usuario() -> None:
            usuario = usuario_selecionado()
            if usuario is not None:
                self._abrir_formulario_edicao_usuario(
                    janela,
                    usuario,
                    atualizar_lista,
                )

        def excluir_usuario() -> None:
            usuario = usuario_selecionado()
            if usuario is None:
                return
            if self.usuario_atual is not None and usuario.id == self.usuario_atual.id:
                messagebox.showerror(
                    "Conta em uso",
                    "Use “Minha conta” para remover sua própria conta.",
                    parent=janela,
                )
                return
            if not messagebox.askyesno(
                "Remover usuário",
                f"Deseja remover a conta “{usuario.username}”?",
                parent=janela,
            ):
                return
            try:
                self.user_store.delete_user(usuario.id)
            except (ValueError, sqlite3.Error) as erro:
                messagebox.showerror(
                    "Erro de conta",
                    f"Não foi possível remover a conta: {erro}",
                    parent=janela,
                )
                return
            atualizar_lista()

        botoes = ttk.Frame(conteudo)
        botoes.pack(fill="x", pady=(10, 0))
        ttk.Button(botoes, text="Adicionar", command=adicionar_usuario).pack(
            side="left", padx=3
        )
        ttk.Button(botoes, text="Editar", command=editar_usuario).pack(
            side="left", padx=3
        )
        ttk.Button(botoes, text="Remover", command=excluir_usuario).pack(
            side="left", padx=3
        )
        ttk.Button(botoes, text="Fechar", command=janela.destroy).pack(
            side="right", padx=3
        )
        atualizar_lista()

    def _abrir_formulario_novo_usuario(
        self,
        janela_pai: tk.Toplevel,
        ao_salvar: Callable[[], None],
    ) -> None:
        janela = tk.Toplevel(janela_pai)
        janela.title("Adicionar usuário")
        janela.geometry("400x300")
        janela.resizable(False, False)
        janela.transient(janela_pai)

        formulario = ttk.Frame(janela, padding=16)
        formulario.pack(fill="both", expand=True)
        formulario.columnconfigure(1, weight=1)
        usuario = ttk.Entry(formulario)
        senha = ttk.Entry(formulario, show="*")
        confirmar_senha = ttk.Entry(formulario, show="*")
        papel = ttk.Combobox(formulario, values=list(VALID_ROLES), state="readonly")
        papel.set(ROLE_USER)
        for linha, texto, campo in (
            (0, "Usuário:", usuario),
            (1, "Senha:", senha),
            (2, "Confirmar senha:", confirmar_senha),
            (3, "Tipo de conta:", papel),
        ):
            ttk.Label(formulario, text=texto).grid(
                row=linha, column=0, sticky="w", padx=(0, 8), pady=6
            )
            campo.grid(row=linha, column=1, sticky="ew", pady=6)

        mensagem = ttk.Label(formulario, foreground="red", wraplength=350)
        mensagem.grid(row=4, column=0, columnspan=2, sticky="w", pady=5)

        def salvar() -> None:
            if senha.get() != confirmar_senha.get():
                mensagem.config(text="As senhas não conferem.")
                return
            try:
                self.user_store.create_user(usuario.get(), senha.get(), papel.get())
            except ValueError as erro:
                mensagem.config(text=str(erro))
                return
            except sqlite3.Error as erro:
                messagebox.showerror(
                    "Erro de conta",
                    f"Não foi possível criar o usuário: {erro}",
                    parent=janela,
                )
                return
            ao_salvar()
            janela.destroy()

        botoes = ttk.Frame(formulario)
        botoes.grid(row=5, column=0, columnspan=2, sticky="e", pady=(8, 0))
        ttk.Button(botoes, text="Salvar", command=salvar).pack(side="left", padx=4)
        ttk.Button(botoes, text="Cancelar", command=janela.destroy).pack(
            side="left", padx=4
        )
        janela.grab_set()
        usuario.focus_set()

    def _abrir_formulario_edicao_usuario(
        self,
        janela_pai: tk.Toplevel,
        usuario: User,
        ao_salvar: Callable[[], None],
    ) -> None:
        janela = tk.Toplevel(janela_pai)
        janela.title(f"Editar usuário: {usuario.username}")
        janela.geometry("420x330")
        janela.resizable(False, False)
        janela.transient(janela_pai)

        formulario = ttk.Frame(janela, padding=16)
        formulario.pack(fill="both", expand=True)
        formulario.columnconfigure(1, weight=1)
        nome = ttk.Entry(formulario)
        nome.insert(0, usuario.username)
        papel = ttk.Combobox(formulario, values=list(VALID_ROLES), state="readonly")
        papel.set(usuario.role)
        senha = ttk.Entry(formulario, show="*")
        confirmar_senha = ttk.Entry(formulario, show="*")

        for linha, texto, campo in (
            (0, "Usuário:", nome),
            (1, "Tipo de conta:", papel),
            (2, "Nova senha (opcional):", senha),
            (3, "Confirmar nova senha:", confirmar_senha),
        ):
            ttk.Label(formulario, text=texto).grid(
                row=linha, column=0, sticky="w", padx=(0, 8), pady=6
            )
            campo.grid(row=linha, column=1, sticky="ew", pady=6)

        mensagem = ttk.Label(formulario, foreground="red", wraplength=370)
        mensagem.grid(row=4, column=0, columnspan=2, sticky="w", pady=5)

        def salvar() -> None:
            nova_senha = senha.get()
            if nova_senha != confirmar_senha.get():
                mensagem.config(text="As novas senhas não conferem.")
                return
            try:
                usuario_atualizado = self.user_store.update_user(
                    usuario.id,
                    nome.get(),
                    papel.get(),
                    nova_senha or None,
                )
            except ValueError as erro:
                mensagem.config(text=str(erro))
                return
            except sqlite3.Error as erro:
                messagebox.showerror(
                    "Erro de conta",
                    f"Não foi possível atualizar o usuário: {erro}",
                    parent=janela,
                )
                return
            if self.usuario_atual is not None and usuario_atualizado.id == self.usuario_atual.id:
                self.usuario_atual = usuario_atualizado
                self._atualizar_area_usuario()
                janela_pai.destroy()
                return
            ao_salvar()
            janela.destroy()

        botoes = ttk.Frame(formulario)
        botoes.grid(row=5, column=0, columnspan=2, sticky="e", pady=(8, 0))
        ttk.Button(botoes, text="Salvar", command=salvar).pack(side="left", padx=4)
        ttk.Button(botoes, text="Cancelar", command=janela.destroy).pack(
            side="left", padx=4
        )
        janela.grab_set()
        nome.focus_set()

    def _criar_interface(self) -> None:
        area_rolagem = tk.Canvas(self.janela, highlightthickness=0)
        barra_rolagem = ttk.Scrollbar(
            self.janela,
            orient="vertical",
            command=area_rolagem.yview,
        )
        area_rolagem.configure(yscrollcommand=barra_rolagem.set)

        barra_rolagem.pack(side="right", fill="y")
        area_rolagem.pack(side="left", fill="both", expand=True)

        principal = ttk.Frame(area_rolagem, padding=12)
        janela_interna = area_rolagem.create_window((0, 0), window=principal, anchor="nw")

        def atualizar_area_rolagem(_event=None) -> None:
            area_rolagem.configure(scrollregion=area_rolagem.bbox("all"))

        def ajustar_largura(event) -> None:
            area_rolagem.itemconfigure(janela_interna, width=event.width)

        principal.bind("<Configure>", atualizar_area_rolagem)
        area_rolagem.bind("<Configure>", ajustar_largura)
        area_rolagem.bind_all(
            "<MouseWheel>",
            lambda evento: area_rolagem.yview_scroll(int(-1 * (evento.delta / 120)), "units"),
        )

        cabecalho = ttk.Frame(principal)
        cabecalho.pack(fill="x", pady=(0, 10))
        titulo = ttk.Label(
            cabecalho,
            text="HELPYOUOUT - ASSISTÊNCIA TÉCNICA",
            font=("Arial", 16, "bold"),
        )
        titulo.pack(side="left")
        self.area_usuario = ttk.Frame(cabecalho)
        self.area_usuario.pack(side="right")

        cadastro = ttk.LabelFrame(principal, text="Nova ordem de serviço", padding=10)
        cadastro.pack(fill="x")

        for coluna in range(4):
            cadastro.columnconfigure(coluna, weight=1)

        self.entrada_cliente = ttk.Entry(cadastro)
        self.entrada_telefone = ttk.Entry(cadastro)
        self.entrada_equipamento = ttk.Entry(cadastro)
        self.entrada_marca_modelo = ttk.Entry(cadastro)
        self.entrada_valor = ttk.Entry(cadastro)

        campos = (
            ("Cliente", self.entrada_cliente, 0, 0),
            ("Telefone", self.entrada_telefone, 0, 2),
            ("Equipamento", self.entrada_equipamento, 1, 0),
            ("Marca/Modelo", self.entrada_marca_modelo, 1, 2),
            ("Valor (R$)", self.entrada_valor, 2, 0),
        )
        for texto, entrada, linha, coluna in campos:
            ttk.Label(cadastro, text=texto + ":").grid(
                row=linha, column=coluna, sticky="w", padx=5, pady=5
            )
            entrada.grid(row=linha, column=coluna + 1, sticky="ew", padx=5, pady=5)

        ttk.Label(cadastro, text="Descrição do problema:").grid(
            row=3, column=0, sticky="nw", padx=5, pady=5
        )
        self.entrada_descricao = tk.Text(cadastro, width=50, height=3)
        self.entrada_descricao.grid(row=3, column=1, columnspan=3, sticky="ew", padx=5, pady=5)

        ttk.Button(cadastro, text="Cadastrar OS", command=self.cadastrar_os).grid(
            row=4, column=0, columnspan=2, pady=8
        )
        ttk.Button(cadastro, text="Limpar campos", command=self.limpar_formulario).grid(
            row=4, column=2, columnspan=2, pady=8
        )

        consulta = ttk.LabelFrame(principal, text="Consulta e operações", padding=10)
        consulta.pack(fill="both", expand=True, pady=8)

        linha_pesquisa = ttk.Frame(consulta)
        linha_pesquisa.pack(fill="x")
        ttk.Label(linha_pesquisa, text="Nome ou número da OS:").pack(side="left", padx=(0, 5))
        self.entrada_pesquisa = ttk.Entry(linha_pesquisa, width=30)
        self.entrada_pesquisa.pack(side="left", padx=5)
        ttk.Button(linha_pesquisa, text="Buscar", command=self.pesquisar_os).pack(side="left", padx=5)
        ttk.Button(linha_pesquisa, text="Listar todas", command=self.listar_todas).pack(side="left", padx=5)

        colunas = ("numero", "cliente", "equipamento", "situacao", "valor")
        area_tabela = ttk.Frame(consulta)
        area_tabela.pack(fill="both", expand=True, pady=8)
        self.tabela = ttk.Treeview(
            area_tabela,
            columns=colunas,
            show="headings",
            height=8,
        )
        barra_tabela = ttk.Scrollbar(
            area_tabela,
            orient="vertical",
            command=self.tabela.yview,
        )
        self.tabela.configure(yscrollcommand=barra_tabela.set)
        self.tabela.tag_configure("cancelada", foreground="#808080")
        cabecalhos = (
            ("numero", "Nº OS", 70),
            ("cliente", "Cliente", 180),
            ("equipamento", "Equipamento", 220),
            ("situacao", "Situação", 140),
            ("valor", "Valor", 100),
        )
        for coluna, texto, largura in cabecalhos:
            self.tabela.heading(coluna, text=texto)
            self.tabela.column(coluna, width=largura, anchor="center" if coluna == "numero" else "w")
        self.tabela.pack(side="left", fill="both", expand=True)
        barra_tabela.pack(side="right", fill="y")
        self.tabela.bind("<MouseWheel>", self._rolar_tabela)
        self.tabela.bind("<Double-1>", self._abrir_editor_por_duplo_clique)

        botoes_ordem = ttk.Frame(consulta)
        botoes_ordem.pack(fill="x", pady=(0, 8))
        ttk.Button(
            botoes_ordem,
            text="Editar OS selecionada",
            command=self.editar_os_selecionada,
        ).pack(side="left", padx=5)
        ttk.Button(
            botoes_ordem,
            text="Cancelar OS selecionada",
            command=self.cancelar_os_selecionada,
        ).pack(side="left", padx=5)

        operacoes = ttk.Frame(consulta)
        operacoes.pack(fill="x")
        ttk.Label(operacoes, text="Nº da OS:").pack(side="left", padx=(0, 5))
        self.entrada_numero_operacao = ttk.Entry(operacoes, width=10)
        self.entrada_numero_operacao.pack(side="left", padx=5)
        ttk.Label(operacoes, text="Nova situação:").pack(side="left", padx=(10, 5))
        self.entrada_situacao = ttk.Combobox(
            operacoes,
            values=list(OrdemServico.SITUACOES_VALIDAS),
            state="readonly",
            width=18,
        )
        self.entrada_situacao.pack(side="left", padx=5)
        ttk.Button(operacoes, text="Alterar situação", command=self.alterar_situacao).pack(side="left", padx=5)
        ttk.Button(operacoes, text="Cancelar OS", command=self.cancelar_os).pack(side="left", padx=5)

        indicadores = ttk.LabelFrame(principal, text="Indicadores", padding=8)
        indicadores.pack(fill="x")
        self.label_indicadores = ttk.Label(indicadores, justify="left")
        self.label_indicadores.pack(fill="x")

        self.label_mensagem = ttk.Label(principal, text="Mensagem: sistema pronto.", foreground="green")
        self.label_mensagem.pack(fill="x", pady=(8, 0))

    def mostrar_mensagem(self, texto: str, erro: bool = False) -> None:
        cor = "red" if erro else "green"
        self.label_mensagem.config(text="Mensagem: " + texto, foreground=cor)

    def limpar_formulario(self) -> None:
        self.entrada_cliente.delete(0, tk.END)
        self.entrada_telefone.delete(0, tk.END)
        self.entrada_equipamento.delete(0, tk.END)
        self.entrada_marca_modelo.delete(0, tk.END)
        self.entrada_valor.delete(0, tk.END)
        self.entrada_descricao.delete("1.0", tk.END)
        self.mostrar_mensagem("Campos limpos.")

    def cadastrar_os(self) -> None:
        cliente = self.entrada_cliente.get().strip()
        telefone = self.entrada_telefone.get().strip()
        equipamento = self.entrada_equipamento.get().strip()
        marca_modelo = self.entrada_marca_modelo.get().strip()
        descricao = self.entrada_descricao.get("1.0", tk.END).strip()
        texto_valor = self.entrada_valor.get().strip().replace("R$", "").replace(" ", "")
        if "," in texto_valor:
            texto_valor = texto_valor.replace(".", "").replace(",", ".")

        if not all((cliente, telefone, equipamento, marca_modelo, descricao, texto_valor)):
            self.mostrar_mensagem("Todos os campos são obrigatórios.", erro=True)
            return

        try:
            valor = float(texto_valor)
            if valor < 0:
                raise ValueError
        except ValueError:
            self.mostrar_mensagem("Informe um valor numérico não negativo.", erro=True)
            return

        nova_os = OrdemServico(
            numero=self.proximo_numero,
            cliente=cliente,
            telefone=telefone,
            equipamento=equipamento,
            marca_modelo=marca_modelo,
            descricao=descricao,
            valor=valor,
        )
        self.ordens.append(nova_os)
        self.proximo_numero += 1

        self.limpar_formulario()
        self._atualizar_interface()
        self.mostrar_mensagem(f"OS {nova_os.numero:03d} cadastrada com sucesso!")

    def buscar_ordem(self, numero: int) -> OrdemServico | None:
        for ordem in self.ordens:
            if ordem.numero == numero:
                return ordem
        return None

    def pesquisar_os(self) -> None:
        termo = self.entrada_pesquisa.get().strip()
        if not termo:
            self.mostrar_mensagem("Informe um nome ou número da OS.", erro=True)
            return

        resultados: list[OrdemServico] = []
        if termo.isdigit():
            numero = int(termo)
            ordem = self.buscar_ordem(numero)
            if ordem:
                resultados.append(ordem)
        if not resultados:
            termo_lower = termo.lower()
            resultados = [
                ordem for ordem in self.ordens
                if termo_lower in ordem.cliente.lower()
            ]

        if not resultados:
            self._limpar_tabela()
            self.mostrar_mensagem("Nenhuma ordem de serviço encontrada.", erro=True)
            return

        self._preencher_tabela(resultados)
        self.mostrar_mensagem(f"Pesquisa concluída: {len(resultados)} registro(s).")

    def listar_todas(self) -> None:
        self.entrada_pesquisa.delete(0, tk.END)
        self._preencher_tabela(self.ordens)
        if self.ordens:
            self.mostrar_mensagem("Todas as ordens de serviço foram listadas.")
        else:
            self.mostrar_mensagem("Não há ordens de serviço cadastradas.", erro=True)

    def alterar_situacao(self) -> None:
        numero = self._ler_numero_operacao()
        if numero is None:
            return
        nova_situacao = self.entrada_situacao.get().strip()
        if not nova_situacao:
            self.mostrar_mensagem("Selecione a nova situação.", erro=True)
            return

        ordem = self.buscar_ordem(numero)
        if ordem is None:
            self.mostrar_mensagem(f"OS {numero:03d} não encontrada.", erro=True)
            return

        try:
            if nova_situacao == "Cancelada":
                self._cancelar_ordem(ordem)
                return
            ordem.alterar_situacao(nova_situacao)
        except ValueError as erro:
            self.mostrar_mensagem(str(erro), erro=True)
            return

        self._atualizar_interface()
        self.mostrar_mensagem(f"Situação da OS {numero:03d} alterada para {nova_situacao}.")

    def cancelar_os(self) -> None:
        numero = self._ler_numero_operacao()
        if numero is None:
            return
        ordem = self.buscar_ordem(numero)
        if ordem is None:
            self.mostrar_mensagem(f"OS {numero:03d} não encontrada.", erro=True)
            return
        self._cancelar_ordem(ordem)

    def _cancelar_ordem(
        self,
        ordem: OrdemServico,
        janela: tk.Toplevel | None = None,
    ) -> None:
        if ordem.situacao == "Cancelada":
            self.mostrar_mensagem(f"OS {ordem.numero:03d} já está cancelada.", erro=True)
            return
        if not messagebox.askyesno(
            "Cancelar ordem de serviço",
            f"Deseja cancelar a OS {ordem.numero:03d}?",
            parent=janela or self.janela,
        ):
            return

        try:
            ordem.alterar_situacao("Cancelada")
        except ValueError as erro:
            self.mostrar_mensagem(str(erro), erro=True)
            return

        self._atualizar_interface()
        self.mostrar_mensagem(f"OS {ordem.numero:03d} cancelada.")

        if janela is not None:
            janela.destroy()

    def _ordem_selecionada(self) -> OrdemServico | None:
        selecao = self.tabela.selection()
        if not selecao:
            return None
        return self.buscar_ordem(int(selecao[0]))

    def editar_os_selecionada(self) -> None:
        ordem = self._ordem_selecionada()
        if ordem is None:
            self.mostrar_mensagem("Selecione uma ordem de serviço para editar.", erro=True)
            return
        self.abrir_editor_os(ordem)

    def cancelar_os_selecionada(self) -> None:
        ordem = self._ordem_selecionada()
        if ordem is None:
            self.mostrar_mensagem("Selecione uma ordem de serviço para cancelar.", erro=True)
            return
        self._cancelar_ordem(ordem)

    def _abrir_editor_por_duplo_clique(self, evento: tk.Event) -> None:
        item = self.tabela.identify_row(evento.y)
        if not item:
            return
        self.tabela.selection_set(item)
        ordem = self.buscar_ordem(int(item))
        if ordem is not None:
            self.abrir_editor_os(ordem)

    def abrir_editor_os(self, ordem: OrdemServico) -> None:
        editor = tk.Toplevel(self.janela)
        editor.title(f"Editar OS {ordem.numero:03d}")
        editor.transient(self.janela)
        editor.geometry("620x520")
        editor.minsize(520, 460)

        formulario = ttk.Frame(editor, padding=16)
        formulario.pack(fill="both", expand=True)
        formulario.columnconfigure(1, weight=1)
        formulario.columnconfigure(3, weight=1)

        cliente = ttk.Entry(formulario)
        telefone = ttk.Entry(formulario)
        equipamento = ttk.Entry(formulario)
        marca_modelo = ttk.Entry(formulario)
        valor = ttk.Entry(formulario)
        situacao = ttk.Combobox(
            formulario,
            values=list(OrdemServico.SITUACOES_VALIDAS),
            state="readonly",
        )

        ttk.Label(formulario, text="Nº da OS:").grid(
            row=0, column=0, sticky="w", padx=5, pady=7
        )
        ttk.Label(
            formulario,
            text=f"{ordem.numero:03d}",
            font=("Arial", 10, "bold"),
        ).grid(row=0, column=1, sticky="w", padx=5, pady=7)

        campos = (
            ("Cliente", cliente, 0, 2),
            ("Telefone", telefone, 1, 0),
            ("Equipamento", equipamento, 1, 2),
            ("Marca/Modelo", marca_modelo, 2, 0),
            ("Valor (R$)", valor, 2, 2),
        )
        for texto, entrada, linha, coluna in campos:
            ttk.Label(formulario, text=texto + ":").grid(
                row=linha, column=coluna, sticky="w", padx=5, pady=7
            )
            entrada.grid(row=linha, column=coluna + 1, sticky="ew", padx=5, pady=7)

        ttk.Label(formulario, text="Situação:").grid(
            row=3, column=0, sticky="w", padx=5, pady=7
        )
        situacao.grid(row=3, column=1, columnspan=3, sticky="ew", padx=5, pady=7)

        ttk.Label(formulario, text="Descrição do problema:").grid(
            row=4, column=0, columnspan=4, sticky="w", padx=5, pady=(12, 4)
        )
        descricao = tk.Text(formulario, height=8, wrap="word")
        descricao.grid(row=5, column=0, columnspan=4, sticky="nsew", padx=5, pady=5)
        formulario.rowconfigure(5, weight=1)

        cliente.insert(0, ordem.cliente)
        telefone.insert(0, ordem.telefone)
        equipamento.insert(0, ordem.equipamento)
        marca_modelo.insert(0, ordem.marca_modelo)
        valor.insert(0, f"{ordem.valor:.2f}".replace(".", ","))
        situacao.set(ordem.situacao)
        descricao.insert("1.0", ordem.descricao)

        def salvar() -> None:
            texto_valor = valor.get().strip().replace("R$", "").replace(" ", "")
            if "," in texto_valor:
                texto_valor = texto_valor.replace(".", "").replace(",", ".")

            dados = (
                cliente.get().strip(),
                telefone.get().strip(),
                equipamento.get().strip(),
                marca_modelo.get().strip(),
                descricao.get("1.0", tk.END).strip(),
                texto_valor,
                situacao.get().strip(),
            )
            if not all(dados):
                self.mostrar_mensagem("Todos os campos são obrigatórios.", erro=True)
                return

            if dados[6] == "Cancelada" and ordem.situacao != "Cancelada":
                if not messagebox.askyesno(
                    "Cancelar ordem de serviço",
                    f"Deseja cancelar a OS {ordem.numero:03d}?",
                    parent=editor,
                ):
                    return

            try:
                novo_valor = float(texto_valor)
                if novo_valor < 0:
                    raise ValueError
                ordem.alterar_situacao(dados[6])
            except ValueError:
                self.mostrar_mensagem(
                    "Informe um valor não negativo e uma situação válida.",
                    erro=True,
                )
                return

            ordem.cliente = dados[0]
            ordem.telefone = dados[1]
            ordem.equipamento = dados[2]
            ordem.marca_modelo = dados[3]
            ordem.descricao = dados[4]
            ordem.valor = novo_valor
            self._atualizar_interface()
            self.mostrar_mensagem(f"OS {ordem.numero:03d} atualizada com sucesso.")
            editor.destroy()

        botoes = ttk.Frame(formulario)
        botoes.grid(row=6, column=0, columnspan=4, sticky="ew", pady=(12, 0))
        ttk.Button(botoes, text="Salvar alterações", command=salvar).pack(side="left", padx=5)
        ttk.Button(
            botoes,
            text="Cancelar OS",
            command=lambda: self._cancelar_ordem(ordem, editor),
        ).pack(side="left", padx=5)
        ttk.Button(botoes, text="Cancelar", command=editor.destroy).pack(side="right", padx=5)
        editor.grab_set()

    def _ler_numero_operacao(self) -> int | None:
        texto = self.entrada_numero_operacao.get().strip()
        if not texto.isdigit():
            self.mostrar_mensagem("Informe um número válido da OS.", erro=True)
            return None
        return int(texto)

    def _limpar_tabela(self) -> None:
        for item in self.tabela.get_children():
            self.tabela.delete(item)

    def _preencher_tabela(self, ordens: list[OrdemServico]) -> None:
        self._limpar_tabela()
        for ordem in sorted(ordens, key=lambda item: item.numero):
            tags = ("cancelada",) if ordem.situacao == "Cancelada" else ()
            self.tabela.insert(
                "",
                tk.END,
                iid=str(ordem.numero),
                values=(
                    f"{ordem.numero:03d}",
                    ordem.cliente,
                    ordem.equipamento,
                    ordem.situacao,
                    f"R$ {ordem.valor:.2f}".replace(".", ","),
                ),
                tags=tags,
            )

    def _atualizar_indicadores(self) -> None:
        total = len(self.ordens)
        pendentes = sum(ordem.situacao == "Pendente" for ordem in self.ordens)
        andamento = sum(ordem.situacao == "Em andamento" for ordem in self.ordens)
        concluidos = sum(ordem.situacao == "Concluído" for ordem in self.ordens)
        entregues = sum(ordem.situacao == "Entregue" for ordem in self.ordens)
        canceladas = sum(ordem.situacao == "Cancelada" for ordem in self.ordens)
        valor_total = sum(ordem.valor for ordem in self.ordens)
        valor_finalizados = sum(
            ordem.valor for ordem in self.ordens
            if ordem.situacao in ("Concluído", "Entregue")
        )

        texto = (
            f"Total: {total}  |  Pendentes: {pendentes}  |  Em andamento: {andamento}  |  "
            f"Concluídos: {concluidos}\n"
            f"Entregues: {entregues}  |  Canceladas: {canceladas}\n"
            f"Valor total: R$ {valor_total:.2f}  |  Concluídos e entregues: R$ {valor_finalizados:.2f}"
        ).replace(".", ",")
        self.label_indicadores.config(text=texto)

    def _atualizar_interface(self) -> None:
        self._preencher_tabela(self.ordens)
        self._atualizar_indicadores()


if __name__ == "__main__":
    app = tk.Tk()
    try:
        SistemaGerenciamentoAssistencia(app)
    except sqlite3.Error as erro:
        messagebox.showerror(
            "Erro de armazenamento",
            f"Não foi possível iniciar o sistema de contas: {erro}",
            parent=app,
        )
        app.destroy()
        raise
    app.mainloop()
