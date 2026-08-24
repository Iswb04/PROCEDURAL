import pygame
import time

from snake import Snake

from map import (
    gerar_mapa,
    gerar_comida
)

from ollama import (
    iniciar_ia,
    pegar_resultado
)


COLUNAS = 20
LINHAS = 20
TAMANHO = 30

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

fonte = pygame.font.Font(
    None,
    40
)

fonte_game_over = pygame.font.Font(
    None,
    80
)

fonte_contagem = pygame.font.Font(
    None,
    100
)


cobra = Snake(
    COLUNAS,
    LINHAS
)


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

    cobra.reset()

    obstaculos = set()
    comida = None

    pontuacao = 0

    jogando = False
    contagem = True
    game_over = False

    mapa_gerado = False

    inicio_contagem = time.time()


def aplicar_mapa():

    global obstaculos
    global comida

    parametros = pegar_resultado()

    if parametros is None:
        return False

    obstaculos = gerar_mapa(
        parametros,
        cobra.corpo,
        cobra.direcao,
        COLUNAS,
        LINHAS
    )

    comida = gerar_comida(
        cobra.corpo,
        obstaculos,
        COLUNAS,
        LINHAS
    )

    return True


iniciar_jogo()


while True:

    mouse_pos = pygame.mouse.get_pos()

    botao = pygame.Rect(
        200,
        350 + ALTURA_PLACAR,
        200,
        60
    )


    # Eventos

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


    # Contagem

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


    # Esperando IA gerar o primeiro mapa

    elif not mapa_gerado:

        if aplicar_mapa():

            mapa_gerado = True
            jogando = True

            iniciar_ia()


    # Jogo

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

                # Usa o mapa que a IA já estava preparando

                if aplicar_mapa():

                    pass

                else:

                    # Caso a IA ainda não tenha terminado,
                    # mantém o mapa atual

                    comida = gerar_comida(
                        cobra.corpo,
                        obstaculos,
                        COLUNAS,
                        LINHAS
                    )

                iniciar_ia()


            else:

                cobra.diminuir()


        # Cobra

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


        # Obstáculos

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


        # Comida

        if comida is not None:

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


    # Game Over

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


    # Pontuação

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


pygame.quit()