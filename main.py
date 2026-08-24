import pygame
import random
import requests
import json
import time
import threading

COLUNAS, LINHAS, TAMANHO = 20, 20, 30
ALTURA_PLACAR = 50

pygame.init()

tela = pygame.display.set_mode(
    (
        COLUNAS * TAMANHO,
        LINHAS * TAMANHO + ALTURA_PLACAR
    )
)

pygame.display.set_caption("")
clock = pygame.time.Clock()

fonte = pygame.font.Font(None, 40)
fonte_game_over = pygame.font.Font(None, 80)
fonte_contagem = pygame.font.Font(None, 100)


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


def gerar_mapa(parametros, cobra, direcao):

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
            0 <= x < COLUNAS
            and 0 <= y < LINHAS
        ):
            frente.add((x, y))

    while len(obstaculos) < qtd_obstaculos:

        pos = (
            random.randint(1, COLUNAS - 2),
            random.randint(1, LINHAS - 2)
        )

        if pos in cobra:
            continue

        if pos in frente:
            continue

        if parametros.get("safe_zone") == "center":

            if (
                abs(pos[0] - COLUNAS // 2) <= 2
                and abs(pos[1] - LINHAS // 2) <= 2
            ):
                continue

        obstaculos.add(pos)

    return obstaculos


def gerar_comida(cobra, obstaculos):

    while True:

        pos = (
            random.randint(0, COLUNAS - 1),
            random.randint(0, LINHAS - 1)
        )

        if (
            pos not in cobra
            and pos not in obstaculos
        ):
            return pos


class Snake:

    def __init__(self):

        self.reset()

    def reset(self):

        self.corpo = [
            (
                COLUNAS // 2,
                LINHAS // 2
            )
        ]

        self.direcao = (1, 0)

    @property
    def cabeca(self):

        return self.corpo[0]

    def mudar_direcao(self, nova_direcao):

        if (
            nova_direcao[0] != -self.direcao[0]
            or nova_direcao[1] != -self.direcao[1]
        ):
            self.direcao = nova_direcao

    def mover(self):

        nova_cabeca = (
            self.cabeca[0] + self.direcao[0],
            self.cabeca[1] + self.direcao[1]
        )

        self.corpo.insert(
            0,
            nova_cabeca
        )

        return nova_cabeca

    def diminuir(self):

        self.corpo.pop()


cobra = Snake()

obstaculos = set()
comida = None
pontuacao = 0

jogando = False
contagem = True
game_over = False
mapa_gerado = False

inicio_contagem = time.time()


def iniciar_jogo():

    global obstaculos
    global comida
    global pontuacao
    global jogando
    global contagem
    global game_over
    global mapa_gerado
    global inicio_contagem
    global ia_processando
    global ia_resultado

    cobra.reset()

    obstaculos = set()
    comida = None
    pontuacao = 0

    jogando = False
    contagem = True
    game_over = False
    mapa_gerado = False

    ia_processando = False
    ia_resultado = None

    inicio_contagem = time.time()


def aplicar_mapa():

    global obstaculos
    global comida
    global ia_resultado

    if ia_resultado is not None:

        obstaculos = gerar_mapa(
            ia_resultado,
            cobra.corpo,
            cobra.direcao
        )

        comida = gerar_comida(
            cobra.corpo,
            obstaculos
        )

        ia_resultado = None

        return True

    return False


iniciar_jogo()


while True:

    mouse_pos = pygame.mouse.get_pos()

    botao = pygame.Rect(
        200,
        350 + ALTURA_PLACAR,
        200,
        60
    )

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:

            pygame.quit()
            exit()

        if evento.type == pygame.MOUSEBUTTONDOWN:

            if (
                game_over
                and botao.collidepoint(mouse_pos)
            ):
                iniciar_jogo()

        if evento.type == pygame.KEYDOWN and jogando:

            teclas = {
                pygame.K_UP: (0, -1),
                pygame.K_DOWN: (0, 1),
                pygame.K_LEFT: (-1, 0),
                pygame.K_RIGHT: (1, 0)
            }

            nova_direcao = teclas.get(
                evento.key
            )

            if nova_direcao:

                cobra.mudar_direcao(
                    nova_direcao
                )

    tela.fill(
        (20, 20, 20)
    )

    if contagem:

        tempo = (
            time.time()
            - inicio_contagem
        )

        numero = 2 - int(tempo)

        if numero > 0:

            texto = fonte_contagem.render(
                str(numero),
                True,
                (255, 255, 255)
            )

            tela.blit(
                texto,
                (
                    (
                        COLUNAS * TAMANHO
                        - texto.get_width()
                    ) // 2,

                    ALTURA_PLACAR
                    + (
                        LINHAS * TAMANHO
                        - texto.get_height()
                    ) // 2
                )
            )

        else:

            contagem = False

            iniciar_ia()

    elif not mapa_gerado:

        if aplicar_mapa():

            mapa_gerado = True
            jogando = True

            iniciar_ia()

    elif jogando:

        nova_cabeca = (
            cobra.cabeca[0]
            + cobra.direcao[0],

            cobra.cabeca[1]
            + cobra.direcao[1]
        )

        colisao = (
            not (
                0 <= nova_cabeca[0] < COLUNAS
                and 0 <= nova_cabeca[1] < LINHAS
            )
            or nova_cabeca in cobra.corpo
            or nova_cabeca in obstaculos
        )

        if colisao:

            jogando = False
            game_over = True

        else:

            cobra.mover()

            if nova_cabeca == comida:

                pontuacao += 1

                mapa_anterior = obstaculos

                if ia_resultado is not None:

                    aplicar_mapa()

                else:

                    parametros = {
                        "obstacles": random.randint(0, 5),
                        "safe_zone": "none"
                    }

                    obstaculos = gerar_mapa(
                        parametros,
                        cobra.corpo,
                        cobra.direcao
                    )

                    comida = gerar_comida(
                        cobra.corpo,
                        obstaculos
                    )

                iniciar_ia()

            else:

                cobra.diminuir()

            for x, y in cobra.corpo:

                pygame.draw.rect(
                    tela,
                    (0, 255, 0),
                    (
                        x * TAMANHO,
                        y * TAMANHO + ALTURA_PLACAR,
                        TAMANHO,
                        TAMANHO
                    )
                )

            for x, y in obstaculos:

                pygame.draw.rect(
                    tela,
                    (255, 0, 0),
                    (
                        x * TAMANHO,
                        y * TAMANHO + ALTURA_PLACAR,
                        TAMANHO,
                        TAMANHO
                    )
                )

            pygame.draw.rect(
                tela,
                (255, 255, 0),
                (
                    comida[0] * TAMANHO,
                    comida[1] * TAMANHO + ALTURA_PLACAR,
                    TAMANHO,
                    TAMANHO
                )
            )

    elif game_over:

        texto = fonte_game_over.render(
            "GAME OVER",
            True,
            (255, 255, 255)
        )

        tela.blit(
            texto,
            (
                (
                    COLUNAS * TAMANHO
                    - texto.get_width()
                ) // 2,

                210 + ALTURA_PLACAR
            )
        )

        mouse_sobre = botao.collidepoint(
            mouse_pos
        )

        cor_botao = (
            (0, 200, 0)
            if mouse_sobre
            else (0, 150, 0)
        )

        pygame.draw.rect(
            tela,
            cor_botao,
            botao,
            border_radius=8
        )

        texto_botao = fonte.render(
            "Recomeçar",
            True,
            (255, 255, 255)
        )

        tela.blit(
            texto_botao,
            (
                botao.centerx
                - texto_botao.get_width() // 2,

                botao.centery
                - texto_botao.get_height() // 2
            )
        )

    texto_pontuacao = fonte.render(
        str(pontuacao),
        True,
        (255, 255, 255)
    )

    tela.blit(
        texto_pontuacao,
        (
            COLUNAS * TAMANHO
            - texto_pontuacao.get_width()
            - 10,
            5
        )
    )

    pygame.display.update()

    clock.tick(6)