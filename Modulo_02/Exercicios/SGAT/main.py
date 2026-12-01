import tkinter as tk
from tkinter import ttk

from models import OrdemServico


class SistemaGerenciamentoAssistencia:
    def __init__(self, janela: tk.Tk) -> None:
        self.janela = janela
        self.janela.title("InfoTech - Gerenciamento de Ordens de Serviço")
        self.janela.geometry("980x820")
        self.janela.minsize(820, 620)

        self.ordens: list[OrdemServico] = []
        self.proximo_numero = 1

        self._criar_interface()
        self._atualizar_interface()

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

        titulo = ttk.Label(
            principal,
            text="INFOTECH - ASSISTÊNCIA TÉCNICA",
            font=("Arial", 16, "bold"),
        )
        titulo.pack(pady=(0, 10))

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
        self.tabela = ttk.Treeview(consulta, columns=colunas, show="headings", height=8)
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
        self.tabela.pack(fill="both", expand=True, pady=8)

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
        ttk.Button(operacoes, text="Remover OS", command=self.remover_os).pack(side="left", padx=5)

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
            ordem.alterar_situacao(nova_situacao)
        except ValueError as erro:
            self.mostrar_mensagem(str(erro), erro=True)
            return

        self._atualizar_interface()
        self.mostrar_mensagem(f"Situação da OS {numero:03d} alterada para {nova_situacao}.")

    def remover_os(self) -> None:
        numero = self._ler_numero_operacao()
        if numero is None:
            return
        ordem = self.buscar_ordem(numero)
        if ordem is None:
            self.mostrar_mensagem(f"OS {numero:03d} não encontrada.", erro=True)
            return

        self.ordens.remove(ordem)
        self._atualizar_interface()
        self.mostrar_mensagem(f"OS {numero:03d} removida com sucesso!")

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
        for ordem in ordens:
            self.tabela.insert(
                "",
                tk.END,
                values=(
                    f"{ordem.numero:03d}",
                    ordem.cliente,
                    ordem.equipamento,
                    ordem.situacao,
                    f"R$ {ordem.valor:.2f}".replace(".", ","),
                ),
            )

    def _atualizar_indicadores(self) -> None:
        total = len(self.ordens)
        pendentes = sum(ordem.situacao == "Pendente" for ordem in self.ordens)
        andamento = sum(ordem.situacao == "Em andamento" for ordem in self.ordens)
        concluidos = sum(ordem.situacao == "Concluído" for ordem in self.ordens)
        entregues = sum(ordem.situacao == "Entregue" for ordem in self.ordens)
        valor_total = sum(ordem.valor for ordem in self.ordens)
        valor_finalizados = sum(
            ordem.valor for ordem in self.ordens
            if ordem.situacao in ("Concluído", "Entregue")
        )

        texto = (
            f"Total: {total}  |  Pendentes: {pendentes}  |  Em andamento: {andamento}  |  "
            f"Concluídos: {concluidos}  |  Entregues: {entregues}\n"
            f"Valor total: R$ {valor_total:.2f}  |  Concluídos e entregues: R$ {valor_finalizados:.2f}"
        ).replace(".", ",")
        self.label_indicadores.config(text=texto)

    def _atualizar_interface(self) -> None:
        self._preencher_tabela(self.ordens)
        self._atualizar_indicadores()


if __name__ == "__main__":
    app = tk.Tk()
    SistemaGerenciamentoAssistencia(app)
    app.mainloop()
