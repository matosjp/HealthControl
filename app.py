import os
from flask import Flask, jsonify, request, send_from_directory

from main import (
    adicionar_alimento,
    atualizar_metas,
    calcular_calorias,
    criar_banco_de_dados,
    listar_alimentos,
    obter_metas,
    remover_alimento,
    sugerir_dieta_e_exercicio,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=BASE_DIR, static_url_path="")

criar_banco_de_dados()

VALID_SLOTS = {"breakfast", "lunch", "dinner"}


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(BASE_DIR, path)


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok"}), 200


@app.route("/api/alimentos", methods=["GET"])
def get_alimentos():
    return jsonify(listar_alimentos()), 200


@app.route("/api/alimentos", methods=["POST"])
@app.route("/api/adicionar_alimento", methods=["POST"])
def create_alimento():
    data = request.get_json(silent=True) or {}
    nome = (data.get("nome") or data.get("name") or "").strip()
    calorias = data.get("calorias", data.get("calories"))

    if not nome or calorias is None:
        return jsonify({"error": "Campos 'nome' e 'calorias' são obrigatórios."}), 400

    try:
        calorias_val = int(calorias)
        if calorias_val < 0:
            return jsonify({"error": "Calorias não pode ser negativo."}), 400
    except (TypeError, ValueError):
        return jsonify({"error": "Campo 'calorias' deve ser numérico."}), 400

    slot = data.get("slot", "breakfast")
    if slot not in VALID_SLOTS:
        slot = "breakfast"

    qty = max(1, int(data.get("qty", 1) or 1))
    proteinas = float(data.get("proteinas", data.get("protein", 0)) or 0)
    carboidratos = float(data.get("carboidratos", data.get("carbs", 0)) or 0)
    gorduras = float(data.get("gorduras", data.get("fat", 0)) or 0)

    new_id = adicionar_alimento(
        nome=nome,
        calorias=calorias_val,
        proteinas=proteinas,
        carboidratos=carboidratos,
        gorduras=gorduras,
        slot=slot,
        qty=qty,
    )
    created = {
        "id": new_id,
        "nome": nome,
        "calorias": calorias_val,
        "proteinas": proteinas,
        "carboidratos": carboidratos,
        "gorduras": gorduras,
        "slot": slot,
        "qty": qty,
    }
    return jsonify({"message": "Alimento adicionado com sucesso!", "data": created}), 201


@app.route("/api/alimentos/<int:alimento_id>", methods=["DELETE"])
def delete_alimento(alimento_id: int):
    if not remover_alimento(alimento_id):
        return jsonify({"error": "Alimento não encontrado."}), 404
    return jsonify({"message": "Alimento removido com sucesso."}), 200


@app.route("/api/calcular_calorias", methods=["POST"])
def post_calcular_calorias():
    data = request.get_json(silent=True) or {}
    refeicao = data.get("refeicao", [])
    if not isinstance(refeicao, list):
        return jsonify({"error": "Campo 'refeicao' deve ser uma lista."}), 400
    total = calcular_calorias([str(item) for item in refeicao])
    return jsonify({"total_calorias": total}), 200


@app.route("/api/metas", methods=["GET"])
def get_metas():
    return jsonify(obter_metas()), 200


@app.route("/api/metas", methods=["PUT"])
def put_metas():
    data = request.get_json(silent=True) or {}
    updated = atualizar_metas(data)
    return jsonify(updated), 200


@app.route("/api/sugestoes", methods=["GET"])
def get_sugestoes():
    objetivo = request.args.get("objetivo", "perda_peso")
    dieta, exercicio = sugerir_dieta_e_exercicio(objetivo)
    return jsonify({"objetivo": objetivo, "dieta": dieta, "exercicio": exercicio}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    print(f"HealthControl Server running at http://localhost:{port}")
    app.run(debug=debug, host="0.0.0.0", port=port)
