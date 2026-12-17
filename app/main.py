from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Paciente
from app.preditor import Preditor
from app.schemas import PacienteEntrada, PacienteSaida

Base.metadata.create_all(engine)

app = FastAPI(title="Risco de óbito em insuficiência cardíaca")
preditor = Preditor()


@app.get("/pacientes", response_model=list[PacienteSaida], tags=["Paciente"])
def listar_pacientes(db: Session = Depends(get_db)):
    """Lista todos os pacientes avaliados."""
    return db.query(Paciente).order_by(Paciente.data_avaliacao.desc()).all()


@app.post("/paciente", response_model=PacienteSaida, tags=["Paciente"])
def adicionar_paciente(entrada: PacienteEntrada, db: Session = Depends(get_db)):
    """Faz a predição de risco do paciente e salva o resultado no banco."""
    if db.query(Paciente).filter(Paciente.nome == entrada.nome).first():
        raise HTTPException(status_code=409, detail="Já existe um paciente com esse nome")

    dados = entrada.model_dump(exclude={"nome"})
    obito, probabilidade = preditor.prever(dados)

    paciente = Paciente(nome=entrada.nome, **dados, obito=obito, probabilidade=probabilidade)
    db.add(paciente)
    db.commit()
    db.refresh(paciente)
    return paciente


@app.get("/paciente", response_model=PacienteSaida, tags=["Paciente"])
def buscar_paciente(nome: str, db: Session = Depends(get_db)):
    """Busca um paciente pelo nome."""
    paciente = db.query(Paciente).filter(Paciente.nome == nome).first()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente não encontrado")
    return paciente


@app.delete("/paciente", tags=["Paciente"])
def remover_paciente(nome: str, db: Session = Depends(get_db)):
    """Remove um paciente pelo nome."""
    paciente = db.query(Paciente).filter(Paciente.nome == nome).first()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente não encontrado")
    db.delete(paciente)
    db.commit()
    return {"mensagem": f"Paciente {nome} removido"}


app.mount("/", StaticFiles(directory=Path(__file__).resolve().parent.parent / "front", html=True), name="front")
