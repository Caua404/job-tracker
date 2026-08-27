from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3

app = FastAPI()


class Candidatura(BaseModel):
    empresa: str
    vaga: str
    status: str = "Aplicado"
    tecnologias: str = ""
    link: str = ""
    observacoes: str = ""


# Banco de dados
conexao = sqlite3.connect("jobtrack.db")

conexao.execute("""
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT NOT NULL,
    position TEXT NOT NULL,
    status TEXT NOT NULL,
    technologies TEXT,
    link TEXT,
    notes TEXT
)
""")

conexao.commit()
conexao.close()


@app.get("/")
def inicio():
    return {"message": "JobTrack funcionando!"}


@app.get("/applications")
def listar_candidaturas():
    conexao = sqlite3.connect("jobtrack.db")
    conexao.row_factory = sqlite3.Row

    dados = conexao.execute(
        "SELECT * FROM applications ORDER BY id DESC"
    ).fetchall()

    conexao.close()

    return [dict(candidatura) for candidatura in dados]


@app.post("/applications")
def adicionar_candidatura(candidatura: Candidatura):
    conexao = sqlite3.connect("jobtrack.db")

    cursor = conexao.execute("""
        INSERT INTO applications
        (company, position, status, technologies, link, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        candidatura.empresa,
        candidatura.vaga,
        candidatura.status,
        candidatura.tecnologias,
        candidatura.link,
        candidatura.observacoes
    ))

    conexao.commit()

    novo_id = cursor.lastrowid

    conexao.close()

    return {
        "id": novo_id,
        "message": "Candidatura adicionada!"
    }


@app.delete("/applications/{id}")
def deletar_candidatura(id: int):
    conexao = sqlite3.connect("jobtrack.db")

    conexao.execute(
        "DELETE FROM applications WHERE id = ?",
        (id,)
    )

    conexao.commit()
    conexao.close()

    return {"message": "Candidatura deletada!"}