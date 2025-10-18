"""
Sistema de Áudio - Efeitos Sonoros para o Jogo de Detecção de Emoções
"""

import pygame
import numpy as np
import io

# Variáveis globais
_mixer_inicializado = False
_som_sucesso = None


def inicializar_audio():
    """Inicializa o sistema de áudio pygame"""
    global _mixer_inicializado

    if _mixer_inicializado:
        return

    try:
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        _mixer_inicializado = True
        print("✓ Sistema de áudio inicializado")
    except Exception as e:
        print(f"⚠ Erro ao inicializar áudio: {e}")
        _mixer_inicializado = False


def gerar_som_sucesso():
    """
    Gera um som de sucesso/celebração programaticamente
    Usa uma sequência de notas ascendentes para criar um efeito alegre
    """
    global _som_sucesso

    if not _mixer_inicializado:
        return None

    try:
        sample_rate = 22050
        duration = 0.5  # segundos

        # Notas musicais para o som de sucesso (Dó-Mi-Sol - acorde maior)
        frequencies = [523.25, 659.25, 783.99]  # C5, E5, G5

        samples = []
        for i, freq in enumerate(frequencies):
            # Duração de cada nota
            note_duration = duration / len(frequencies)
            n_samples = int(sample_rate * note_duration)

            # Gera onda senoidal
            t = np.linspace(0, note_duration, n_samples, False)
            note = np.sin(freq * t * 2 * np.pi)

            # Envelope ADSR simplificado para suavizar o som
            attack = int(n_samples * 0.1)
            decay = int(n_samples * 0.2)
            sustain_level = 0.7
            release = int(n_samples * 0.3)

            envelope = np.ones(n_samples)
            # Attack
            envelope[:attack] = np.linspace(0, 1, attack)
            # Decay
            envelope[attack:attack+decay] = np.linspace(1, sustain_level, decay)
            # Sustain (já está em sustain_level)
            envelope[attack+decay:-release] = sustain_level
            # Release
            envelope[-release:] = np.linspace(sustain_level, 0, release)

            note = note * envelope
            samples.append(note)

        # Concatena todas as notas
        audio = np.concatenate(samples)

        # Normaliza e converte para 16-bit
        audio = audio * (2**15 - 1) / np.max(np.abs(audio))
        audio = audio.astype(np.int16)

        # Cria array estéreo
        stereo_audio = np.zeros((len(audio), 2), dtype=np.int16)
        stereo_audio[:, 0] = audio  # Canal esquerdo
        stereo_audio[:, 1] = audio  # Canal direito

        # Converte para Sound do pygame
        sound_buffer = io.BytesIO()
        # Salva como WAV em memória
        import wave
        with wave.open(sound_buffer, 'wb') as wav_file:
            wav_file.setnchannels(2)
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(stereo_audio.tobytes())

        sound_buffer.seek(0)
        _som_sucesso = pygame.mixer.Sound(sound_buffer)
        _som_sucesso.set_volume(0.3)  # Volume moderado

        print("✓ Som de sucesso gerado")
        return _som_sucesso

    except Exception as e:
        print(f"⚠ Erro ao gerar som: {e}")
        return None


def tocar_som_sucesso():
    """Toca o som de sucesso quando um desafio é completado"""
    global _som_sucesso

    if not _mixer_inicializado:
        return

    try:
        if _som_sucesso is None:
            _som_sucesso = gerar_som_sucesso()

        if _som_sucesso:
            _som_sucesso.play()
    except Exception as e:
        print(f"⚠ Erro ao tocar som: {e}")


def finalizar_audio():
    """Finaliza o sistema de áudio"""
    global _mixer_inicializado

    if _mixer_inicializado:
        try:
            pygame.mixer.quit()
            _mixer_inicializado = False
            print("✓ Sistema de áudio finalizado")
        except Exception as e:
            print(f"⚠ Erro ao finalizar áudio: {e}")
