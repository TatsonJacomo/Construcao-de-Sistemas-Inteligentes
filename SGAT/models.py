class OrdemServico:
    """Representa uma ordem de serviço da assistência técnica."""

    SITUACOES_VALIDAS = (
        "Pendente",
        "Em andamento",
        "Concluído",
        "Entregue",
        "Cancelada",
    )

    def __init__(
        self,
        numero: int,
        cliente: str,
        telefone: str,
        equipamento: str,
        marca_modelo: str,
        descricao: str,
        valor: float,
        situacao: str = "Pendente",
    ) -> None:
        self.numero = numero
        self.cliente = cliente
        self.telefone = telefone
        self.equipamento = equipamento
        self.marca_modelo = marca_modelo
        self.descricao = descricao
        self.valor = valor
        self.situacao = situacao

    def alterar_situacao(self, nova_situacao: str) -> None:
        if nova_situacao not in self.SITUACOES_VALIDAS:
            raise ValueError("Situação inválida.")
        self.situacao = nova_situacao

    def exibir_informacoes(self) -> str:
        return (
            f"OS {self.numero:03d} | Cliente: {self.cliente} | "
            f"Telefone: {self.telefone} | Equipamento: {self.equipamento} | "
            f"Marca/Modelo: {self.marca_modelo} | Problema: {self.descricao} | "
            f"Valor: R$ {self.valor:.2f} | Situação: {self.situacao}"
        )
