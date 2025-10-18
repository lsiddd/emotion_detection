"""
Main module for the Emotion Detection game.
"""

import cv2
import time
from ultralytics import YOLO

from config import (
    ESTADO_EXPLICANDO_DESAFIO,
    ESTADO_JOGANDO,
    ESTADO_CELEBRANDO,
)
from challenge_system import SistemaDesafios
from ui import (
    GraficoEmocoes,
    AnimacaoDeteccao,
    desenhar_topbar,

    desenhar_interface_lateral_simplificada,
    criar_snapshot_conclusao,
)
from computer_vision import detectar_objetos, detectar_emocoes
from game_state import (
    handle_pause_state,
    handle_explaining_state,
    handle_celebrating_state,
    handle_onboarding_state,
    handle_loading_state,
)
from utils import toast, desenhar_toasts
import audio

def main():
    """Main function for the Emotion Detection game."""
    # Inicia captura de vídeo
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Erro: Nao foi possivel abrir a webcam.")
        exit()

    # Configuração da janela
    janela = 'Demo IA - Escola UFPA'
    cv2.namedWindow(janela, cv2.WINDOW_NORMAL)

    # Tela de carregamento moderna
    handle_loading_state(cap, janela)

    # Carregamento do modelo
    print("Carregando modelo YOLO...")
    model_objetos = YOLO('yolov8n.pt')
    print("Modelo carregado!")

    # Inicialização do sistema de áudio
    audio.inicializar_audio()
    audio.gerar_som_sucesso()

    # Inicialização dos sistemas
    sistema_desafios = SistemaDesafios()
    grafico_emocoes = GraficoEmocoes()
    animacao_manager = AnimacaoDeteccao()

    sistema_desafios.gerar_novo_desafio()

    # Variáveis de controle
    estado_atual = ESTADO_EXPLICANDO_DESAFIO
    tempo_transicao = time.time() + 5  # 5 segundos para ler o desafio
    ultimo_tempo_analise = 0
    ultimo_tempo_frame = time.time()
    cache_emocoes = {}
    objetos_detectados_anteriores = set()
    pausado = False

    print("Tudo pronto! Pressione 'q' para sair, 'n' para novo desafio")

    # --- TELA DE ONBOARDING ---
    handle_onboarding_state(cap, janela)

    # --- LOOP PRINCIPAL ---
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Erro ao capturar frame")
            break

        tempo_atual = time.time()

        # Calcula FPS
        delta_tempo = tempo_atual - ultimo_tempo_frame
        ultimo_tempo_frame = tempo_atual
        fps = 1 / delta_tempo if delta_tempo > 0 else 0

        # --- MÁQUINA DE ESTADOS ---
        if pausado:
            frame = handle_pause_state(frame, fps)
            cv2.imshow(janela, frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("Encerrando demo...")
                break
            elif key == ord('p'):
                pausado = False
                toast("Jogo retomado")
                print("Jogo retomado")
            continue

        elif estado_atual == ESTADO_EXPLICANDO_DESAFIO:
            frame, transicao = handle_explaining_state(frame, sistema_desafios, tempo_transicao, fps)
            if transicao:
                estado_atual = ESTADO_JOGANDO
                sistema_desafios.tempo_inicio_desafio = tempo_atual
                toast("Desafio iniciado! Boa sorte!")
            
            cv2.imshow(janela, frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("Encerrando demo...")
                break
            elif key == ord('n'):  # Pular explicação
                estado_atual = ESTADO_JOGANDO
                sistema_desafios.tempo_inicio_desafio = tempo_atual
                toast("Desafio iniciado!")
            continue

        elif estado_atual == ESTADO_CELEBRANDO:
            frame, transicao = handle_celebrating_state(frame, sistema_desafios, tempo_transicao, fps)
            if transicao:
                sistema_desafios.gerar_novo_desafio()
                estado_atual = ESTADO_EXPLICANDO_DESAFIO
                tempo_transicao = tempo_atual + 5  # 5 segundos para ler
            
            cv2.imshow(janela, frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("Encerrando demo...")
                break
            elif key == ord('n'):  # Pular para próximo desafio
                sistema_desafios.gerar_novo_desafio()
                estado_atual = ESTADO_EXPLICANDO_DESAFIO
                tempo_transicao = tempo_atual + 5
            continue

        # ESTADO: JOGANDO
        objetos_detectados_frame_pt, objetos_detectados_frame_en, results_objetos = detectar_objetos(
            frame, model_objetos, animacao_manager, objetos_detectados_anteriores
        )

        emocoes_detectadas_frame, ultimo_tempo_analise, cache_emocoes = detectar_emocoes(
            frame, ultimo_tempo_analise, cache_emocoes, grafico_emocoes
        )

        desafio_completo = sistema_desafios.verificar_progresso(
            objetos_detectados_frame_en,
            objetos_detectados_frame_pt,
            emocoes_detectadas_frame,
            tempo_atual
        )

        if desafio_completo:
            sistema_desafios.tempo_gasto_ultimo = tempo_atual - sistema_desafios.tempo_inicio_desafio
            sistema_desafios.snapshot_conclusao = criar_snapshot_conclusao(
                frame,
                sistema_desafios.desafio_atual,
                cache_emocoes,
                results_objetos
            )
            estado_atual = ESTADO_CELEBRANDO
            tempo_transicao = tempo_atual + 5
            toast("Parabens! Desafio completo!")

            # Tocar som de sucesso
            audio.tocar_som_sucesso()

        desenhar_topbar(frame, texto="Demo IA - Escola UFPA", subt="Jogando", fps=fps)
        desenhar_toasts(frame)
        animacao_manager.atualizar_animacoes(frame)
        desenhar_interface_lateral_simplificada(frame, sistema_desafios, tempo_atual)

        cv2.putText(frame, "[Q]sair  [N]novo  [P]pausar  [H]ajuda",
                   (10, frame.shape[0] - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)

        cv2.imshow(janela, frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            print("Encerrando demo...")
            break
        elif key == ord('n'):
            sistema_desafios.gerar_novo_desafio()
            estado_atual = ESTADO_EXPLICANDO_DESAFIO
            tempo_transicao = tempo_atual + 5
            toast("Novo desafio gerado!")
            print("Novo desafio gerado!")
        elif key == ord('p'):
            pausado = True
            toast("Jogo pausado")
            print("Jogo pausado")
        elif key == ord('h'):
            toast("[Q]sair [N]novo [P]pausar")
            print("Ajuda: [Q]=sair [N]=novo desafio [P]=pausar")

    # Finalização
    audio.finalizar_audio()
    cap.release()
    cv2.destroyAllWindows()
    print("Demo finalizada! Obrigado por usar nossa IA!")

if __name__ == "__main__":
    main()
