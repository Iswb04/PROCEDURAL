class Snake:

    def __init__(self, colunas, linhas):

        self.colunas = colunas
        self.linhas = linhas

        self.reset()

    def reset(self):

        self.corpo = [
            (
                self.colunas // 2,
                self.linhas // 2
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