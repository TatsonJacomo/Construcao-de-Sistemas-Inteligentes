# InfoTech - Sistema de Gerenciamento de Assistência Técnica

Sistema desktop em Python e Tkinter para cadastrar, pesquisar, listar, alterar e remover ordens de serviço.

## Integrantes

- Aluno 1
- Aluno 2
- Aluno 3
- Aluno 4

## Funcionalidades

- Cadastro automático de ordens de serviço iniciadas como Pendentes.
- Pesquisa por número da OS ou nome do cliente.
- Alteração entre Pendente, Em andamento, Concluído e Entregue.
- Remoção de ordens sem reutilização do número.
- Validação dos campos e do valor do serviço.
- Indicadores de quantidade e valores concluídos ou entregues.

## Pré-requisitos

- Python 3.10 ou superior.
- Tkinter disponível no Python instalado.

## Configuração e execução

No Windows, dentro da pasta `SGAT`:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python main.py
```

Não há dependências externas; o `requirements.txt` pode permanecer vazio.

## Estrutura

- `main.py`: interface gráfica e funcionalidades.
- `models.py`: classe `OrdemServico`.
- `requirements.txt`: dependências do projeto.
