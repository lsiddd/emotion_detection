"""
This module contains the computer vision related functions for the application.
"""

import cv2
from ultralytics import YOLO
from deepface import DeepFace

from config import LIMIAR_CONFIANCA_OBJETO
from ui import desenhar_caixa_objeto_moderna, desenhar_caixa_emocao_moderna
from utils import toast

def detectar_objetos(frame, model_objetos, animacao_manager, objetos_detectados_anteriores):
    """Detecta objetos no frame usando YOLOv8 e desenha as caixas delimitadoras."""
    results_objetos = model_objetos(frame, stream=True, verbose=False)
    objetos_detectados_frame_pt = []
    objetos_detectados_frame_en = []
    cor_index = 0

    for r in results_objetos:
        for box in r.boxes:
            if box.conf[0] > LIMIAR_CONFIANCA_OBJETO:
                nome_classe_en = model_objetos.names[int(box.cls[0])]
                objetos_detectados_frame_en.append(nome_classe_en)

                nome_objeto_pt = desenhar_caixa_objeto_moderna(frame, box, cor_index, animacao_manager, model_objetos)
                objetos_detectados_frame_pt.append(nome_objeto_pt)

                if nome_objeto_pt not in objetos_detectados_anteriores:
                    toast(f"Novo objeto: {nome_objeto_pt}")
                    objetos_detectados_anteriores.add(nome_objeto_pt)

                cor_index += 1
    
    return objetos_detectados_frame_pt, objetos_detectados_frame_en, results_objetos

def detectar_emocoes(frame, ultimo_tempo_analise, cache_emocoes, grafico_emocoes):
    """Detecta emoções no frame usando DeepFace e desenha as caixas delimitadoras."""
    emocoes_detectadas_frame = []
    tempo_atual = cv2.getTickCount() / cv2.getTickFrequency()

    if tempo_atual - ultimo_tempo_analise >= 1.0:
        ultimo_tempo_analise = tempo_atual
        try:
            resultados_analise = DeepFace.analyze(
                frame, actions=['emotion'], enforce_detection=False, detector_backend='ssd'
            )
            
            cache_emocoes.clear()
            for i, rosto in enumerate(resultados_analise):
                regiao = rosto['region']
                cache_emocoes[i] = {
                    "box": (regiao['x'], regiao['y'], regiao['w'], regiao['h']),
                    "emotion": rosto['dominant_emotion']
                }
        except:
            cache_emocoes.clear()
    
    for rosto_id, dados in cache_emocoes.items():
        emocao = desenhar_caixa_emocao_moderna(frame, dados, grafico_emocoes)
        emocoes_detectadas_frame.append(emocao)
        
    return emocoes_detectadas_frame, ultimo_tempo_analise, cache_emocoes
