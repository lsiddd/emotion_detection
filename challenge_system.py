"""
This module contains the challenge system for the application.
"""

import time
import random
from collections import deque

class SistemaDesafios:
    def __init__(self):
        self.desafio_atual = None
        self.objetos_encontrados = set()
        self.emocao_alvo_atingida = False
        self.tempo_inicio_desafio = 0
        self.desafios_completos = 0
        self.tempo_gasto_ultimo = 0
        self.historico_desafios = deque(maxlen=5)  # Guarda últimos 5 desafios
        self.pool_desafios = []
        self.snapshot_conclusao = None  # Frame capturado no momento da conclusão
        self.delay_inicial = 3.0  # 3 segundos de delay antes de poder completar
        self._inicializar_pool_desafios()

    def _inicializar_pool_desafios(self):
        """Cria pool variado de desafios"""
        self.pool_desafios = [
            # Desafios de objetos - níveis variados
            {"tipo": "objetos", "meta": 1, "descricao": "Encontre qualquer objeto",
             "dica": "Mostre rapidamente um objeto qualquer"},
            {"tipo": "objetos", "meta": 2, "descricao": "Encontre 2 objetos diferentes",
             "dica": "Mostre objetos simples: celular, caneta, garrafa"},
            {"tipo": "objetos", "meta": 3, "descricao": "Encontre 3 objetos diferentes",
             "dica": "Use objetos ao seu redor"},
            {"tipo": "objetos", "meta": 4, "descricao": "Encontre 4 objetos diferentes",
             "dica": "Combine varios tipos de objetos"},
            {"tipo": "objetos", "meta": 5, "descricao": "Desafio avancado: 5 objetos",
             "dica": "Mostre objetos variados para a IA"},
            {"tipo": "objetos", "meta": 6, "descricao": "Desafio expert: 6 objetos diferentes",
             "dica": "Tente usar objetos de categorias diferentes"},
            {"tipo": "objetos", "meta": 7, "descricao": "Desafio mestre: 7 objetos",
             "dica": "Combine muitos objetos diferentes"},

            # Desafios de emoções - todas as emoções
            {"tipo": "emocao", "emocao": "happy", "descricao": "Mostre felicidade",
             "dica": "Sorria bem grande para a camera"},
            {"tipo": "emocao", "emocao": "sad", "descricao": "Mostre tristeza",
             "dica": "Faca uma expressao triste e desanimada"},
            {"tipo": "emocao", "emocao": "surprise", "descricao": "Mostre surpresa",
             "dica": "Abra bem a boca e arregale os olhos"},
            {"tipo": "emocao", "emocao": "angry", "descricao": "Mostre raiva",
             "dica": "Franza a testa e mostre uma cara seria"},
            {"tipo": "emocao", "emocao": "fear", "descricao": "Mostre medo",
             "dica": "Faca uma expressao assustada"},
            {"tipo": "emocao", "emocao": "neutral", "descricao": "Mantenha expressao neutra",
             "dica": "Relaxe o rosto, sem expressar emocao"},
            {"tipo": "emocao", "emocao": "disgust", "descricao": "Mostre nojo",
             "dica": "Faca uma cara de nojo ou repulsa"},

            # Desafios específicos de categorias - objetos comuns
            {"tipo": "categoria", "categoria": "person", "meta": 1,
             "descricao": "Mostre uma pessoa na camera",
             "dica": "Posicione-se em frente a camera"},
            {"tipo": "categoria", "categoria": "book", "meta": 1,
             "descricao": "Encontre um livro",
             "dica": "Mostre um livro para a camera"},
            {"tipo": "categoria", "categoria": "cell phone", "meta": 1,
             "descricao": "Mostre um celular",
             "dica": "Use seu smartphone na frente da camera"},
            {"tipo": "categoria", "categoria": "cup", "meta": 1,
             "descricao": "Encontre uma xicara ou copo",
             "dica": "Pegue uma xicara, copo ou caneca"},
            {"tipo": "categoria", "categoria": "bottle", "meta": 1,
             "descricao": "Encontre uma garrafa",
             "dica": "Mostre uma garrafa ou recipiente"},
            {"tipo": "categoria", "categoria": "laptop", "meta": 1,
             "descricao": "Mostre um notebook",
             "dica": "Posicione a camera para ver seu notebook"},
            {"tipo": "categoria", "categoria": "mouse", "meta": 1,
             "descricao": "Encontre um mouse de computador",
             "dica": "Mostre o mouse do seu computador"},
            {"tipo": "categoria", "categoria": "keyboard", "meta": 1,
             "descricao": "Mostre um teclado",
             "dica": "Posicione o teclado na frente da camera"},
            {"tipo": "categoria", "categoria": "chair", "meta": 1,
             "descricao": "Mostre uma cadeira",
             "dica": "Posicione a camera para ver uma cadeira"},
            {"tipo": "categoria", "categoria": "backpack", "meta": 1,
             "descricao": "Encontre uma mochila",
             "dica": "Mostre uma mochila para a camera"},
            {"tipo": "categoria", "categoria": "handbag", "meta": 1,
             "descricao": "Encontre uma bolsa",
             "dica": "Mostre uma bolsa ou sacola"},
            {"tipo": "categoria", "categoria": "clock", "meta": 1,
             "descricao": "Encontre um relogio",
             "dica": "Mostre um relogio de parede ou de pulso"},
            {"tipo": "categoria", "categoria": "banana", "meta": 1,
             "descricao": "Encontre uma banana",
             "dica": "Pegue uma banana e mostre para a camera"},
            {"tipo": "categoria", "categoria": "apple", "meta": 1,
             "descricao": "Encontre uma maca",
             "dica": "Mostre uma maca para a camera"},
            {"tipo": "categoria", "categoria": "orange", "meta": 1,
             "descricao": "Encontre uma laranja",
             "dica": "Pegue uma laranja e mostre"},
            {"tipo": "categoria", "categoria": "umbrella", "meta": 1,
             "descricao": "Encontre um guarda-chuva",
             "dica": "Mostre um guarda-chuva"},
            {"tipo": "categoria", "categoria": "scissors", "meta": 1,
             "descricao": "Encontre uma tesoura",
             "dica": "Pegue uma tesoura e mostre"},

            # Desafios combinados
            {"tipo": "combo_objetos", "categorias": ["person", "cell phone"], "meta": 2,
             "descricao": "Mostre voce mesmo com um celular",
             "dica": "Segure seu celular na frente da camera"},
            {"tipo": "combo_objetos", "categorias": ["person", "book"], "meta": 2,
             "descricao": "Mostre voce mesmo com um livro",
             "dica": "Segure um livro na frente da camera"},
            {"tipo": "combo_objetos", "categorias": ["person", "cup"], "meta": 2,
             "descricao": "Mostre voce mesmo com uma xicara",
             "dica": "Segure uma xicara ou copo"},
        ]

    def gerar_novo_desafio(self):
        """Gera novo desafio evitando repetições recentes"""
        # Filtra desafios que não estão no histórico recente
        desafios_disponiveis = [
            d for d in self.pool_desafios
            if self._chave_desafio(d) not in self.historico_desafios
        ]

        # Se todos foram usados recentemente, limpa histórico parcialmente
        if not desafios_disponiveis:
            self.historico_desafios.clear()
            desafios_disponiveis = self.pool_desafios

        # Escolhe aleatoriamente
        self.desafio_atual = random.choice(desafios_disponiveis)

        # Adiciona ao histórico
        self.historico_desafios.append(self._chave_desafio(self.desafio_atual))

        # Reset do estado
        self.objetos_encontrados.clear()
        self.emocao_alvo_atingida = False
        self.tempo_inicio_desafio = time.time()

    def _chave_desafio(self, desafio):
        """Cria chave única para identificar desafio"""
        if desafio["tipo"] == "objetos":
            return f"obj_{desafio['meta']}"
        elif desafio["tipo"] == "emocao":
            return f"emo_{desafio['emocao']}"
        elif desafio["tipo"] == "categoria":
            return f"cat_{desafio['categoria']}"
        elif desafio["tipo"] == "combo_objetos":
            return f"combo_{'_'.join(sorted(desafio['categorias']))}"
        return "unknown"

    def verificar_progresso(self, objetos_detectados_en, objetos_detectados_pt, emocoes_detectadas, tempo_atual):
        """
        Verifica progresso do desafio
        objetos_detectados_en: nomes em inglês (como vem do YOLO)
        objetos_detectados_pt: nomes em português (traduzidos)
        """
        if not self.desafio_atual:
            return False

        # Verifica delay inicial (3 segundos após iniciar desafio)
        if tempo_atual - self.tempo_inicio_desafio < self.delay_inicial:
            return False

        if self.desafio_atual["tipo"] == "objetos":
            for obj in objetos_detectados_pt:
                self.objetos_encontrados.add(obj)

            if len(self.objetos_encontrados) >= self.desafio_atual["meta"]:
                self.desafios_completos += 1
                return True

        elif self.desafio_atual["tipo"] == "emocao":
            emocao_alvo = self.desafio_atual["emocao"]
            if emocao_alvo in emocoes_detectadas:
                self.emocao_alvo_atingida = True
                self.desafios_completos += 1
                return True

        elif self.desafio_atual["tipo"] == "categoria":
            # Verifica se a categoria específica foi detectada (usa nome em inglês)
            categoria_alvo = self.desafio_atual["categoria"]
            if categoria_alvo in objetos_detectados_en:
                self.desafios_completos += 1
                return True

        elif self.desafio_atual["tipo"] == "combo_objetos":
            # Verifica se todas as categorias foram detectadas (usa nomes em inglês)
            categorias_alvo = set(self.desafio_atual["categorias"])
            categorias_detectadas = set(objetos_detectados_en)

            if categorias_alvo.issubset(categorias_detectadas):
                self.desafios_completos += 1
                return True

        return False
