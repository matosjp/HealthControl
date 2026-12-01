import json
import os
import sqlite3
from contextlib import contextmanager
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "saude.db")
DEFAULT_DADOS_PATH = os.path.join(BASE_DIR, "dados.json")


def get_db_path() -> str:
    """Return the configured SQLite database path."""
    return os.environ.get("HEALTHCONTROL_DB", DEFAULT_DB_PATH)


@contextmanager
def get_db_connection(db_path: Optional[str] = None):
    """Yield a SQLite connection with Row factory and guaranteed cleanup."""
    conn = sqlite3.connect(db_path or get_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def criar_banco_de_dados(db_path: Optional[str] = None, dados_path: Optional[str] = None) -> None:
    """Initialize SQLite schema and seed default diets/exercises from dados.json."""
    seed_file = dados_path or DEFAULT_DADOS_PATH
    with get_db_connection(db_path) as conn:
        c = conn.cursor()

        c.execute(
            """CREATE TABLE IF NOT EXISTS alimentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                calorias INTEGER NOT NULL,
                proteinas REAL DEFAULT 0,
                carboidratos REAL DEFAULT 0,
                gorduras REAL DEFAULT 0,
                slot TEXT DEFAULT 'breakfast',
                qty INTEGER DEFAULT 1
            )"""
        )

        c.execute(
            """CREATE TABLE IF NOT EXISTS dietas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                objetivo TEXT DEFAULT 'perda_peso',
                nome TEXT NOT NULL,
                descricao TEXT NOT NULL
            )"""
        )

        c.execute(
            """CREATE TABLE IF NOT EXISTS exercicios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                objetivo TEXT DEFAULT 'perda_peso',
                nome TEXT NOT NULL,
                calorias_queimadas INTEGER NOT NULL
            )"""
        )

        c.execute(
            """CREATE TABLE IF NOT EXISTS metas (
                id INTEGER PRIMARY KEY,
                gasto_calorico INTEGER DEFAULT 2000,
                peso_atual REAL DEFAULT 75.0,
                peso_meta REAL DEFAULT 65.0,
                agua_meta INTEGER DEFAULT 3500,
                objetivo TEXT DEFAULT 'perda_peso'
            )"""
        )

        # Ensure default metas row (id=1) exists
        c.execute("SELECT COUNT(*) FROM metas WHERE id = 1")
        if c.fetchone()[0] == 0:
            c.execute(
                "INSERT INTO metas (id, gasto_calorico, peso_atual, peso_meta, agua_meta, objetivo) "
                "VALUES (1, 2000, 75.0, 65.0, 3500, 'perda_peso')"
            )

        # Seed dados.json if dietas table is empty
        c.execute("SELECT COUNT(*) FROM dietas")
        if c.fetchone()[0] == 0 and os.path.exists(seed_file):
            with open(seed_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            for obj, diet_list in data.get("dietas", {}).items():
                for d in diet_list:
                    c.execute(
                        "INSERT INTO dietas (objetivo, nome, descricao) VALUES (?, ?, ?)",
                        (obj, d["nome"], d["descricao"]),
                    )
            for obj, ex_list in data.get("exercicios", {}).items():
                for ex in ex_list:
                    c.execute(
                        "INSERT INTO exercicios (objetivo, nome, calorias_queimadas) VALUES (?, ?, ?)",
                        (obj, ex["nome"], ex["calorias_queimadas"]),
                    )


def adicionar_alimento(
    nome: str,
    calorias: int,
    proteinas: float = 0,
    carboidratos: float = 0,
    gorduras: float = 0,
    slot: str = "breakfast",
    qty: int = 1,
    db_path: Optional[str] = None,
) -> int:
    """Insert a food item and return its new row ID."""
    with get_db_connection(db_path) as conn:
        c = conn.cursor()
        c.execute(
            """INSERT INTO alimentos (nome, calorias, proteinas, carboidratos, gorduras, slot, qty)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (nome, int(calorias), float(proteinas), float(carboidratos), float(gorduras), slot, int(qty)),
        )
        return c.lastrowid


def listar_alimentos(db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """Return all saved food items."""
    with get_db_connection(db_path) as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM alimentos ORDER BY id DESC")
        return [dict(row) for row in c.fetchall()]


def remover_alimento(alimento_id: int, db_path: Optional[str] = None) -> bool:
    """Delete a food item by ID. Returns True if a row was deleted."""
    with get_db_connection(db_path) as conn:
        c = conn.cursor()
        c.execute("DELETE FROM alimentos WHERE id = ?", (alimento_id,))
        return c.rowcount > 0


def calcular_calorias(refeicao: List[str], db_path: Optional[str] = None) -> int:
    """Calculate total calories for a list of food names in a single query."""
    if not refeicao:
        return 0
    placeholders = ",".join("?" for _ in refeicao)
    with get_db_connection(db_path) as conn:
        c = conn.cursor()
        c.execute(
            f"SELECT nome, calorias, qty FROM alimentos WHERE nome IN ({placeholders})",
            tuple(refeicao),
        )
        by_name = {}
        for row in c.fetchall():
            # Keep latest entry if duplicates exist
            by_name[row["nome"]] = (row["calorias"] or 0) * (row["qty"] or 1)
    return sum(by_name.get(nome, 0) for nome in refeicao)


def obter_metas(db_path: Optional[str] = None) -> Dict[str, Any]:
    """Fetch user goals (row id=1)."""
    with get_db_connection(db_path) as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM metas WHERE id = 1")
        row = c.fetchone()
        return dict(row) if row else {}


def atualizar_metas(updates: Dict[str, Any], db_path: Optional[str] = None) -> Dict[str, Any]:
    """Update allowed user goal fields and return updated goals."""
    allowed = {"gasto_calorico", "peso_atual", "peso_meta", "agua_meta", "objetivo"}
    fields = {k: v for k, v in updates.items() if k in allowed}
    if fields:
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [1]
        with get_db_connection(db_path) as conn:
            conn.execute(f"UPDATE metas SET {set_clause} WHERE id = ?", values)
    return obter_metas(db_path)


def sugerir_dieta_e_exercicio(
    objetivo: str = "perda_peso", db_path: Optional[str] = None
) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    """Return a random diet and exercise suggestion for the given objective."""
    with get_db_connection(db_path) as conn:
        c = conn.cursor()
        c.execute(
            "SELECT nome, descricao FROM dietas WHERE objetivo = ? ORDER BY RANDOM() LIMIT 1",
            (objetivo,),
        )
        dieta = c.fetchone()

        c.execute(
            "SELECT nome, calorias_queimadas FROM exercicios WHERE objetivo = ? ORDER BY RANDOM() LIMIT 1",
            (objetivo,),
        )
        exercicio = c.fetchone()

        return (dict(dieta) if dieta else None, dict(exercicio) if exercicio else None)


if __name__ == "__main__":
    criar_banco_de_dados()
    print("Banco de dados SQLite saude.db inicializado e verificado com sucesso!")
