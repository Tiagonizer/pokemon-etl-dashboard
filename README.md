# Pokémon ETL + Dashboard

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://pokemon-etl-tiago.streamlit.app/)


Pipeline de dados completo (ETL) com as **9 gerações de Pokémon** (1025 pokémons), alimentando um dashboard interativo para explorar, filtrar e comparar os dados.

![Tela de exploração do dashboard](docs/explorar.png)

## O que o projeto faz

- **Extract:** consome a [PokéAPI](https://pokeapi.co/) e baixa os dados brutos de cada pokémon.
- **Transform:** limpa o JSON aninhado e monta uma tabela com tipos, stats, altura, peso, geração e imagem.
- **Load:** grava o resultado em um banco **SQLite**.
- **Visualize:** um app em **Streamlit** lê o banco e oferece filtros, gráficos e comparação entre pokémons.

```mermaid
flowchart LR
    A[PokéAPI] -->|requests| B[Extract]
    B --> C[Transform<br/>pandas]
    C --> D[Load<br/>SQLite]
    D --> E[Dashboard<br/>Streamlit + matplotlib]
```

## Funcionalidades do dashboard

| Aba                 | O que mostra                                                                      |
| ------------------- | --------------------------------------------------------------------------------- |
| **Explorar**  | Tabela com as imagens dos pokémons, filtros por geração, tipo e busca por nome |
| **Gráficos** | Tipos mais comuns por geração, Top 5 por stat e média de stats por geração   |
| **Comparar**  | Dois pokémons lado a lado, com tabela de stats e gráfico de radar               |

![Comparação entre dois pokémons](docs/comparar.png)

## Tecnologias

| Camada         | Ferramenta                |
| -------------- | ------------------------- |
| Linguagem      | Python                    |
| Coleta         | `requests`              |
| Tratamento     | `pandas`, `numpy`     |
| Armazenamento  | SQLite                    |
| Visualização | `matplotlib`, Streamlit |

## Decisões técnicas

- **SQLite como destino:** é leve, não precisa de servidor e permite consultar os dados com SQL. O app lê do banco em vez de chamar a API a cada acesso.
- **Pipeline em funções separadas** (`extract`, `transform`, `load`, `main`): cada etapa tem uma responsabilidade e pode ser testada ou reaproveitada sozinha.
- **Robustez na coleta:** são mais de mil requisições, então o `extract` usa `requests.Session` (reaproveita a conexão), `timeout` e `raise_for_status` para falhar de forma clara em caso de erro.
- **Geração calculada pela faixa do número da Pokédex**, em vez de uma consulta extra por pokémon, o que evitaria dobrar o número de requisições.
- **Conversão de unidades:** a API entrega altura em decímetros e peso em hectogramas; o `transform` converte para metros e quilos.
- **`@st.cache_data` no app:** o Streamlit reexecuta o script a cada interação, então a leitura do banco é guardada em cache.

## Como rodar

```bash
git clone https://github.com/Tiagonizer/pokemon-etl-dashboard.git
cd pokemon-etl-dashboard

python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS

pip install -r requirements.txt
python -m streamlit run app.py
```

O repositório já inclui o `pokemon.db`, então o app abre direto. Para **refazer a coleta** e gerar o banco do zero (leva alguns minutos):

```bash
python etl.py
```

## Estrutura

```
├── etl.py              # pipeline ETL (extract, transform, load)
├── app.py              # dashboard em Streamlit
├── pokemon.db          # banco SQLite gerado pelo ETL
├── requirements.txt    # dependências
└── docs/               # imagens usadas neste README
```

## Próximos passos

- Testes automatizados para a etapa de transformação
- Consultas SQL analíticas sobre o banco

## Autor

**Tiago Pascoal Vieira**, estudante de Ciência da Computação (UNIFOR)
[GitHub](https://github.com/Tiagonizer) · [LinkedIn](https://linkedin.com/in/tiago-pascoal)

---

*Projeto educacional sem fins lucrativos. Dados fornecidos pela [PokéAPI](https://pokeapi.co/). Pokémon e seus nomes e imagens são marcas de Nintendo, Game Freak e Creatures Inc.*
