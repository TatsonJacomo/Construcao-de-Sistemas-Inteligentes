import unittest

from models import OrdemServico


class OrdemServicoTests(unittest.TestCase):
    def test_cancelada_is_a_valid_service_order_situation(self) -> None:
        ordem = OrdemServico(
            numero=1,
            cliente="Cliente",
            telefone="11999999999",
            equipamento="Notebook",
            marca_modelo="Marca Modelo",
            descricao="Não liga",
            valor=100.0,
        )

        ordem.alterar_situacao("Cancelada")

        self.assertEqual(ordem.situacao, "Cancelada")


if __name__ == "__main__":
    unittest.main()
