from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Paciente(Base):
    __tablename__ = "pacientes"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), unique=True)
    age: Mapped[float] = mapped_column(Float)
    anaemia: Mapped[int] = mapped_column(Integer)
    creatinine_phosphokinase: Mapped[float] = mapped_column(Float)
    ejection_fraction: Mapped[float] = mapped_column(Float)
    high_blood_pressure: Mapped[int] = mapped_column(Integer)
    platelets: Mapped[float] = mapped_column(Float)
    serum_creatinine: Mapped[float] = mapped_column(Float)
    serum_sodium: Mapped[float] = mapped_column(Float)
    obito: Mapped[int] = mapped_column(Integer)
    probabilidade: Mapped[float] = mapped_column(Float)
    data_avaliacao: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
