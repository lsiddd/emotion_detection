"""
This module contains the game state machine for the application.
"""

import cv2
import time
import numpy as np

from config import (
    ESTADO_ONBOARDING,
    ESTADO_EXPLICANDO_DESAFIO,
    ESTADO_JOGANDO,
    ESTADO_CELEBRANDO,
    ESTADO_PAUSADO,
)
from ui import (
    desenhar_estado_explicando,
    desenhar_estado_celebrando,
    desenhar_topbar,
    tela_onboarding,
    criar_gradiente,
)
from utils import desenhar_toasts, toast

def handle_pause_state(frame, fps):
    """Handles the paused state of the game."""
    altura, largura = frame.shape[:2]

    # Overlay de pausa
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (largura, altura), (0, 0, 0), -1)
    cv2.addWeighted(frame, 0.5, overlay, 0.5, 0, frame)

    # Desenha topbar mesmo pausado
    desenhar_topbar(frame, texto="Demo IA - Escola UFPA", subt="PAUSADO", fps=fps)

    # Mensagem de pausa
    cv2.putText(frame, "JOGO PAUSADO", (largura // 2 - 150, altura // 2),
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
    cv2.putText(frame, "Pressione [P] para continuar", (largura // 2 - 180, altura // 2 + 50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (180, 220, 255), 2)

    # Desenha toasts
    desenhar_toasts(frame)

    return frame

def handle_explaining_state(frame, sistema_desafios, tempo_transicao, fps):
    """Handles the explaining state of the game."""
    tempo_atual = time.time()
    tempo_restante = max(0, tempo_transicao - tempo_atual)

    # Desenha tela de explicação
    desenhar_estado_explicando(frame, sistema_desafios, tempo_restante)

    # Desenha topbar simplificada
    desenhar_topbar(frame, texto="Demo IA - Escola UFPA", subt="Leia o desafio", fps=fps)

    return frame, tempo_atual >= tempo_transicao

def handle_celebrating_state(frame, sistema_desafios, tempo_transicao, fps):
    """Handles the celebrating state of the game."""
    tempo_atual = time.time()
    tempo_restante = max(0, tempo_transicao - tempo_atual)

    # Desenha tela de celebração
    desenhar_estado_celebrando(frame, sistema_desafios, tempo_restante)

    # Desenha topbar
    desenhar_topbar(frame, texto="Demo IA - Escola UFPA", subt="Parabens!", fps=fps)

    return frame, tempo_atual >= tempo_transicao

def handle_onboarding_state(cap, janela):
    """Handles the onboarding state of the game."""
    ret, frame_teste = cap.read()
    if ret:
        altura_tela, largura_tela = frame_teste.shape[:2]
        tela_onboarding(janela, largura_tela, altura_tela)
    toast("Bem-vindo! Vamos comecar!")

def handle_loading_state(cap, janela):
    """Handles the loading state of the game."""
    ret, frame = cap.read()
    if ret:
        altura, largura = frame.shape[:2]
        frame_loading = np.zeros((altura, largura, 3), dtype=np.uint8)
        
        # Gradiente de fundo
        criar_gradiente(frame_loading, 0, 0, largura, altura, (20, 20, 50), (50, 20, 80))
        
        cv2.putText(frame_loading, "Carregando IA...", (largura//2 - 120, altura//2 - 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        cv2.putText(frame_loading, "Escola de Aplicacao UFPA", (largura//2 - 180, altura//2 + 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)

        cv2.imshow(janela, frame_loading)
        cv2.waitKey(1)
