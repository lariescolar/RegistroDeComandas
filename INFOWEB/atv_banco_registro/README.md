# Sistema de Comandas de Restaurante — Projeto de Dados Final

## Identificação do grupo

- **Integrantes:** Lucas Barbosa de Lima, Larissa Beatriz Teixeira de Sousa, Vitória Vale Oliveira
- **Turma:** 2V - INFOWEB
- **Estudo de caso:** sistema de controle de mesas, atendimentos, pedidos, produtos e pagamentos de um restaurante, com registro de comandas.
- **Repositório do projeto:** https://github.com/lariescolar/RegistroDeComandas
- **Branch desta entrega:** `projeto-dados-final`
- **Relatório completo (PDF):** [relatorios.pdf](relatorios.pdf)

## Descrição

O sistema registra o funcionamento de um restaurante: as mesas, os garçons, o cardápio (organizado em categorias), os atendimentos (comandas) abertos em cada mesa, os pedidos feitos em cada atendimento e os pagamentos recebidos.

Nesta etapa, o banco de dados da versão anterior foi **avaliado e evoluído**. O modelo original não guardava datas, não tinha status detalhados, não classificava os produtos, não identificava quem atendeu a mesa e não preservava o histórico dos pedidos. Essas lacunas impediam consultas por período e relatórios gerenciais. As mudanças e suas justificativas estão no [relatorios.pdf](relatorios.pdf) e resumidas abaixo.

## Diagrama Entidade-Relacionamento (atualizado)

```mermaid
erDiagram
    CATEGORIA ||--o{ PRODUTO : classifica
    GARCOM ||--o{ ATENDIMENTO : atende
    MESA ||--o{ ATENDIMENTO : possui
    ATENDIMENTO ||--o{ PEDIDO : registra
    PRODUTO ||--o{ PEDIDO : compoe
    ATENDIMENTO ||--o{ PAGAMENTO : recebe
    PEDIDO ||--o{ HISTORICO_PEDIDO : tem

    CATEGORIA {
        int id PK
        string nome UK
        string descricao
    }

    GARCOM {
        int id PK
        string nome
        date data_admissao
    }

    MESA {
        int numero PK
        bool ocupada
    }

    PRODUTO {
        int codigo PK
        string nome UK
        int categoria_id FK
        decimal preco
        bool disponivel
    }

    ATENDIMENTO {
        int id PK
        int mesa_numero FK
        int garcom_id FK
        string status
        datetime data_abertura
        datetime data_fechamento
        decimal total
        decimal total_pago
        decimal saldo
    }

    PEDIDO {
        int id PK
        int atendimento_id FK
        int produto_codigo FK
        int quantidade
        decimal valor
        string status
        datetime data_hora
    }

    PAGAMENTO {
        int id PK
        int atendimento_id FK
        decimal valor
        string forma_pagamento
        datetime data_hora
    }

    HISTORICO_PEDIDO {
        int id PK
        int pedido_id FK
        string status_anterior
        string status_novo
        datetime data_hora
    }
```

Se o diagrama acima não for exibido, use a imagem [der.png](der.png).

## O que mudou em relação à versão anterior

| Alteração | Motivo |
|---|---|
| Nova tabela `categoria` e coluna `produto.categoria_id` | Classificar o cardápio e permitir relatórios por categoria. |
| Nova tabela `garcom` e coluna `atendimento.garcom_id` | Saber quem atendeu cada comanda e medir o desempenho. |
| `atendimento.data_abertura` e `data_fechamento` | Consultar atendimentos por período e calcular o tempo de permanência. |
| `atendimento.status` (`aberto`, `encerrado`, `cancelado`) no lugar de `encerrado` | O campo booleano não distinguia um atendimento encerrado de um cancelado. |
| `pedido.data_hora` e `pedido.status` (`pendente`, `preparando`, `entregue`, `cancelado`) | Acompanhar a situação de cada pedido e consultar vendas por período. |
| `pagamento.data_hora` e `pagamento.forma_pagamento` | Calcular o faturamento por período e por forma de pagamento. |
| Nova tabela `historico_pedido` | Preservar cada mudança de status dos pedidos, com data e hora, para consultas históricas. |

