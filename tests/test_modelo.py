"""Testes de desempenho do modelo.

Usam o mesmo modelo.pkl da API e os pacientes de teste separados no notebook.
Se alguma métrica ficar abaixo do mínimo, o modelo não deve ir para a aplicação.
"""
from pathlib import Path

import pandas as pd
import pytest
from sklearn.metrics import accuracy_score, f1_score, recall_score

from app.preditor import Preditor

RECALL_MINIMO = 0.60
F1_MINIMO = 0.55
ACURACIA_MINIMA = 0.65


@pytest.fixture(scope="module")
def resultado():
    teste = pd.read_csv(Path(__file__).parent / "teste_holdout.csv")
    y = teste["DEATH_EVENT"]
    pred = Preditor().classificar(teste)
    return y, pred


def test_recall_obito(resultado):
    y, pred = resultado
    assert recall_score(y, pred) >= RECALL_MINIMO


def test_f1_obito(resultado):
    y, pred = resultado
    assert f1_score(y, pred) >= F1_MINIMO


def test_acuracia(resultado):
    y, pred = resultado
    assert accuracy_score(y, pred) >= ACURACIA_MINIMA
