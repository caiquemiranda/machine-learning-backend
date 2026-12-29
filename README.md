# Machine Learning em APIs: 15 projetos

[![Testes](https://github.com/caiquemiranda/machine-learning-backend/actions/workflows/testes.yml/badge.svg)](https://github.com/caiquemiranda/machine-learning-backend/actions/workflows/testes.yml)

Quinze aplicações que mostram como colocar um modelo de machine learning atrás de uma API, de uma única rota até um sistema multiusuário com React, PostgreSQL e JWT.

Cada pasta é independente e tem seu próprio README, com instalação, rotas e exemplos.

![Painel do App 15, com o total de previsões, os registros de atividade e as previsões recentes](app15/docs/dashboard.png)

*Painel do App 15 com dados fictícios.*

## Por onde começar

| Se você quer ver | Projeto |
| --- | --- |
| Um sistema completo, com login e perfis de acesso | [App 15: previsões multiusuário](app15/) |
| Classificação de texto | [App 12: feedbacks positivos e negativos](app12/) |
| Métricas e gráficos do modelo na tela | [App 13: diagnóstico preditivo](app13/) |
| Tarefas em segundo plano e monitoramento | [App 10: Celery, Redis, Prometheus e Sentry](app10/) |
| O caminho mais simples de um modelo até uma API | [App 1: regressão linear com Flask](app01/) |

## Todos os projetos

### APIs, do básico à arquitetura distribuída

Todas preveem o preço de imóveis. O que muda é a engenharia em volta do modelo.

| App | O que acrescenta | Tecnologias |
| --- | --- | --- |
| [01](app01/) | Primeira API, com rotas para treinar e prever | Flask, scikit-learn |
| [02](app02/) | Modelo salvo em disco e recarregado ao iniciar | Flask, joblib |
| [03](app03/) | API REST com validação e documentação automática | FastAPI, Pydantic |
| [04](app04/) | Pré-processamento e tratamento de dados faltantes | Pipelines do scikit-learn |
| [05](app05/) | Logs, tratamento de erros e testes | unittest |
| [06](app06/) | Painel de métricas e histórico de previsões | Streamlit |
| [07](app07/) | Histórico em banco e validação cruzada | SQLite, SQLAlchemy |
| [08](app08/) | Código separado em módulos | FastAPI, SQLAlchemy |
| [09](app09/) | Treino e previsão em segundo plano | Celery, Redis |
| [10](app10/) | Contêineres, monitoramento e modelos de pipeline de CI/CD | Docker, Prometheus, Sentry |

### Aplicações completas, com interface

Todas usam FastAPI, React, PostgreSQL e Docker Compose.

| App | O que faz | Modelo |
| --- | --- | --- |
| [11](app11/) | Prevê o preço de casas | Regressão linear |
| [12](app12/) | Classifica feedbacks em positivos e negativos | TF-IDF e regressão logística |
| [13](app13/) | Estima o nível de risco de saúde de um paciente | Regressão logística e random forest |
| [14](app14/) | Estima o tempo de um atendimento | Regressão linear e random forest |
| [15](app15/) | Faz previsões por usuário, com login, perfis e histórico | Random forest |

> O App 13 é um exercício de programação. Não use o resultado para decisões de saúde.

## Como rodar

**Apps 1 a 9:** use Python e um ambiente virtual por projeto. Exemplo com o App 3:

```bash
cd app03
python -m venv .venv
source .venv/bin/activate    # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

O App 9 também precisa do Redis em execução.

**Apps 10 a 15:** use Docker Compose. Exemplo com o App 11:

```bash
cd app11
docker compose up --build
```

Os Apps 10 e 15 pedem um arquivo `.env`. Copie o `.env.example` da pasta e preencha os valores.

## Testes

Os Apps 5 e 11 a 15 têm testes de API, que rodam no GitHub a cada PR. Eles usam SQLite, então não precisam do Docker nem do PostgreSQL. Exemplo com o App 15, em um ambiente virtual com Python 3.10:

```bash
cd app15/backend
pip install -r requirements.txt pytest==7.4.4 httpx==0.24.1
python -m pytest test_api.py
```

O App 12 baixa dados do NLTK na primeira execução.

## Licença

Distribuído sob a [licença MIT](LICENSE).
