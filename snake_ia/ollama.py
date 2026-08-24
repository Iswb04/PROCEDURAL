import requests
import json
import random
import threading


ia_processando = False
ia_resultado = None


def pedir_parametros_ia():

    prompt = """
Gere os parâmetros de um mapa de Snake.

Responda SOMENTE com JSON válido:

{
    "obstacles": número inteiro entre 0 e 10,
    "safe_zone": "center" ou "none"
}
"""

    try:

        resposta = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5:3b",
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {
                    "temperature": 0,
                    "num_predict": 30
                }
            },
            timeout=30
        )

        return json.loads(
            resposta.json()["response"]
        )

    except Exception:

        return {
            "obstacles": random.randint(0, 5),
            "safe_zone": "none"
        }


def iniciar_ia():

    global ia_processando
    global ia_resultado

    if ia_processando:
        return

    ia_processando = True

    def executar():

        global ia_processando
        global ia_resultado

        ia_resultado = pedir_parametros_ia()

        ia_processando = False

    threading.Thread(
        target=executar,
        daemon=True
    ).start()


def pegar_resultado():

    global ia_resultado

    resultado = ia_resultado

    ia_resultado = None

    return resultado