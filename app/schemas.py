from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PacienteEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(min_length=1, max_length=100)
    age: float = Field(ge=18, le=110)
    anaemia: Literal[0, 1]
    creatinine_phosphokinase: float = Field(ge=20, le=8000)
    ejection_fraction: float = Field(ge=10, le=80)
    high_blood_pressure: Literal[0, 1]
    platelets: float = Field(ge=20000, le=900000)
    serum_creatinine: float = Field(ge=0.3, le=10)
    serum_sodium: float = Field(ge=110, le=150)


class PacienteSaida(PacienteEntrada):
    model_config = ConfigDict(from_attributes=True)

    id: int
    obito: int
    probabilidade: float
    data_avaliacao: datetime
