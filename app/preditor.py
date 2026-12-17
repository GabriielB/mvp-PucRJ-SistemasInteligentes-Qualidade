import hashlib
from pathlib import Path

import joblib
import pandas as pd

PASTA_MODELO = Path(__file__).resolve().parent.parent / "model"

ATRIBUTOS = [
    "age", "anaemia", "creatinine_phosphokinase", "ejection_fraction",
    "high_blood_pressure", "platelets", "serum_creatinine", "serum_sodium",
]


class Preditor:
    def __init__(self, caminho=PASTA_MODELO / "modelo.pkl"):
        self._conferir_hash(caminho)
        salvo = joblib.load(caminho)
        self.modelo = salvo["modelo"]
        self.limiar = salvo["limiar"]

    def _conferir_hash(self, caminho):
        # o pickle pode executar código ao abrir, então só carrega o arquivo gerado pelo notebook
        arquivo_hash = caminho.with_suffix(".pkl.sha256")
        if not arquivo_hash.exists():
            return
        if hashlib.sha256(caminho.read_bytes()).hexdigest() != arquivo_hash.read_text().strip():
            raise ValueError("O hash do modelo.pkl não confere")

    def probabilidades(self, X):
        return self.modelo.predict_proba(X[ATRIBUTOS])[:, 1]

    def classificar(self, X):
        return (self.probabilidades(X) >= self.limiar).astype(int)

    def prever(self, dados: dict):
        X = pd.DataFrame([dados])
        probabilidade = float(self.probabilidades(X)[0])
        obito = int(probabilidade >= self.limiar)
        return obito, round(probabilidade, 2)
