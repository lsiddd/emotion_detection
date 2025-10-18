"""
This module contains the UI-related functions and classes for the application.
"""

import cv2
import time
import math
import random
import numpy as np
from collections import deque, defaultdict

from config import (
    CORES_VIBRANTES,
    COR_TEXTO_PRINCIPAL,
    COR_TEXTO_SECUNDARIO,
    COR_SUCESSO,
)
from data import TRADUCAO_EMOCOES, TRADUCAO_CLASSES_YOLO

class GraficoEmocoes:
    def __init__(self, max_pontos=30):
        self.historico = deque(maxlen=max_pontos)
        self.contadores = defaultdict(int)
        
    def adicionar_emocao(self, emocao):
        timestamp = time.time()
        self.historico.append((timestamp, emocao))
        self.contadores[emocao] += 1
        
    def desenhar_grafico(self, frame, x, y, largura, altura):
        # Fundo do gráfico com gradiente
        overlay = frame.copy()
        cv2.rectangle(overlay, (x, y), (x + largura, y + altura), (40, 40, 40), -1)
        cv2.addWeighted(frame, 0.7, overlay, 0.3, 0, frame)
        
        # Título
        cv2.putText(frame, "Historico de Emocoes", (x + 10, y + 25), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, COR_TEXTO_PRINCIPAL, 2)
        
        if len(self.historico) < 2:
            return
            
        # Desenha linha do tempo das emoções
        cores_emocoes = {
            'happy': (100, 255, 100), 'sad': (255, 100, 100),
            'angry': (100, 100, 255), 'surprise': (255, 255, 100),
            'fear': (150, 100, 255), 'disgust': (100, 150, 255),
            'neutral': (200, 200, 200)
        }
        
        pontos_y = y + 50
        espaco_x = largura // max(len(self.historico), 1)
        
        for i, (timestamp, emocao) in enumerate(self.historico):
            cor = cores_emocoes.get(emocao, (255, 255, 255))
            px = x + 10 + i * espaco_x
            cv2.circle(frame, (px, pontos_y), 3, cor, -1)
            
        # Estatísticas das emoções
        y_stats = y + 80
        for i, (emocao, count) in enumerate(list(self.contadores.items())[:4]):
            emocao_pt = TRADUCAO_EMOCOES.get(emocao, emocao)
            texto = f"{emocao_pt}: {count}"
            cv2.putText(frame, texto, (x + 10, y_stats + i * 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, COR_TEXTO_SECUNDARIO, 1)

class AnimacaoDeteccao:
    def __init__(self):
        self.animacoes_ativas = []
        
    def adicionar_animacao(self, x, y, tipo="novo_objeto"):
        animacao = {
            'x': x, 'y': y, 'tipo': tipo,
            'frame_inicio': time.time(),
            'duracao': 1.0
        }
        self.animacoes_ativas.append(animacao)
        
    def atualizar_animacoes(self, frame):
        tempo_atual = time.time()
        animacoes_para_remover = []
        
        for animacao in self.animacoes_ativas:
            progresso = (tempo_atual - animacao['frame_inicio']) / animacao['duracao']
            
            if progresso >= 1.0:
                animacoes_para_remover.append(animacao)
                continue
                
            # Efeito de pulsação
            raio = int(20 * (1 - progresso) + 5)
            alpha = int(255 * (1 - progresso))
            
            # Criar overlay para transparência
            overlay = frame.copy()
            cv2.circle(overlay, (animacao['x'], animacao['y']), raio, (100, 255, 255), 2)
            cv2.addWeighted(frame, 1 - progresso * 0.3, overlay, progresso * 0.3, 0, frame)
            
        # Remove animações terminadas
        for animacao in animacoes_para_remover:
            self.animacoes_ativas.remove(animacao)

def criar_gradiente(frame, x1, y1, x2, y2, cor1, cor2):
    """Cria um gradiente entre duas cores"""
    overlay = frame.copy()
    altura = y2 - y1
    
    for i in range(altura):
        ratio = i / altura
        cor_atual = (
            int(cor1[0] * (1 - ratio) + cor2[0] * ratio),
            int(cor1[1] * (1 - ratio) + cor2[1] * ratio),
            int(cor1[2] * (1 - ratio) + cor2[2] * ratio)
        )
        cv2.line(overlay, (x1, y1 + i), (x2, y1 + i), cor_atual, 1)
    
    cv2.addWeighted(frame, 0.7, overlay, 0.3, 0, frame)

def desenhar_sombra(frame, x, y, w, h, offset=3):
    """Desenha uma sombra para dar profundidade"""
    overlay = frame.copy()
    cv2.rectangle(overlay, (x + offset, y + offset), (x + w + offset, y + h + offset), 
                 (0, 0, 0), -1)
    cv2.addWeighted(frame, 0.9, overlay, 0.1, 0, frame)

def desenhar_caixa_objeto_moderna(frame, box, cor_index, animacao_manager, model_objetos):
    """Desenha caixa de objeto com visual moderno"""
    x1, y1, x2, y2 = map(int, box.xyxy[0])
    confianca = float(box.conf[0])
    nome_classe_en = model_objetos.names[int(box.cls[0])]
    nome_classe_pt = TRADUCAO_CLASSES_YOLO.get(nome_classe_en, nome_classe_en)

    # Cor vibrante baseada no índice
    cor = CORES_VIBRANTES[cor_index % len(CORES_VIBRANTES)]

    # Desenha sombra
    desenhar_sombra(frame, x1, y1, x2-x1, y2-y1)

    # Retângulo principal com bordas arredondadas (simuladas)
    cv2.rectangle(frame, (x1, y1), (x2, y2), cor, 3)
    cv2.rectangle(frame, (x1-1, y1-1), (x2+1, y2+1), (255, 255, 255), 1)

    # Fundo do label com gradiente
    label_w, label_h = 200, 30
    overlay = frame.copy()
    cv2.rectangle(overlay, (x1, y1-label_h-5), (x1+label_w, y1), cor, -1)
    cv2.addWeighted(frame, 0.8, overlay, 0.2, 0, frame)

    # Texto
    rotulo = f"{nome_classe_pt} {confianca:.0%}"
    cv2.putText(frame, rotulo, (x1 + 5, y1 - 10), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(frame, rotulo, (x1 + 5, y1 - 10), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    
    # Adiciona animação para nova detecção
    centro_x, centro_y = (x1 + x2) // 2, (y1 + y2) // 2
    if random.random() < 0.1:  # 10% chance de animação
        animacao_manager.adicionar_animacao(centro_x, centro_y)
    
    return nome_classe_pt

def desenhar_caixa_emocao_moderna(frame, dados_rosto, grafico_emocoes):
    """Desenha caixa de emoção com visual moderno"""
    x, y, w, h = dados_rosto["box"]
    emocao_en = dados_rosto["emotion"]
    emocao_pt = TRADUCAO_EMOCOES.get(emocao_en, emocao_en)
    
    # Cores específicas para emoções
    cores_emocoes = {
        'happy': (100, 255, 100), 'sad': (255, 100, 100),
        'angry': (100, 100, 255), 'surprise': (255, 255, 100),
        'fear': (150, 100, 255), 'disgust': (100, 150, 255),
        'neutral': (200, 200, 200)
    }
    
    cor = cores_emocoes.get(emocao_en, (200, 200, 200))
    
    # Desenha sombra
    desenhar_sombra(frame, x, y, w, h)
    
    # Retângulo principal
    cv2.rectangle(frame, (x, y), (x + w, y + h), cor, 3)
    cv2.rectangle(frame, (x-1, y-1), (x + w + 1, y + h + 1), (255, 255, 255), 1)
    
    # Label da emoção com fundo
    overlay = frame.copy()
    cv2.rectangle(overlay, (x, y-35), (x + 150, y), cor, -1)
    cv2.addWeighted(frame, 0.8, overlay, 0.2, 0, frame)
    
    cv2.putText(frame, emocao_pt, (x + 5, y - 10), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(frame, emocao_pt, (x + 5, y - 10), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 1)
    
    # Adiciona ao gráfico
    grafico_emocoes.adicionar_emocao(emocao_en)
    
    return emocao_en

def criar_snapshot_conclusao(frame, desafio, cache_emocoes, results_objetos):
    """Cria um snapshot do momento de conclusão do desafio"""
    if desafio["tipo"] == "emocao":
        # Para emoções, captura o rosto detectado
        if cache_emocoes:
            # Pega o primeiro rosto detectado
            rosto_id, dados = list(cache_emocoes.items())[0]
            x, y, w, h = dados["box"]

            # Adiciona margem
            margin = 20
            x1 = max(0, x - margin)
            y1 = max(0, y - margin)
            x2 = min(frame.shape[1], x + w + margin)
            y2 = min(frame.shape[0], y + h + margin)

            # Recorta rosto
            snapshot = frame[y1:y2, x1:x2].copy()
            return snapshot

    elif desafio["tipo"] in ["objetos", "categoria", "combo_objetos"]:
        # Para objetos, captura a região com os objetos detectados
        if results_objetos:
            # Encontra bounding box que engloba todos os objetos
            min_x, min_y = float('inf'), float('inf')
            max_x, max_y = 0, 0

            for r in results_objetos:
                for box in r.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    min_x = min(min_x, x1)
                    min_y = min(min_y, y1)
                    max_x = max(max_x, x2)
                    max_y = max(max_y, y2)

            if min_x < float('inf'):
                # Adiciona margem
                margin = 30
                x1 = max(0, min_x - margin)
                y1 = max(0, min_y - margin)
                x2 = min(frame.shape[1], max_x + margin)
                y2 = min(frame.shape[0], max_y + margin)

                # Recorta região
                snapshot = frame[y1:y2, x1:x2].copy()
                return snapshot

    # Fallback: retorna frame completo reduzido
    return cv2.resize(frame, (320, 240))

def desenhar_interface_lateral_simplificada(frame, sistema_desafios, tempo_atual):
    """Desenha interface lateral SIMPLIFICADA focada no desafio (para estado JOGANDO)"""
    altura, largura = frame.shape[:2]

    # Caixa compacta no canto superior direito (não toma toda lateral)
    box_w, box_h = 280, 200
    x = largura - box_w - 20
    y = 60  # Logo abaixo da topbar

    # Fundo semi-transparente
    overlay = frame.copy()
    cv2.rectangle(overlay, (x, y), (x + box_w, y + box_h), (40, 40, 80), -1)
    cv2.addWeighted(frame, 0.7, overlay, 0.3, 0, frame)

    # Bordinha
    cv2.rectangle(frame, (x, y), (x + box_w, y + box_h), (100, 255, 255), 2)

    if not sistema_desafios.desafio_atual:
        return

    desafio = sistema_desafios.desafio_atual
    y_text = y + 35

    # Título
    cv2.putText(frame, "DESAFIO ATUAL", (x + 20, y_text),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    y_text += 40

    # Descrição (quebrada em linhas)
    palavras = desafio["descricao"].split()
    linha = ""
    for palavra in palavras:
        if len(linha + palavra) < 23:
            linha += palavra + " "
        else:
            cv2.putText(frame, linha, (x + 20, y_text),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            y_text += 25
            linha = palavra + " "
    if linha:
        cv2.putText(frame, linha, (x + 20, y_text),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        y_text += 35

    # Aviso de delay inicial
    tempo_desde_inicio = tempo_atual - sistema_desafios.tempo_inicio_desafio
    if tempo_desde_inicio < sistema_desafios.delay_inicial:
        tempo_restante = sistema_desafios.delay_inicial - tempo_desde_inicio
        cv2.putText(frame, f"Preparar: {int(tempo_restante + 1)}s",
                   (x + 20, y_text), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 200, 100), 2)
        y_text += 30

    # Progresso
    if desafio["tipo"] == "objetos":
        progresso = len(sistema_desafios.objetos_encontrados)
        meta = desafio["meta"]

        cv2.putText(frame, f"Progresso: {progresso}/{meta}",
                   (x + 20, y_text), cv2.FONT_HERSHEY_SIMPLEX, 0.6, COR_SUCESSO, 2)
        y_text += 25

        # Barra de progresso
        barra_w = 200
        barra_h = 12
        progresso_pct = min(progresso / meta, 1.0) if meta > 0 else 0

        # Fundo da barra
        cv2.rectangle(frame, (x + 20, y_text), (x + 20 + barra_w, y_text + barra_h), (50, 50, 50), -1)

        # Progresso da barra (com cor gradiente)
        if progresso_pct > 0:
            cor_barra = COR_SUCESSO if progresso_pct >= 1.0 else (100, 200, 255)
            cv2.rectangle(frame, (x + 20, y_text),
                         (x + 20 + int(barra_w * progresso_pct), y_text + barra_h),
                         cor_barra, -1)
    elif desafio["tipo"] == "emocao":
        emocao_alvo = TRADUCAO_EMOCOES.get(desafio["emocao"], desafio["emocao"])
        cv2.putText(frame, f"Mostre: {emocao_alvo}",
                   (x + 20, y_text), cv2.FONT_HERSHEY_SIMPLEX, 0.6, COR_SUCESSO, 2)
    elif desafio["tipo"] in ["categoria", "combo_objetos"]:
        cv2.putText(frame, "Aguardando deteccao...",
                   (x + 20, y_text), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

def desenhar_interface_lateral(frame, sistema_desafios, objetos_detectados_frame):
    """Desenha interface lateral com informações (versão completa - não usada no JOGANDO)"""
    altura, largura = frame.shape[:2]
    x_painel = largura - 300

    # Fundo do painel com gradiente
    criar_gradiente(frame, x_painel, 0, largura, altura, (30, 30, 30), (60, 60, 60))

    # Linha separadora
    cv2.line(frame, (x_painel, 0), (x_painel, altura), (100, 100, 100), 2)

    y_pos = 30

    # Título
    cv2.putText(frame, "DESAFIOS IA", (x_painel + 20, y_pos),
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, COR_TEXTO_PRINCIPAL, 2)
    y_pos += 40

    # Status do desafio atual
    if sistema_desafios.desafio_atual:
        # Fundo do desafio
        overlay = frame.copy()
        cv2.rectangle(overlay, (x_painel + 10, y_pos - 20),
                     (largura - 10, y_pos + 80), (50, 50, 150), -1)
        cv2.addWeighted(frame, 0.8, overlay, 0.2, 0, frame)

        cv2.putText(frame, "DESAFIO ATUAL:", (x_painel + 20, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, COR_TEXTO_SECUNDARIO, 1)
        y_pos += 20

        # Quebra texto do desafio
        texto = sistema_desafios.desafio_atual["descricao"]
        palavras = texto.split()
        linha_atual = ""

        for palavra in palavras:
            if len(linha_atual + palavra) < 25:
                linha_atual += palavra + " "
            else:
                cv2.putText(frame, linha_atual, (x_painel + 20, y_pos),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, COR_TEXTO_PRINCIPAL, 1)
                y_pos += 20
                linha_atual = palavra + " "

        if linha_atual:
            cv2.putText(frame, linha_atual, (x_painel + 20, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, COR_TEXTO_PRINCIPAL, 1)
            y_pos += 30

        # Progresso do desafio
        if sistema_desafios.desafio_atual["tipo"] == "objetos":
            progresso = len(sistema_desafios.objetos_encontrados)
            meta = sistema_desafios.desafio_atual["meta"]
            cv2.putText(frame, f"Progresso: {progresso}/{meta}",
                       (x_painel + 20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, COR_SUCESSO, 1)

            # Barra de progresso
            barra_w = 200
            barra_h = 10
            progresso_pct = progresso / meta if meta > 0 else 0

            # Fundo da barra
            cv2.rectangle(frame, (x_painel + 20, y_pos + 10),
                         (x_painel + 20 + barra_w, y_pos + 10 + barra_h), (50, 50, 50), -1)

            # Progresso da barra
            if progresso_pct > 0:
                cv2.rectangle(frame, (x_painel + 20, y_pos + 10),
                             (x_painel + 20 + int(barra_w * progresso_pct), y_pos + 10 + barra_h),
                             COR_SUCESSO, -1)

        y_pos += 40

    # Estatísticas
    cv2.putText(frame, f"Desafios Completos: {sistema_desafios.desafios_completos}",
               (x_painel + 20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, COR_SUCESSO, 1)
    y_pos += 25

    cv2.putText(frame, f"Objetos neste frame: {len(objetos_detectados_frame)}",
               (x_painel + 20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, COR_TEXTO_SECUNDARIO, 1)

def tela_onboarding(janela, w, h):
    """Tela inicial de onboarding mostrando instruções"""
    frame = np.zeros((h, w, 3), dtype=np.uint8)

    # Gradiente de fundo
    criar_gradiente(frame, 0, 0, w, h, (20, 20, 50), (50, 20, 80))

    # Textos de introdução
    textos = [
        ("Bem-vindo a Demo de IA!", 1.2, (240, 240, 240), 3),
        ("", 0.5, (200, 200, 200), 1),  # Espaço
        ("Detecto objetos e expressoes faciais", 0.8, (180, 220, 255), 2),
        ("Teclas: [N]=novo desafio  [Q]=sair  [P]=pausar", 0.7, (180, 220, 255), 2),
        ("", 0.5, (200, 200, 200), 1),  # Espaço
        ("Dica: Olhe para a camera com boa postura", 0.8, (100, 255, 100), 2),
        ("Certifique-se de ter boa iluminacao!", 0.8, (100, 255, 100), 2),
    ]

    y = h // 4
    for texto, tamanho, cor, espessura in textos:
        if texto:  # Ignora linhas vazias (espaços)
            cv2.putText(frame, texto, (w // 8, y), cv2.FONT_HERSHEY_SIMPLEX, tamanho, cor, espessura)
        y += 60

    # Contador regressivo
    for i in range(10, 0, -1):
        frame_temp = frame.copy()
        cv2.putText(frame_temp, f"Iniciando em {i}...", (w // 2 - 100, h - 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 100), 2)
        cv2.imshow(janela, frame_temp)
        cv2.waitKey(1000)

def desenhar_topbar(frame, texto="Demo IA - Escola UFPA", subt="Modo: Desafios", fps=0):
    """Desenha barra superior com informações"""
    h, w = frame.shape[:2]

    # Fundo semi-transparente
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 48), (30, 30, 30), -1)
    cv2.addWeighted(overlay, 0.9, frame, 0.1, 0, frame)

    # Bordinha inferior
    cv2.line(frame, (0, 48), (w, 48), (100, 255, 255), 2)

    # Texto principal (esquerda)
    cv2.putText(frame, texto, (16, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    # Subtítulo (direita)
    cv2.putText(frame, subt, (w - 320, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 220, 255), 2)

    # FPS (centro-direita)
    cv2.putText(frame, f"FPS: {fps:.1f}", (w - 520, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 255, 100), 2)

    # Indicador "vivo" pulsante
    tempo_atual = time.time()
    pulso = int((math.sin(tempo_atual * 3) + 1) * 127)  # Oscila entre 0-254
    cv2.circle(frame, (w - 30, 24), 8, (pulso, 100, 100), -1)

def desenhar_botoes_laterais(frame):
    """Desenha chips/botões visuais na lateral"""
    altura, largura = frame.shape[:2]
    x_base = largura - 300
    y_base = altura - 200

    botoes = [
        ("Novo Desafio [N]", (100, 255, 100)),
        ("Modo Quiz [M]", (180, 220, 255)),
        ("Pausar [P]", (255, 200, 100)),
    ]

    y = y_base
    for texto, cor in botoes:
        # Fundo do botão
        overlay = frame.copy()
        cv2.rectangle(overlay, (x_base + 10, y), (largura - 20, y + 35), cor, -1)
        cv2.addWeighted(frame, 0.8, overlay, 0.2, 0, frame)

        # Bordinha
        cv2.rectangle(frame, (x_base + 10, y), (largura - 20, y + 35), cor, 2)

        # Texto
        cv2.putText(frame, texto, (x_base + 20, y + 22),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

        y += 45

def desenhar_estado_explicando(frame, sistema_desafios, tempo_restante):
    """Desenha tela explicando o desafio antes de começar"""
    altura, largura = frame.shape[:2]

    # Escurece o fundo levemente
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (largura, altura), (0, 0, 0), -1)
    cv2.addWeighted(frame, 0.3, overlay, 0.7, 0, frame)

    # Caixa central com o desafio
    box_w, box_h = 600, 300
    box_x = (largura - box_w) // 2
    box_y = (altura - box_h) // 2

    # Fundo da caixa com gradiente
    criar_gradiente(frame, box_x, box_y, box_x + box_w, box_y + box_h, (40, 40, 80), (60, 40, 100))
    cv2.rectangle(frame, (box_x, box_y), (box_x + box_w, box_y + box_h), (100, 255, 255), 3)

    desafio = sistema_desafios.desafio_atual
    y = box_y + 60

    # Título
    cv2.putText(frame, "PROXIMO DESAFIO", (box_x + box_w//2 - 150, y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (180, 220, 255), 2)
    y += 50

    # Descrição do desafio
    cv2.putText(frame, desafio["descricao"], (box_x + 40, y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
    y += 60

    # Dica
    cv2.putText(frame, "Dica:", (box_x + 40, y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 255, 100), 2)
    y += 35

    # Quebra a dica em múltiplas linhas se necessário
    dica = desafio["dica"]
    palavras = dica.split()
    linha = ""
    for palavra in palavras:
        if len(linha + palavra) < 50:
            linha += palavra + " "
        else:
            cv2.putText(frame, linha, (box_x + 40, y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
            y += 30
            linha = palavra + " "
    if linha:
        cv2.putText(frame, linha, (box_x + 40, y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

    # Contador
    cv2.putText(frame, f"Comecando em {int(tempo_restante)}...",
               (box_x + box_w//2 - 120, box_y + box_h - 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 100), 2)

def desenhar_estado_celebrando(frame, sistema_desafios, tempo_restante):
    """Desenha tela de celebração após completar desafio"""
    altura, largura = frame.shape[:2]

    # Confete/sparkles aleatórios no fundo
    for _ in range(40):
        x = random.randint(0, largura)
        y = random.randint(0, altura)
        cor = random.choice(CORES_VIBRANTES)
        tamanho = random.randint(3, 10)

        if random.random() > 0.5:
            cv2.circle(frame, (x, y), tamanho, cor, -1)
        else:
            cv2.rectangle(frame, (x, y), (x + tamanho, y + tamanho), cor, -1)

    # Caixa central - ajustada para incluir snapshot
    box_w, box_h = 700, 500
    box_x = (largura - box_w) // 2
    box_y = (altura - box_h) // 2

    # Fundo da caixa
    overlay = frame.copy()
    cv2.rectangle(overlay, (box_x, box_y), (box_x + box_w, box_y + box_h), (0, 200, 0), -1)
    cv2.addWeighted(frame, 0.7, overlay, 0.3, 0, frame)
    cv2.rectangle(frame, (box_x, box_y), (box_x + box_w, box_y + box_h), (100, 255, 100), 4)

    y = box_y + 50

    # Texto principal
    cv2.putText(frame, "DESAFIO COMPLETO!", (box_x + box_w//2 - 180, y),
               cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
    y += 50

    # Desenha snapshot se disponível
    if sistema_desafios.snapshot_conclusao is not None:
        snapshot = sistema_desafios.snapshot_conclusao
        snap_h, snap_w = snapshot.shape[:2]

        # Redimensiona snapshot para caber na caixa
        max_snap_w = 300
        max_snap_h = 200
        scale = min(max_snap_w / snap_w, max_snap_h / snap_h)
        new_w = int(snap_w * scale)
        new_h = int(snap_h * scale)

        snapshot_resized = cv2.resize(snapshot, (new_w, new_h))

        # Posiciona snapshot centralizado
        snap_x = box_x + (box_w - new_w) // 2
        snap_y = y

        # Copia snapshot para o frame
        frame[snap_y:snap_y+new_h, snap_x:snap_x+new_w] = snapshot_resized

        # Borda ao redor do snapshot
        cv2.rectangle(frame, (snap_x-2, snap_y-2), (snap_x+new_w+2, snap_y+new_h+2), (255, 255, 255), 2)

        y += new_h + 30
    else:
        y += 20

    # Estatísticas
    cv2.putText(frame, f"Tempo gasto: {sistema_desafios.tempo_gasto_ultimo:.1f}s",
               (box_x + box_w//2 - 130, y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    y += 40

    cv2.putText(frame, f"Total de desafios: {sistema_desafios.desafios_completos}",
               (box_x + box_w//2 - 150, y),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    y += 50

    # Instruções
    if tempo_restante > 1:
        cv2.putText(frame, f"Proximo desafio em {int(tempo_restante)}s...",
                   (box_x + box_w//2 - 160, y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 100), 2)
    else:
        cv2.putText(frame, "Ou pressione [N] para continuar agora",
                   (box_x + box_w//2 - 200, y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 220, 255), 2)
