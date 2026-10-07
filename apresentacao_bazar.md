# Apresentação do Projeto Bazar

## Visão geral
O sistema foi desenvolvido com uma abordagem de arquitetura em camadas, separando responsabilidades entre interface gráfica, regras de negócio e persistência de dados. A aplicação está organizada em arquivos distintos conforme a função de cada parte:

- `app.py`: camada de interface gráfica e controle da aplicação
- `banco.py`: camada de acesso a dados, autenticação, migração e transações no SQLite
- `modelos.py`: camada de domínio, com definição das classes e regras de negócio

O projeto em questão representa uma solução prática para a gestão de um bazar beneficente, com foco em vendas, controle de estoque, autenticação de usuários, cadastro de produtos e acompanhamento financeiro por meta de arrecadação.

## Estrutura do sistema e uso de containers
A interface foi desenvolvida com `CustomTkinter`, e o uso de containers é um conceito importante para demonstrar a organização visual e a modularização da aplicação. Em vez de escrever todos os elementos diretamente na janela principal, o código separa os elementos em blocos lógicos, chamados de containers.

### Containers principais utilizados
No arquivo `app.py`, o interface usa vários containers para organizar os elementos principais, como:

- `TelaLogin`: container principal da tela de autenticação
- `self.sidebar`: container lateral para menu, logo e meta financeira
- `self.main_container`: container principal da área da aplicação após o login
- `self.tabview`: container de abas (`Caixa`, `Cadastro`, `Funcionários`, `Histórico`, `Configurações`)
- `self.scroll_produtos`: container rolável para exibir itens disponíveis
- `self.scroll_carrinho`: container rolável para listar produtos no carrinho
- `frame_checkout`: container responsável pela área de confirmação de pagamento
- `frame_logo_btn`: container do campo de seleção de logotipo
- `frame_meta_card`: container do card da meta financeira
- `frame_credito` e `frame_dinheiro`: containers dinâmicos para diferentes formas de pagamento

Esses containers permitem organizar melhor a interface, reutilizar componentes, facilitar a manutenção do código e melhorar a legibilidade da aplicação. Esse conceito está diretamente relacionado ao uso de layout e composição visual em interfaces gráficas.

## Conceitos aplicados na sala de aula

### 1. Arquitetura em camadas
A divisão do sistema em três camadas reforça o aprendizado de organização de software:

- camada de apresentação: `app.py`
- camada de dados: `banco.py`
- camada de modelagem: `modelos.py`

Essa abordagem facilita manutenção, testes e entendimento do sistema, porque cada parte do código tem uma responsabilidade bem definida.

### 2. Herança e polimorfismo
A estrutura de itens do bazar foi modelada por meio da classe base `ItemBazar`, com especializações em:

- `Roupa`
- `Artesanato`
- `ProdutoGeral`

Cada tipo possui comportamento próprio para o cálculo do preço final. Isso exemplifica muito bem os conceitos de herança e polimorfismo, porque todas as classes compartilham a mesma interface, mas implementam regras diferentes para a mesma operação.

### 3. Encapsulamento e organização de estados
A classe `AplicacaoBazar` centraliza o estado da aplicação, como:

- usuário autenticado
- carrinho de compras
- meta de arrecadação
- caminho do logotipo
- itens em exibição

Esse padrão torna o sistema mais coerente, porque todas as alterações relevantes são controladas por um único ponto. Além disso, a aplicação usa métodos auxiliares, como:

- `limpar_container()`
- `obter_total_carrinho()`
- `resetar_formulario_produto()`

Esses métodos evitam duplicação de código, aumentam a consistência da interface e demonstram a importância de encapsular comportamento repetido.

### 4. Persistência e transações
A persistência foi implementada em SQLite por meio do módulo `banco.py`. Esse módulo inclui:

- criação de tabelas
- migração de estrutura do banco
- autenticação com senhas seguras
- cadastro de produtos
- registro de vendas
- atualização do estoque

A operação de venda de múltiplos itens foi encapsulada em transação explícita, o que mostra o uso de integridade de dados em banco de dados. Esse conceito é muito valorizado em sala de aula, pois representa o cuidado com consistência e confiabilidade da informação.

### 5. Validação e tratamento de erros
A aplicação realiza validações de entrada em pontos importantes, como:

- preço do produto
- valores de pagamento
- login e senha
- configuração da meta
- preenchimento de campos obrigatórios

Essas validações reduzem falhas e melhoram a experiência do usuário, além de mostrar a aplicação de boas práticas de desenvolvimento em software.

## Melhorias realizadas e coerência do projeto

### Segurança
Foi implementada a autenticação com hash seguro usando `PBKDF2-HMAC-SHA256` para armazenar as senhas. Isso evita o uso de texto puro no banco e reduz significativamente o risco em caso de vazamento de dados.

### Integridade de dados
A venda de múltiplos itens passou a ser realizada em uma transação explícita. Isso garante que a operação só seja confirmada se todos os passos forem concluídos corretamente. Se houver erro, a operação é revertida para manter a consistência do banco.

### Coesão e manutenção
Trechos repetidos foram centralizados para reduzir redundância, melhorar a leitura do código e diminuir erros de inconsistência visual. A interface e a lógica passaram a seguir um critério mais uniforme de atualização, o que reforça a coesão do projeto.

### Coerência visual e lógica
A barra de progresso da meta beneficente foi ajustada para manter valores entre 0 e 1, evitando problemas quando a meta está zerada ou quando o valor arrecadado ultrapassa o objetivo.

## Conclusão
O projeto evoluiu de uma solução funcional para uma estrutura mais profissional, com melhor organização, maior segurança, maior consistência e melhor aplicabilidade dos conceitos ensinados em sala de aula. A combinação entre `CustomTkinter`, `SQLite`, orientação a objetos e organização em containers mostra que o sistema não é apenas funcional, mas também reflete boas práticas de desenvolvimento.

A aplicação demonstra o uso de:

- modularização
- encapsulamento
- herança
- polimorfismo
- persistência em banco de dados
- tratamento de erros
- validação de regras de negócio
- organização visual por containers

Esses elementos são fundamentais para a apresentação ao docente, pois mostram que o trabalho foi pensado não apenas como um sistema operacional, mas como um projeto com estrutura e fundamentos de engenharia de software.

## Observação final
Este projeto foi refinado para apresentar uma visão clara e objetiva de como os conceitos estudados em aula foram aplicados no desenvolvimento do software. Caso seja necessário, o texto pode ser adaptado para uma apresentação oral, slide, relatório ou explicação em linguagem mais técnica ou didática, de acordo com o perfil do professor.