## Banco de dados

- **SGBD:** MySQL 8.0.16 ou superior.
- **Nome do banco:** `restaurante_comandas`.
- **Quantidade de tabelas:** 8 (`categoria`, `garcom`, `mesa`, `produto`, `atendimento`, `pedido`, `pagamento` e `historico_pedido`).
- **Quantidade de registros de teste:** 5.953.

### Principais relacionamentos

- Uma categoria classifica vários produtos; cada produto pertence a uma categoria.
- Uma mesa pode possuir vários atendimentos ao longo do tempo; cada atendimento está vinculado a uma mesa.
- Um garçom atende vários atendimentos; cada atendimento tem um garçom responsável.
- Um atendimento registra vários pedidos; cada pedido está associado a um produto.
- Um produto pode aparecer em vários pedidos.
- Um atendimento pode receber vários pagamentos.
- Um pedido possui vários eventos no histórico (`historico_pedido`), um para cada mudança de status.

### Integridade e regras

- Todas as tabelas possuem chave primária.
- Chaves estrangeiras garantem que mesas, garçons, categorias, atendimentos, produtos e pedidos referenciados existam.
- O nome do produto e o nome da categoria são únicos.
- Quantidade e valores monetários devem ser positivos; totais e saldos não podem ser negativos.
- `total_pago` não pode superar `total`, e `saldo` deve corresponder à diferença `total - total_pago`.
- Os status e as formas de pagamento aceitam apenas valores previstos (restrições `CHECK`).
- Um atendimento `aberto` não tem `data_fechamento`; um atendimento `encerrado` ou `cancelado` tem `data_fechamento` igual ou posterior à `data_abertura`.
- `DEFAULT` foi definido para o estado inicial da mesa, a disponibilidade do produto, o status dos atendimentos e pedidos, as datas de registro e os valores monetários.
- Exclusões de registros referenciados são restringidas (`ON DELETE RESTRICT`) para preservar o histórico. Alterações nas chaves referenciadas propagam-se (`ON UPDATE CASCADE`).
- Regra de cálculo: `atendimento.total` é a soma dos pedidos que **não** estão cancelados.
- Foi usado `DECIMAL(10,2)` para dinheiro no lugar de `FLOAT`, para evitar erros de precisão.
- Foram criados índices nas colunas de data e de status, usadas nas consultas dos relatórios.

## Massa de dados

O arquivo `database.sql` insere os dados abaixo, totalizando **5.953 registros**:

| Tabela | Registros |
|---|---:|
| `categoria` | 7 |
| `garcom` | 8 |
| `mesa` | 20 |
| `produto` | 50 |
| `atendimento` | 440 |
| `pedido` | 1.241 |
| `pagamento` | 509 |
| `historico_pedido` | 3.678 |
| **Total** | **5.953** |

- Os **1.140 registros da etapa anterior foram preservados** (mesas, produtos, atendimentos, pedidos e pagamentos), com os mesmos identificadores e valores. Apenas os novos atributos foram preenchidos.
- Foram acrescentados 220 atendimentos, 641 pedidos e 259 pagamentos, além das categorias, dos garçons e do histórico dos pedidos.
- Os atendimentos cobrem o período de **03/08/2026 a 22/11/2026**: 417 encerrados, 11 cancelados e 12 em aberto (nas 12 mesas ocupadas).
- Os pedidos incluem os status `entregue` (1.192), `cancelado` (36), `preparando` (7) e `pendente` (6).
- Há pagamentos em `pix`, `cartao_credito`, `cartao_debito` e `dinheiro`, em uma ou duas parcelas por atendimento.
- Os dados são fictícios.

### Uso de Inteligência Artificial

Foi utilizada IA (Claude, da Anthropic) para auxiliar na evolução do modelo e na geração da massa de dados: um script gerou os registros novos a partir dos dados anteriores, com datas, status, categorias e histórico coerentes entre si.

