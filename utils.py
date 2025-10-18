"""
This module contains utility functions for the application.
"""

import time
import cv2
from collections import deque

_toasts = deque(maxlen=3)

def toast(msg, tempo=1.5):
    """Adiciona uma mensagem toast temporária"""
    _toasts.append((msg, time.time() + tempo))

def desenhar_toasts(frame):
    """Desenha mensagens toast na tela"""
    y = 70
    for msg, expira in list(_toasts):
        if time.time() > expira:
            _toasts.popleft()
            continue

        # Calcula tamanho do texto
        (w_texto, h_texto), _ = cv2.getTextSize(msg, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)

        # Fundo do toast com sombra
        overlay = frame.copy()
        cv2.rectangle(overlay, (16, y-24), (26 + w_texto + 10, y+10), (50, 50, 50), -1)
        cv2.addWeighted(frame, 0.7, overlay, 0.3, 0, frame)

        # Bordinha colorida
        cv2.rectangle(frame, (16, y-24), (26 + w_texto + 10, y+10), (100, 255, 255), 2)

        # Texto
        cv2.putText(frame, msg, (24, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        y += 40
