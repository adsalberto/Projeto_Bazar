# Apresentação do Projeto Bazar

## Visão geral
O sistema foi desenvolvido com uma abordagem de arquitetura em camadas, separando responsabilidades entre interface gráfica, regras de negócio e persistência de dados. A interface foi implementada em `app.py`, a persistência em `banco.py` e a modelagem dos objetos em `modelos.py`.

A estrutura principal do sistema é centrada na classe `AplicacaoBazar`, responsável por manter o estado geral da aplicação, como o usuário autenticado, o carrinho de compras e os dados da meta de arrecadação. Essa centralização permite uma gestão mais consistente do estado da aplicação e facilita a sincronização entre as abas e os componentes visuais.

## Conceitos aplicados

### 1. Organização em camadas
- `app.py`: interface gráfica e controle da aplicação
- `banco.py`: persistência, autenticação e operações no SQLite
- `modelos.py`: representação do domínio do bazar

### 2. Herança e polimorfismo
A estrutura de itens do bazar foi modelada por meio da classe base `ItemBazar`, com especializações em:
- `Roupa`
- `Artesanato`
- `ProdutoGeral`

Cada tipo possui comportamento próprio para o cálculo do preço final, demonstrando o uso de herança e polimorfismo.

### 3. Coesão e coerência interna
Durante o desenvolvimento, foram feitas melhorias importantes para reduzir redundância e manter a lógica mais organizada. Trechos repetidos foram centralizados em métodos auxiliares, como:
- `limpar_container()`
- `obter_total_carrinho()`
- `resetar_formulario_produto()`

Essa padronização melhorou a coesão visual e reduziu a duplicação de código, tornando o sistema mais fácil de manter.

## Melhorias realizadas

### Segurança
Foi implementada a autenticação com hash seguro usando `PBKDF2-HMAC-SHA256` para armazenar as senhas. Isso evitou o uso de texto puro no banco e aumentou significativamente a segurança do sistema. A validação da senha foi ajustada para comparar o hash armazenado em vez de comparar strings diretas.

### Integridade de dados
A venda de múltiplos itens passou a ser realizada em uma transação explícita. Isso garante que a operação só seja confirmada se todos os passos forem bem-sucedidos, evitando inconsistências no banco em caso de falha.

### Coerência visual e lógica
A barra de progresso da meta beneficente foi ajustada para manter valores entre 0 e 1, evitando problemas quando a meta está zerada ou quando o valor arrecadado ultrapassa a meta.

## Resultado
O projeto ficou mais organizado, mais seguro e mais coerente internamente. A arquitetura foi melhorada, a manutenção ficou mais simples e a aplicação passou a apresentar melhor qualidade técnica e de apresentação.

## Conclusão
O sistema evoluiu de um protótipo funcional para uma estrutura mais profissional, com melhor organização, maior segurança e melhor consistência. As mudanças realizadas reforçaram o uso de boas práticas de desenvolvimento e facilitaram a explicação do projeto ao docente, especialmente no que diz respeito a arquitetura em camadas, orientação a objetos e segurança da aplicação.
