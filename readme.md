# Projeto para tarefa do módulo 3 da Especialização de Ciência de Dados no Futebol da Footure

Este projeto tem como objetivo realizar uma análise detalhada dos jogadores de uma liga de futebol, identificando os melhores atletas com base em uma métrica personalizada criada durante o curso de especialização. A análise é apresentada em relatórios gerados automaticamente, contendo dados estatísticos e gráficos que auxiliam na avaliação do desempenho dos jogadores.

Um relatório que seria o modelo ideal, e que foi usado para apresentar o trabalho pode ser encontrado na pasta reports. Esse relatório é idêntico ao gerado pelo projeto, tendo como alterações principais a adição métrica usada para fazer o trabalho e a análise desses jogadores que figuraram entre os três melhores baseados na métrica.
Caso queira ver os plots com a melhor qualidade possível, eles se encontram em temp/plots.
Eles não são deletados justamente no caso de a qualidade dos que foram inseridos no PDF não estarem boas.

É possível gerar relatórios com base nos dados encontrados na pasta data.
Caso queira ver de uma das ligas em especifico, basta mudar as siglas no arquivo settings.yml

- Bundesliga (GER)
- Ligue 1 (FRA)
- La Liga (ESP)
- Premier League(ENG)

## Funcionalidades

- **Geração de Relatórios**: O projeto cria relatórios no formato PDF que incluem:
  - Estatísticas básicas dos jogadores, como gols, assistências e passes-chave.
  - Comparações visuais entre os melhores jogadores utilizando gráficos de radar.
  - Listagem dos 20 jogadores com melhores participações ofensivas, ordenados pela métrica personalizada.
- **Visualizações**: Gráficos e tabelas são gerados para facilitar a interpretação dos dados.
- **Automação**: Todo o processo de análise e geração de relatórios é automatizado, permitindo a análise de diferentes temporadas e ligas.

## Limitações

Os relatórios gerados não incluem uma "breve explicação" textual sobre os jogadores, focando apenas nos dados e visualizações.

## Estrutura do Relatório

Os relatórios seguem o formato encontrado na pasta `temp/reports`, com os seguintes elementos principais:

1. **Cabeçalho**: Nome da liga, temporada e logotipo.
2. **Estatísticas Básicas**: Destaques como artilheiro, líder de assistências e jogador com mais passes-chave.
3. **Gráficos de Comparação**: Radar comparativo entre os melhores jogadores.
4. **Tabela Top 20**: Lista dos 20 melhores jogadores com base na métrica personalizada.

## Requisitos

- Python 3.12 ou superior
- Dependências listadas no arquivo `requirements.txt`
- É possível encontrar o [Logger](https://github.com/iago-barbosa19/logger/tree/1.0) na pasta dependencies, para instalação da dependencia, ou no meu GitHub caso queira checar o código. Mas sinta-se a vontade para retirar as linhas de log, ou substituir pelo logging.

## Como Executar

1. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   pip install ./dependencies/logger-1.0-py3-none-any.whl

2. Execute com o Python normalmente:

    ```bash
    python main.py
