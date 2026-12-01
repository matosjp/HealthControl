import os
import sys
import tempfile

import pytest

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

import main  # noqa: E402


@pytest.fixture
def temp_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    main.criar_banco_de_dados(db_path=path)
    yield path
    if os.path.exists(path):
        os.remove(path)


def test_schema_and_seed(temp_db):
    metas = main.obter_metas(db_path=temp_db)
    assert metas["id"] == 1
    assert metas["gasto_calorico"] == 2000

    dieta, exercicio = main.sugerir_dieta_e_exercicio("perda_peso", db_path=temp_db)
    assert dieta is not None and "nome" in dieta
    assert exercicio is not None and "calorias_queimadas" in exercicio


def test_alimentos_crud_and_calorias(temp_db):
    new_id = main.adicionar_alimento(
        nome="Aveia com Banana",
        calorias=250,
        proteinas=8.5,
        carboidratos=45.0,
        gorduras=4.0,
        slot="breakfast",
        qty=2,
        db_path=temp_db,
    )
    assert isinstance(new_id, int)

    items = main.listar_alimentos(db_path=temp_db)
    assert len(items) == 1
    assert items[0]["nome"] == "Aveia com Banana"

    total = main.calcular_calorias(["Aveia com Banana", "Inexistente"], db_path=temp_db)
    assert total == 500  # 250 * qty(2)

    assert main.remover_alimento(new_id, db_path=temp_db) is True
    assert main.remover_alimento(new_id, db_path=temp_db) is False
    assert main.listar_alimentos(db_path=temp_db) == []


def test_atualizar_metas_ignores_unknown_fields(temp_db):
    updated = main.atualizar_metas(
        {"gasto_calorico": 2400, "peso_atual": 72.5, "unknown_col": "ignored"},
        db_path=temp_db,
    )
    assert updated["gasto_calorico"] == 2400
    assert updated["peso_atual"] == 72.5
