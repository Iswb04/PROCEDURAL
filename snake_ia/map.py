import random


def gerar_mapa(parametros, cobra, direcao, colunas, linhas):

    obstaculos = set()

    qtd_obstaculos = parametros.get(
        "obstacles",
        0
    )

    cabeca = cobra[0]

    frente = set()

    for distancia in range(1, 3):

        x = cabeca[0] + direcao[0] * distancia
        y = cabeca[1] + direcao[1] * distancia

        if (
            0 <= x < colunas
            and 0 <= y < linhas
        ):
            frente.add((x, y))

    while len(obstaculos) < qtd_obstaculos:

        pos = (
            random.randint(1, colunas - 2),
            random.randint(1, linhas - 2)
        )

        if pos in cobra:
            continue

        if pos in frente:
            continue

        if parametros.get("safe_zone") == "center":

            if (
                abs(pos[0] - colunas // 2) <= 2
                and abs(pos[1] - linhas // 2) <= 2
            ):
                continue

        obstaculos.add(pos)

    return obstaculos


def gerar_comida(cobra, obstaculos, colunas, linhas):

    while True:

        pos = (
            random.randint(0, colunas - 1),
            random.randint(0, linhas - 1)
        )

        if (
            pos not in cobra
            and pos not in obstaculos
        ):
            return pos