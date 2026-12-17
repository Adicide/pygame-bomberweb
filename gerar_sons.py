import os
import wave
import math
import struct
import random

BASE = os.path.dirname(os.path.abspath(__file__))
SOUNDS_DIR = os.path.join(BASE, "sounds")
os.makedirs(SOUNDS_DIR, exist_ok=True)

SAMPLE_RATE = 22100

def salvar_wav(nome_arquivo, samples):
    caminho = os.path.join(SOUNDS_DIR, nome_arquivo)
    with wave.open(caminho, 'w') as f:
        f.setnchannels(1) # Mono
        f.setsampwidth(2) # 16-bit
        f.setframerate(SAMPLE_RATE)
        dados = struct.pack('<' + 'h' * len(samples), *samples)
        f.writeframes(dados)
    print(f"Gerado: {caminho}")

# 1. Som de Seleção / Movimento do cursor (curto bleep agudo)
def gerar_select():
    duracao = 0.06
    n_samples = int(SAMPLE_RATE * duracao)
    samples = []
    freq = 660.0
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        val = math.sin(2 * math.pi * freq * t) * 16383
        # envelope fade out rápido
        envelope = 1.0 - (i / n_samples)
        samples.append(int(val * envelope))
    salvar_wav("select.wav", samples)

# 2. Som de Plantar Bomba (clique seco / pulso curto)
def gerar_bomb_plant():
    duracao = 0.12
    n_samples = int(SAMPLE_RATE * duracao)
    samples = []
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        freq = 300.0 - (i / n_samples) * 150.0
        val = math.sin(2 * math.pi * freq * t) * 20000
        envelope = max(0.0, 1.0 - (i / n_samples) * 1.5)
        samples.append(int(val * envelope))
    salvar_wav("bomb_plant.wav", samples)

# 3. Som de Explosão (ruído branco profundo com decaimento)
def gerar_explosion():
    duracao = 0.6
    n_samples = int(SAMPLE_RATE * duracao)
    samples = []
    import random
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        # mistura ruído com baixa frequência
        ruido = random.uniform(-1.0, 1.0)
        baixa = math.sin(2 * math.pi * 60.0 * t) * 0.5
        val = (ruido * 0.7 + baixa * 0.3) * 28000
        envelope = max(0.0, 1.0 - (i / n_samples))
        # efeito de estrondo decrescente
        samples.append(int(val * (envelope ** 0.5)))
    salvar_wav("explosion.wav", samples)

# 4. Som de Power-up (arpeggio alegre ascendente)
def gerar_powerup():
    duracao = 0.3
    n_samples = int(SAMPLE_RATE * duracao)
    samples = []
    notas = [440, 554.37, 659.25, 880] # A4, C#5, E5, A5
    bloco_tam = n_samples // len(notas)
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        idx = min(i // bloco_tam, len(notas) - 1)
        freq = notas[idx]
        val = math.sin(2 * math.pi * freq * t) * 18000
        envelope = 1.0 - (i / n_samples)
        samples.append(int(val * envelope))
    salvar_wav("powerup.wav", samples)

# 5. Som de Vitória (fanfarra festiva)
def ger_nota(freq, dur):
    n = int(SAMPLE_RATE * dur)
    s = []
    for i in range(n):
        t = i / SAMPLE_RATE
        val = math.sin(2 * math.pi * freq * t) * 20000
        envelope = 1.0 - (i / n)
        s.append(int(val * envelope))
    return s

def gerar_win():
    # Notas: C5, E5, G5, C6
    amostras = []
    amostras.extend(ger_nota(523.25, 0.15))
    amostras.extend(ger_nota(659.25, 0.15))
    amostras.extend(ger_nota(783.99, 0.15))
    amostras.extend(ger_nota(1046.50, 0.4))
    salvar_wav("win.wav", amostras)

# 6. Som de Derrota (triste, descendente)
def gerar_gameover():
    amostras = []
    amostras.extend(ger_nota(330.0, 0.25))
    amostras.extend(ger_nota(311.13, 0.25))
    amostras.extend(ger_nota(293.66, 0.25))
    amostras.extend(ger_nota(261.63, 0.5))
    salvar_wav("gameover.wav", amostras)

# 7. Música do Menu (Loop agradável em arpeggio)
def gerar_menu_music():
    duracao = 4.0
    n_samples = int(SAMPLE_RATE * duracao)
    samples = []
    acorde = [261.63, 329.63, 392.00, 523.25] # C major
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        # melodia simples baseada em tempo
        nota_idx = int(t * 4) % len(acorde)
        freq = acorde[nota_idx]
        val = math.sin(2 * math.pi * freq * t) * 8000
        # adiciona sub-baixo
        val += math.sin(2 * math.pi * (freq/2) * t) * 4000
        samples.append(int(val))
    salvar_wav("menu_music.wav", samples)

# 8. Música de Mapas / Partida (Mais ritmada e intensa)
def gerar_map_music():
    duracao = 4.0
    n_samples = int(SAMPLE_RATE * duracao)
    samples = []
    escala = [220, 246.94, 261.63, 293.66, 329.63, 349.23, 392.00]
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        nota_idx = int(t * 6) % len(escala)
        freq = escala[nota_idx]
        val = math.sin(2 * math.pi * freq * t) * 9000
        # ritmo de batida percussiva simulada
        if (i % int(SAMPLE_RATE * 0.25)) < int(SAMPLE_RATE * 0.05):
            val += random.uniform(-6000, 6000)
        samples.append(int(val))
    salvar_wav("map_music.wav", samples)

if __name__ == "__main__":
    gerar_select()
    gerar_bomb_plant()
    gerar_explosion()
    gerar_powerup()
    gerar_win()
    gerar_gameover()
    gerar_menu_music()
    gerar_map_music()
    print("Todos os áudios foram gerados com sucesso na pasta 'sounds/'!")
