# InfoTech - Sistema de Gerenciamento de Assistência Técnica

Sistema desktop em Python e Tkinter para cadastrar, pesquisar, listar, editar e cancelar ordens de serviço.

## Integrantes

- Valdir
- Tatson Oliveira Jácomo
- Melissa Siduoski Dutra
- Aluno 4

## Funcionalidades

- Cadastro automático de ordens de serviço iniciadas como Pendentes.
- Pesquisa por número da OS ou nome do cliente.
- Alteração entre Pendente, Em andamento, Concluído, Entregue e Cancelada.
- Edição dos dados da OS, incluindo cliente, telefone, equipamento, marca/modelo, descrição, valor e situação. O número da OS não pode ser alterado após a criação.
- Abertura da tela de edição por duplo clique na ordem da lista.
- Tabela com barra de rolagem própria, independente da tela principal.
- Cancelamento de ordens com confirmação. Ordens canceladas permanecem na lista, identificadas pelo status e destacadas em cinza.
- Login com usuário e senha, criação inicial de conta como usuário ou administrador e senhas protegidas por hash.
- Sem administradores, cada usuário pode alterar/remover a própria conta. Se houver administrador, somente administradores podem criar, editar e remover contas.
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
- `auth.py`: autenticação e armazenamento local das contas.
- `models.py`: classe `OrdemServico`.
- `requirements.txt`: dependências do projeto.

As contas ficam em um banco SQLite local no diretório de dados do usuário (`%LOCALAPPDATA%\HelpYouOut` no Windows). Na primeira execução, o sistema solicita a criação da primeira conta. As senhas devem ter pelo menos 8 caracteres e são armazenadas com hash e salt.

Os testes podem ser executados com `python -m unittest discover`.
