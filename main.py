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
CREATE TABLE IF NOT EXISTS candidaturas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    empresa TEXT NOT NULL,
    vaga TEXT NOT NULL,
    status TEXT NOT NULL,
    tecnologias TEXT,
    link TEXT,
    observacoes TEXT
)
""")

conexao.commit()
conexao.close()


@app.get("/")
def inicio():
    return {"mensagem": "JobTrack funcionando!"}


@app.get("/applications")
def listar_candidaturas():
    conexao = sqlite3.connect("jobtrack.db")
    conexao.row_factory = sqlite3.Row

    dados = conexao.execute(
        "SELECT * FROM candidaturas ORDER BY id DESC"
    ).fetchall()

    conexao.close()

    return [dict(candidatura) for candidatura in dados]


@app.post("/applications")
def adicionar_candidatura(candidatura: Candidatura):
    conexao = sqlite3.connect("jobtrack.db")

    cursor = conexao.execute("""
        INSERT INTO candidaturas
        (empresa, vaga, status, tecnologias, link, observacoes)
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
        "mensagem": "Candidatura adicionada!"
    }


@app.delete("/applications/{id}")
def deletar_candidatura(id: int):
    conexao = sqlite3.connect("jobtrack.db")

    conexao.execute(
        "DELETE FROM candidaturas WHERE id = ?",
        (id,)
    )

    conexao.commit()
    conexao.close()

    return {"mensagem": "Candidatura deletada!"}