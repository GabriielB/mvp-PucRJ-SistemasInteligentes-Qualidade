# Risco de óbito em insuficiência cardíaca

MVP da disciplina de Sistemas Inteligentes da pós-graduação em Engenharia de Software (PUC-Rio).

Neste projeto eu treinei um modelo de machine learning que estima se um paciente com insuficiência cardíaca corre risco de ir a óbito durante o acompanhamento médico, usando 8 dados de exames de rotina. O modelo foi treinado no Google Colab e exportado para um arquivo `.pkl`, que é carregado por uma API em FastAPI. A API salva cada paciente avaliado num banco SQLite, e uma página em HTML, CSS e JavaScript permite cadastrar pacientes, ver o resultado e consultar ou remover os pacientes já avaliados.

- **Notebook no Colab:** [abrir no Google Colab](https://colab.research.google.com/github/GabriielB/mvp-PucRJ-SistemasInteligentes-Qualidade/blob/main/notebook/mvp_insuficiencia_cardiaca.ipynb)

## Dataset

Utilizei o dataset **Heart Failure Clinical Records**, da UCI:
https://archive.ics.uci.edu/dataset/519/heart+failure+clinical+records

Ele tem 299 pacientes de um hospital do Paquistão, e 96 deles foram a óbito durante o acompanhamento. A classe é a coluna `DEATH_EVENT` (1 = óbito, 0 = sobreviveu).

O modelo usa 8 atributos: idade, anemia, CPK, fração de ejeção, hipertensão, plaquetas, creatinina sérica e sódio sérico. Deixei de fora:

- `time` (dias de acompanhamento), porque ela praticamente entrega a resposta e não existe numa consulta nova;
- diabetes, fumante e sexo, porque nesta base a taxa de óbito é quase a mesma com ou sem essas características.

O notebook carrega o dataset direto pela URL da UCI, então não precisa fazer upload de nenhum arquivo. Deixei uma cópia do CSV na pasta `data/`.

## Como abrir o notebook no Colab

1. Clique no link [abrir no Google Colab](https://colab.research.google.com/github/GabriielB/mvp-PucRJ-SistemasInteligentes-Qualidade/blob/main/notebook/mvp_insuficiencia_cardiaca.ipynb). Ele abre o notebook deste repositório direto no Colab.
2. No Colab, vá em **Ambiente de execução > Executar tudo**.
3. O notebook roda do início ao fim sem precisar de nenhum arquivo extra. Na primeira célula ele instala a mesma versão do scikit-learn usada pela API.

No final, o notebook gera os arquivos `modelo.pkl`, `modelo.pkl.sha256` e `teste_holdout.csv`. Eles já estão no repositório, nas pastas `model/` e `tests/`, então não é preciso copiar nada para rodar a aplicação.

## Vídeo

https://drive.google.com/file/d/1BLUBlkyCFEZdJHhXUAjmnD8E5a9r7BzL/view?usp=sharing

## Modelo

No notebook eu comparei KNN, Árvore de Decisão, Naive Bayes e SVM, com dados originais, padronizados (`StandardScaler`) e normalizados (`MinMaxScaler`), usando pipelines e validação cruzada estratificada com 10 partes. Depois otimizei os hiperparâmetros com `GridSearchCV`.

Escolhi um **SVM com padronização** (kernel RBF, `C=10`, `gamma=0.01`, `class_weight="balanced"`) e um limiar de 0,35 para marcar risco alto. A árvore teve um F1 um pouco maior, mas usava só 4 atributos, então o resultado não mudava quando o usuário alterava os outros campos do formulário.

Resultado no conjunto de teste (60 pacientes que o modelo não viu no treino):

| Métrica         | Resultado |
| --------------- | --------- |
| Recall do óbito | 0,79      |
| F1 do óbito     | 0,63      |
| Acurácia        | 0,70      |

Dei mais peso ao recall porque, neste problema, deixar de apontar um paciente em risco é o pior erro.

## Como rodar a aplicação

É preciso ter o Python 3.11 ou mais recente instalado.

1. Clone o repositório e entre na pasta:

```bash
git clone https://github.com/GabriielB/mvp-PucRJ-SistemasInteligentes-Qualidade.git
cd mvp-PucRJ-SistemasInteligentes-Qualidade
```

2. Crie e ative um ambiente virtual:

```bash
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
```

3. Instale as dependências:

```bash
pip install -r requirements.txt
```

4. Rode a aplicação:

```bash
python run.py
```

5. Abra http://127.0.0.1:8000 no navegador. Preencha o nome e os dados do paciente e clique em **Avaliar risco**. O resultado aparece ao lado do formulário, e o paciente entra na tabela de pacientes avaliados, onde também é possível removê-lo.

A documentação da API (Swagger) fica em http://127.0.0.1:8000/docs.

O banco SQLite é criado sozinho na pasta `database/` na primeira vez que a aplicação roda.

## Rotas da API

| Método | Rota              | O que faz                                   |
| ------ | ----------------- | ------------------------------------------- |
| POST   | `/paciente`       | avalia o risco do paciente e salva no banco |
| GET    | `/pacientes`      | lista todos os pacientes avaliados          |
| GET    | `/paciente?nome=` | busca um paciente pelo nome                 |
| DELETE | `/paciente?nome=` | remove um paciente pelo nome                |

## Testes

Com o ambiente virtual ativado, na pasta do projeto:

```bash
pytest -v
```

Os testes ficam em dois arquivos:

- `tests/test_modelo.py`: testa o desempenho do modelo. Ele carrega o mesmo `modelo.pkl` da API, faz a predição dos pacientes de `teste_holdout.csv` (separados no notebook) e falha se o **recall do óbito** ficar abaixo de 0,60, o **F1** abaixo de 0,55 ou a **acurácia** abaixo de 0,65. Assim, se o modelo for trocado por um pior, o teste avisa antes de ele ir para a aplicação.
- `tests/test_api.py`: testa as rotas da API (adicionar, listar, buscar e remover paciente, e recusar valores inválidos). Esses testes usam um banco em memória, então não mexem nos pacientes cadastrados.

## Estrutura do repositório

```
app/
  main.py          rotas da API
  database.py      conexão com o banco SQLite
  models.py        tabela de pacientes
  schemas.py       validação dos dados de entrada e saída
  preditor.py      carrega o modelo e faz a predição
front/
  index.html       página com o formulário e a tabela
  style.css
  script.js
model/
  modelo.pkl       modelo treinado no notebook
  modelo.pkl.sha256
notebook/
  mvp_insuficiencia_cardiaca.ipynb
data/
  heart_failure_clinical_records_dataset.csv
tests/
  test_modelo.py   testes de desempenho do modelo
  test_api.py      testes da API
  teste_holdout.csv
requirements.txt
run.py             sobe a aplicação
```

## Segurança

Dados de saúde são dados sensíveis pela LGPD. O dataset já vem anonimizado, o modelo só usa os atributos necessários, a API valida a faixa de cada valor antes de passar para o modelo e confere o hash do `modelo.pkl` antes de carregá-lo. Mais detalhes estão na seção 13 do notebook.
