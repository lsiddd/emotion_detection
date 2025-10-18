"""
This module contains the configuration constants for the application.
"""

# Game states
ESTADO_ONBOARDING = 0
ESTADO_EXPLICANDO_DESAFIO = 1
ESTADO_JOGANDO = 2
ESTADO_CELEBRANDO = 3
ESTADO_PAUSADO = 4

# Vibrant colors in BGR format
CORES_VIBRANTES = [
    (255, 100, 100),  # Vibrant blue
    (100, 255, 100),  # Vibrant green
    (100, 100, 255),  # Vibrant red
    (255, 255, 100),  # Vibrant cyan
    (255, 100, 255),  # Vibrant magenta
    (100, 255, 255),  # Vibrant yellow
    (200, 150, 255),  # Vibrant pink
    (150, 255, 200),  # Vibrant light green
]

COR_INTERFACE = (50, 50, 50)       # Interface background color
COR_TEXTO_PRINCIPAL = (255, 255, 255)  # White
COR_TEXTO_SECUNDARIO = (200, 200, 200) # Light gray
COR_SUCESSO = (100, 255, 100)     # Green for successes
COR_ALERTA = (100, 200, 255)      # Orange for alerts

# Detection settings
INTERVALO_ANALISE_EMOCAO = 1.0
LIMIAR_CONFIANCA_OBJETO = 0.5