A consistência foi verificada executando o `database.sql` em um MySQL 8.0 vazio e rodando 15 consultas de validação, todas com zero violações: totais e saldos conferem com pedidos e pagamentos, datas dentro do intervalo de cada atendimento, histórico coerente com o status atual dos pedidos, ausência de atendimentos sobrepostos na mesma mesa, mesas ocupadas coerentes com os atendimentos abertos e ausência de chaves estrangeiras órfãs. A lista completa está no [relatorios.pdf](relatorios.pdf).

## Relatórios propostos

Os relatórios completos, com finalidade, dados utilizados, resultado esperado, utilidade, consulta SQL e o resultado obtido com a massa de dados, estão no [relatorios.pdf](relatorios.pdf). As consultas também estão em `relatorios.sql`.

1. **Faturamento mensal por forma de pagamento:** quanto o restaurante recebeu em cada mês e por qual meio.
2. **Top 10 produtos mais vendidos:** quais itens mais saem e quanto rendem, por categoria.
3. **Desempenho dos garçons:** número de atendimentos, faturamento e ticket médio de cada garçom.
4. **Permanência e rotatividade por mesa:** quantos atendimentos cada mesa recebeu e por quanto tempo os clientes permanecem.
5. **Tempo médio de preparo por categoria:** quanto tempo os pedidos levam do registro até a entrega, calculado a partir do histórico.

## Planejamento da versão final em POO

Na disciplina de Programação Orientada a Objetos, o banco será usado como base de persistência de um sistema de comandas. Resumo do escopo (detalhes no [relatorios.pdf](relatorios.pdf)):

- **Classes de domínio:** `Mesa`, `Garcom`, `Categoria`, `Produto`, `Atendimento`, `Pedido`, `Pagamento` e `HistoricoPedido`, espelhando as tabelas e os relacionamentos.
- **Funcionalidades:** cadastro, listagem, consulta, atualização e exclusão de mesas, garçons, categorias e produtos; abertura de atendimento (a mesa passa a ocupada); lançamento de pedidos; mudança de status dos pedidos com registro automático no histórico; cancelamento de pedidos e atendimentos; registro de pagamentos com a forma de pagamento; encerramento do atendimento; consulta do histórico; pesquisa e filtros; geração dos cinco relatórios.
- **Regras de negócio principais:** só se abre atendimento em mesa livre; só se lançam pedidos de produtos disponíveis; o atendimento só é encerrado com saldo zerado; pedidos entregues não são excluídos, apenas cancelados quando permitido; todo registro de status gera um evento de histórico.
- **Fora do escopo desta versão (evolução futura):** controle de estoque, perfis de acesso e login, taxa de serviço e gorjeta, e divisão da conta por pessoa.

## Scripts e arquivos

- **`database.sql`**: cria o banco, as tabelas, as chaves, as restrições e os índices, e insere toda a massa de dados de teste (5.953 registros).
- **`relatorios.sql`**: as cinco consultas dos relatórios, para executar depois do `database.sql`.
- **`relatorios.pdf`**: relatório de evolução do projeto (análise, modificações, DER, massa de dados, relatórios e escopo em POO).
- **`der.png`**: imagem do DER atualizado.
- **`README.md`**: esta documentação.

## Como executar

1. Tenha o MySQL 8.0.16 ou superior (o `CHECK` só é aplicado a partir dessa versão) e um usuário com permissão para criar bancos de dados.
2. Pelo terminal, na pasta do repositório:

   ```bash
   mysql -u root -p < database.sql
   mysql -u root -p < relatorios.sql
   ```

   Ou, no MySQL Workbench (ou outro cliente), abra e execute o arquivo completo `database.sql`, e depois o `relatorios.sql`.
3. O script cria o banco `restaurante_comandas`, as oito tabelas na ordem correta e insere os registros.

O script foi preparado para um banco novo. Ele usa `CREATE DATABASE IF NOT EXISTS`; se já existirem tabelas com esses nomes nesse banco, descomente a linha `DROP DATABASE IF EXISTS restaurante_comandas;` no início do arquivo (ou use um banco limpo) antes de executar.
