"""BomberWeb - jogo estilo Bomberman feito com pygame-ce (com sprites).
Instalar:  pip install pygame-ce
Rodar:     python main.py
Modos: 2 jogadores, 1 jogador vs bots e Competitivo (4 jogadores, mata-mata com pódio).
Os sprites ficam em sprites/personagemN_parado.png, _andando1.png e _andando2.png (N = 1 a 30)."""
import math
import os
import random
import sys
import unicodedata
import pygame

BASE = os.path.dirname(os.path.abspath(__file__))
NOMES = ["LG TV", "Toguro", "Renan", "Azevedo", "Minora", "Silvia", "Heytor Japão", "Gilberto", "Dani", "Arthur",
         "Allan", "Ana Júlia", "David", "Bezerra", "Kachassa", "Kristhyan",
         "JC", "Ravazzolo", "Jeladu", "Ian",
         "Augusto", "Mateus", "VG", "Eulla",
         "Davi", "DG", "Enzo", "Miguel", "BAB", "Ravi"]
N = len(NOMES)
POSES = ["parado", "andando1", "andando2"]

W, H, T, HUD = 15, 13, 40, 40
CORES = [(255, 89, 94), (25, 130, 196), (138, 201, 38), (255, 202, 58)]
DIRS = [(0, -1), (0, 1), (-1, 0), (1, 0)]
SPAWNS = [(1, 1), (13, 11), (13, 1), (1, 11)]

# ---------- MAPAS ----------
MAPAS = [
    {
        "nome": "Clássico",
        "tema": {"chao": ((46, 125, 50), (42, 112, 48)), "parede": (75, 79, 107),
                 "bloco": (181, 101, 29), "bloco_borda": (122, 63, 10)},
        "layout": [
            "###############",
            "#*************#",
            "#*#*#*#*#*#*#*#",
            "#*************#",
            "#*#*#*#*#*#*#*#",
            "#*************#",
            "#*#*#*#*#*#*#*#",
            "#*************#",
            "#*#*#*#*#*#*#*#",
            "#*************#",
            "#*#*#*#*#*#*#*#",
            "#*************#",
            "###############",
        ],
    },
    {
        "nome": "Deserto",
        "tema": {"chao": ((222, 184, 110), (212, 174, 100)), "parede": (100, 85, 70),
                 "bloco": (160, 82, 45), "bloco_borda": (110, 50, 25)},
        "layout": [
            "###############",
            "#...*.*.*.*...#",
            "#.#.........#.#",
            "#.*..##.##..*.#",
            "#.*.........*.#",
            "#*..#.***.#..*#",
            "#...*.#.#.*...#",
            "#*..#.***.#..*#",
            "#.*.........*.#",
            "#.*..##.##..*.#",
            "#.#.........#.#",
            "#...*.*.*.*...#",
            "###############",
        ],
    },
    {
        "nome": "Labirinto",
        "tema": {"chao": ((96, 96, 104), (88, 88, 96)), "parede": (40, 40, 56),
                 "bloco": (140, 90, 60), "bloco_borda": (90, 55, 30)},
        "layout": [
            "###############",
            "#.....#.#.....#",
            "#.###.#.#.###.#",
            "#.*.........*.#",
            "#.#.###.###.#.#",
            "#*#.*.....*.#*#",
            "#...*.#.#.*...#",
            "#*#.*.....*.#*#",
            "#.#.###.###.#.#",
            "#.*.........*.#",
            "#.###.#.#.###.#",
            "#.....#.#.....#",
            "###############",
        ],
    },
    {
        "nome": "Gelo",
        "tema": {"chao": ((176, 214, 235), (166, 204, 226)), "parede": (70, 100, 150),
                 "bloco": (235, 245, 255), "bloco_borda": (120, 150, 190)},
        "layout": [
            "###############",
            "#.............#",
            "#.*.*..#..*.*.#",
            "#...*..#..*...#",
            "#.#.#..*..#.#.#",
            "#..*...#...*..#",
            "#.####.*.####.#",
            "#..*...#...*..#",
            "#.#.#..*..#.#.#",
            "#...*..#..*...#",
            "#.*.*..#..*.*.#",
            "#.............#",
            "###############",
        ],
    },
    {
        "nome": "Diamante",
        "tema": {"chao": ((60, 48, 84), (54, 42, 76)), "parede": (28, 22, 44),
                 "bloco": (120, 80, 150), "bloco_borda": (80, 50, 110)},
        "layout": [
            "###############",
            "#.*.........*.#",
            "#*.....*.....*#",
            "#...*.#*#.*...#",
            "#..*.#*.*#.*..#",
            "#.*.#*...*#.*.#",
            "#..**.....**..#",
            "#.*.#*...*#.*.#",
            "#..*.#*.*#.*..#",
            "#...*.#*#.*...#",
            "#*.....*.....*#",
            "#.*.........*.#",
            "###############",
        ],
    },
    {
        "nome": "Fortalezas",
        "tema": {"chao": ((120, 120, 125), (112, 112, 118)), "parede": (60, 70, 90),
                 "bloco": (160, 60, 50), "bloco_borda": (110, 35, 30)},
        "layout": [
            "###############",
            "#..#.......#..#",
            "#..*.......*..#",
            "#.##.......##.#",
            "#.....*.*.....#",
            "#..**.*.*.**..#",
            "#.*.#.#.#.#.*.#",
            "#..**.*.*.**..#",
            "#.....*.*.....#",
            "#.##.......##.#",
            "#..*.......*..#",
            "#..#.......#..#",
            "###############",
        ],
    },
]

# Mapa exclusivo da final do modo competitivo: não entra na lista de escolha de mapas.
MAPA_FINAL = {
    "nome": "Coliseu",
    "tema": {"chao": ((214, 184, 122), (205, 175, 113)), "parede": (146, 132, 118),
             "bloco": (196, 98, 58), "bloco_borda": (130, 60, 30)},
    "layout": [
        "###############",
        "#.....*.*.....#",
        "#.##.*...*.##.#",
        "#.#..*.#.*..#.#",
        "#...#X...X#...#",
        "#.*.X.#*#.X.*.#",
        "#.*.X.*.*.X.*.#",
        "#.*.X.#*#.X.*.#",
        "#...#X...X#...#",
        "#.#..*.#.*..#.#",
        "#.##.*...*.##.#",
        "#.....*.*.....#",
        "###############",
    ],
}


def validar_mapa(m):
    """Avisa cedo (com mensagem clara) se algum mapa estiver com erro de digitação."""
    lay, nome = m["layout"], m["nome"]
    if len(lay) != H or any(len(l) != W for l in lay):
        raise ValueError(f"Mapa '{nome}': precisa ter {H} linhas de {W} caracteres.")
    for y, l in enumerate(lay):
        for x, c in enumerate(l):
            if c not in "#.X*":
                raise ValueError(f"Mapa '{nome}': caractere inválido '{c}' na linha {y}, coluna {x}.")
            if (x in (0, W - 1) or y in (0, H - 1)) and c != "#":
                raise ValueError(f"Mapa '{nome}': a borda precisa ser toda de '#' (linha {y}, coluna {x}).")
    for sx, sy in SPAWNS:
        if lay[sy][sx] == "#":
            raise ValueError(f"Mapa '{nome}': o ponto de nascimento ({sx}, {sy}) está em uma parede.")


for _m in MAPAS + [MAPA_FINAL]:
    validar_mapa(_m)

pygame.init()
try:
    _icone = pygame.transform.smoothscale(pygame.image.load(os.path.join(BASE, "sprites", "logo.png")), (32, 32))
    pygame.display.set_icon(_icone)
except (FileNotFoundError, pygame.error):
    pass

# Inicialização de áudio (mesma lógica de main.py)
pygame.mixer.init()
SOUNDS = {
    "menu": pygame.mixer.Sound(os.path.join(BASE, "sounds", "menu_music.wav")),
    "map": pygame.mixer.Sound(os.path.join(BASE, "sounds", "map_music.wav")),
    "bomb": pygame.mixer.Sound(os.path.join(BASE, "sounds", "bomb_plant.wav")),
    "explosion": pygame.mixer.Sound(os.path.join(BASE, "sounds", "explosion.wav")),
    "powerup": pygame.mixer.Sound(os.path.join(BASE, "sounds", "powerup.wav")),
    "win": pygame.mixer.Sound(os.path.join(BASE, "sounds", "win.wav")),
    "lose": pygame.mixer.Sound(os.path.join(BASE, "sounds", "gameover.wav")),
    "select": pygame.mixer.Sound(os.path.join(BASE, "sounds", "select.wav")),
}
SOUNDS["menu"].set_volume(0.25)

def play_music(key):
    pygame.mixer.music.stop()
    SOUNDS[key].play(-1)


def parar_musica():
    """Para a música do menu (tocada em loop em um canal do mixer)."""
    SOUNDS["menu"].stop()

def play_sfx(key):
    SOUNDS[key].play()

TELA_W, TELA_H = 800, 600
tela_render = pygame.Surface((W * T, H * T + HUD))
tela = pygame.display.set_mode((TELA_W, TELA_H))
pygame.display.set_caption("BomberWeb")

clock = pygame.time.Clock()
fonte = pygame.font.SysFont(None, 24)
fonte_g = pygame.font.SysFont(None, 56)
fonte_m = pygame.font.SysFont(None, 28)
fonte_p = pygame.font.SysFont(None, 20)


def blit_centralizado(fonte_obj, texto, cor, y):
    t = fonte_obj.render(texto, True, cor)
    tela.blit(t, t.get_rect(center=(TELA_W // 2, y)))


def _normalizar(texto):
    """Remove acentos e deixa tudo minúsculo para comparar nomes de arquivos."""
    n = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return n.lower().replace(" ", "_")


def carregar(i, pose):
    """Carrega o sprite tentando várias extensões e formatos de nome antes de usar o círculo."""
    pasta = os.path.join(BASE, "sprites")
    nome_norm = _normalizar(NOMES[i])
    extensoes = (".png", ".PNG", ".jpg", ".JPG", ".jpeg", ".JPEG", ".webp")
    prefixos = (
        f"personagem{i + 1}_{pose}",
        f"personagem_{i + 1}_{pose}",
        f"p{i + 1}_{pose}",
        f"{i + 1}_{pose}",
        f"{nome_norm}_{pose}",
    )

    if os.path.isdir(pasta):
        arquivos_pasta = {f.lower(): f for f in os.listdir(pasta)}
        for pref in prefixos:
            for ext in extensoes:
                alvo = (pref + ext).lower()
                if alvo in arquivos_pasta:
                    caminho = os.path.join(pasta, arquivos_pasta[alvo])
                    try:
                        return pygame.image.load(caminho).convert_alpha()
                    except pygame.error as erro:
                        print(f"[ERRO] Falha ao abrir {caminho}: {erro}")

    print(f"[AVISO] Sprite não encontrado para {NOMES[i]} (personagem {i + 1}, pose '{pose}') em: {pasta}")
    s = pygame.Surface((64, 80), pygame.SRCALPHA)
    pygame.draw.circle(s, CORES[i % len(CORES)], (32, 40), 28)
    t = fonte_g.render(str(i + 1), True, (255, 255, 255))
    s.blit(t, t.get_rect(center=(32, 40)))
    return s


SPR_P = [[pygame.transform.scale(carregar(i, p), (32, 40)) for p in POSES] for i in range(N)]
SPR_G = [[pygame.transform.scale(carregar(i, p), (44, 55)) for p in POSES] for i in range(N)]
SPR_XL = [[pygame.transform.scale(carregar(i, p), (80, 100)) for p in POSES] for i in range(N)]


class Ator:
    def __init__(self, ident, pos, humano, cor, jogador_id=None):
        self.id, self.x, self.y = ident, pos[0], pos[1]
        self.humano, self.vivo, self.cd = humano, True, 0
        self.max_bombas, self.alcance, self.cor = 1, 2, cor
        self.mov, self.passo = 0, 0
        self.jogador_id = jogador_id


# ---------- CHEFÃO ----------
class Chefe:
    """Bomba gigante de 3x3: passa por cima de tudo, esmaga blocos e arremessa bombas."""
    def __init__(self, vida):
        self.x, self.y = W // 2, H // 2   # centro do chefe
        self.vida = self.vida_max = vida
        self.t_mov, self.t_ataque, self.dano = 2000, 3000, 0

    def ocupa(self, x, y, margem=0):
        return abs(x - self.x) <= 1 + margem and abs(y - self.y) <= 1 + margem

    @property
    def furioso(self):
        return self.vida <= self.vida_max // 2

    def desenhar(self, sup):
        cx, cy = self.x * T + T // 2, self.y * T + T // 2 + HUD
        corpo = (255, 255, 255) if self.dano > 0 else (120, 20, 20) if self.furioso else (22, 22, 28)
        pygame.draw.circle(sup, corpo, (cx, cy + 4), 54)
        pygame.draw.circle(sup, (255, 159, 28), (cx, cy + 4), 54, 3)
        pygame.draw.circle(sup, (90, 90, 110), (cx - 24, cy - 22), 9)        # brilho
        pygame.draw.rect(sup, (110, 110, 120), (cx - 12, cy - 58, 24, 14))   # tampa
        pygame.draw.lines(sup, (210, 180, 130), False, [(cx, cy - 58), (cx + 8, cy - 70), (cx + 22, cy - 68)], 4)
        faisca = (255, 230, 80) if (pygame.time.get_ticks() // 120) % 2 else (251, 86, 7)
        pygame.draw.circle(sup, faisca, (cx + 24, cy - 68), 7)
        for l in (-1, 1):   # olhos bravos
            pygame.draw.circle(sup, (255, 60, 60), (cx + l * 18, cy - 2), 9)
            pygame.draw.line(sup, (255, 159, 28), (cx + l * 32, cy - 22), (cx + l * 6, cy - 10), 6)
        pygame.draw.lines(sup, (255, 255, 255), False,
                          [(cx - 24 + i * 8, cy + 26 + (i % 2) * 9) for i in range(7)], 3)   # dentes


def arena_limpa(m):
    """Mesmo tema do mapa, mas só com a borda: nada para se esconder."""
    meio = "#" + "." * (W - 2) + "#"
    return {"nome": m["nome"], "tema": m["tema"], "layout": ["#" * W] + [meio] * (H - 2) + ["#" * W]}


class Jogo:
    def __init__(self, personagens, mapa, num_jogadores=1, bots=True, rotulos=None, num_bots=None, chefao=False):
        if chefao:
            mapa = arena_limpa(mapa)
        self.mapa, self.tema = mapa, mapa["tema"]
        self.avisos, self.t_item, self.ultimo_ataque = [], 4000, None
        self.rotulos, self.vencedor = rotulos, None
        self.dica_fim = "Enter = jogar de novo   |   Esc = menu"
        self.grade = [[0] * W for _ in range(H)]
        self.pu = [[None] * W for _ in range(H)]
        self.bombas, self.fogos = [], []
        for y in range(H):
            for x in range(W):
                c = mapa["layout"][y][x]
                perto = any(abs(sx - x) + abs(sy - y) < 3 for sx, sy in SPAWNS)
                if c == "#":
                    g = 1
                elif c == "X":
                    g = 2
                elif c == "*":
                    g = 2 if not perto and random.random() < .7 else 0
                else:
                    g = 0
                self.grade[y][x] = g
                if g != 1 and not chefao and random.random() < .3:
                    self.pu[y][x] = random.choice("rb")

        self.num_jogadores = num_jogadores
        atores_info = []
        if num_jogadores >= 1:
            atores_info.append((personagens[0], 0, 1))
        if num_jogadores >= 2:
            atores_info.append((personagens[1], 1, 2))
        usados = [p for p in personagens if p is not None]
        outros = [i for i in range(N) if i not in usados]
        random.shuffle(outros)
        if bots:
            for i in range(4 - len(atores_info) if num_bots is None else num_bots):
                atores_info.append((outros[i], len(atores_info), None))
        self.atores = [
            Ator(ident, SPAWNS[pos_idx], jogador_id is not None, CORES[idx % len(CORES)], jogador_id)
            for idx, (ident, pos_idx, jogador_id) in enumerate(atores_info)
        ]
        self.fim = None
        self.som_win_tocado = False
        self.chefe = Chefe(6 + len(self.atores)) if chefao else None

    # ---------- regras ----------
    def explosao(self, x, y, r):
        cel = [(x, y)]
        for dx, dy in DIRS:
            for i in range(1, r + 1):
                nx, ny = x + dx * i, y + dy * i
                if self.grade[ny][nx] == 1:
                    break
                cel.append((nx, ny))
                if self.grade[ny][nx] == 2:
                    break
        return cel

    def bomba_em(self, x, y):
        return next((b for b in self.bombas if b["x"] == x and b["y"] == y), None)

    def livre(self, x, y):
        if self.chefe and self.chefe.ocupa(x, y):
            return False
        return self.grade[y][x] == 0 and not self.bomba_em(x, y)

    def ativas(self, a):
        return sum(1 for b in self.bombas if b["dono"] is a)

    def por_bomba(self, a):
        if a.vivo and self.ativas(a) < a.max_bombas and not self.bomba_em(a.x, a.y):
            self.bombas.append({"x": a.x, "y": a.y, "t": 2200, "dono": a, "r": a.alcance})
            play_sfx("bomb")

    def perigo(self, extra=()):
        s = set()
        for b in list(self.bombas) + list(extra):
            s.update(self.explosao(b["x"], b["y"], b["r"]))
        s.update((f["x"], f["y"]) for f in self.fogos)
        for av in self.avisos:
            s.update(av["casas"])
        if self.chefe:
            s.update((x, y) for y in range(H) for x in range(W) if self.chefe.ocupa(x, y, 1))
        return s

    def mover(self, a, d):
        nx, ny = a.x + d[0], a.y + d[1]
        if self.livre(nx, ny):
            a.x, a.y = nx, ny
            a.mov, a.passo = 220, 1 - a.passo
            p = self.pu[ny][nx]
            if p:
                if p == "r":
                    a.alcance += 1
                else:
                    a.max_bombas += 1
                self.pu[ny][nx] = None
                play_sfx("powerup")

    # ---------- IA dos bots ----------
    def passo_seguro(self, a, perigo):
        fila, visto = [(a.x, a.y, None)], {(a.x, a.y)}
        while fila:
            x, y, primeiro = fila.pop(0)
            if (x, y) not in perigo and (x, y) != (a.x, a.y):
                return primeiro or (0, 0)
            for d in DIRS:
                nx, ny = x + d[0], y + d[1]
                if (nx, ny) in visto or not self.livre(nx, ny):
                    continue
                visto.add((nx, ny))
                fila.append((nx, ny, primeiro or d))
        return None

    def bot(self, a):
        pg = self.perigo()
        if (a.x, a.y) in pg:
            if random.random() < .75:
                d = self.passo_seguro(a, pg)
                if d:
                    self.mover(a, d)
            return
        alvos = self.explosao(a.x, a.y, a.alcance)
        acerta = bool(self.chefe) and any(self.chefe.ocupa(x, y) for x, y in alvos)
        vale = acerta or any(
            self.grade[y][x] == 2 or (not self.chefe and any(o is not a and o.vivo and (o.x, o.y) == (x, y) for o in self.atores))
            for x, y in alvos
        )
        if vale and self.ativas(a) < a.max_bombas and random.random() < (.7 if acerta else .35):
            hip = {"x": a.x, "y": a.y, "r": a.alcance}
            if self.passo_seguro(a, self.perigo([hip])):
                self.por_bomba(a)
                return
        opcoes = [d for d in DIRS if self.livre(a.x + d[0], a.y + d[1]) and (a.x + d[0], a.y + d[1]) not in pg]
        if not opcoes:
            return
        inim = [self.chefe] if self.chefe else [o for o in self.atores if o is not a and o.vivo]
        d = random.choice(opcoes)
        if inim and random.random() < .25:
            t = min(inim, key=lambda o: abs(o.x - a.x) + abs(o.y - a.y))
            d = min(opcoes, key=lambda d: abs(t.x - a.x - d[0]) + abs(t.y - a.y - d[1]))
        if random.random() < .85:
            self.mover(a, d)

    # ---------- chefão ----------
    def atualizar_chefe(self, dt):
        c = self.chefe
        c.dano -= dt
        c.t_mov -= dt
        c.t_ataque -= dt
        vivos = [a for a in self.atores if a.vivo]
        if not vivos:
            return
        if c.t_mov <= 0:   # anda um passo na direção de alguém
            c.t_mov = 900 if c.furioso else 1300
            alvo = min(vivos, key=lambda a: abs(a.x - c.x) + abs(a.y - c.y))
            passos = [(dx, dy) for dx, dy in DIRS if 2 <= c.x + dx <= W - 3 and 2 <= c.y + dy <= H - 3]
            if random.random() < .7:
                dx, dy = min(passos, key=lambda d: abs(alvo.x - c.x - d[0]) + abs(alvo.y - c.y - d[1]))
            else:
                dx, dy = random.choice(passos)
            c.x, c.y = c.x + dx, c.y + dy
            for y in range(c.y - 1, c.y + 2):
                for x in range(c.x - 1, c.x + 2):
                    if self.grade[y][x] == 2:
                        self.grade[y][x] = 0
        if c.t_ataque <= 0:   # sorteia um ataque diferente do anterior
            c.t_ataque = 3500 if c.furioso else 5000
            tipo = random.choice([t for t in ("bombas", "rajada", "aereo") if t != self.ultimo_ataque])
            self.ultimo_ataque = tipo
            getattr(self, "ataque_" + tipo)(vivos)

        for av in self.avisos:   # quando o aviso acaba, o golpe cai
            av["t"] -= dt
            if av["t"] <= 0:
                self.fogos.extend({"x": x, "y": y, "t": 450, "dono": c} for x, y in av["casas"])
        self.avisos = [av for av in self.avisos if av["t"] > 0]

        self.t_item -= dt   # sem blocos, os power-ups aparecem no chão
        if self.t_item <= 0:
            self.t_item = 5000
            if sum(p is not None for linha in self.pu for p in linha) < 4:
                x, y = random.randint(1, W - 2), random.randint(1, H - 2)
                if self.livre(x, y):
                    self.pu[y][x] = random.choice("rb")

    def ataque_bombas(self, vivos):
        for a in vivos:
            casas = [(x, y) for y in range(1, H - 1) for x in range(1, W - 1)
                     if 1 <= abs(x - a.x) + abs(y - a.y) <= 3 and self.livre(x, y)]
            for x, y in random.sample(casas, min(len(casas), 2 if self.chefe.furioso else 1)):
                self.bombas.append({"x": x, "y": y, "t": 2200, "dono": self.chefe, "r": 2})

    def ataque_rajada(self, vivos):
        """Varre a linha ou a coluna inteira de um jogador (as duas, se furioso)."""
        a = random.choice(vivos)
        linha = {(x, a.y) for x in range(1, W - 1)}
        coluna = {(a.x, y) for y in range(1, H - 1)}
        casas = linha | coluna if self.chefe.furioso else random.choice([linha, coluna])
        self.avisos.append({"casas": casas, "t": 1100})

    def ataque_aereo(self, vivos):
        """Mísseis em cruz sobre cada jogador e em pontos sorteados."""
        alvos = [(a.x, a.y) for a in vivos]
        alvos += [(random.randint(1, W - 2), random.randint(1, H - 2))
                  for _ in range(8 if self.chefe.furioso else 5)]
        casas = {(x + dx, y + dy) for x, y in alvos for dx, dy in [(0, 0)] + DIRS
                 if 0 < x + dx < W - 1 and 0 < y + dy < H - 1}
        self.avisos.append({"casas": casas, "t": 1400})

    # ---------- atualização ----------
    def atualizar(self, dt, teclas):
        for b in self.bombas:
            b["t"] -= dt
        while True:
            b = next((z for z in self.bombas if z["t"] <= 0), None)
            if not b:
                break
            self.bombas.remove(b)
            area = self.explosao(b["x"], b["y"], b["r"])
            play_sfx("explosion")
            c = self.chefe
            if c and b["dono"] is not c and any(c.ocupa(x, y) for x, y in area):
                c.vida -= 1
                c.dano = 150
            for x, y in area:
                if self.grade[y][x] == 2:
                    self.grade[y][x] = 0
                self.fogos.append({"x": x, "y": y, "t": 450, "dono": b["dono"]})
                o = self.bomba_em(x, y)
                if o:
                    o["t"] = 0
        for f in self.fogos:
            f["t"] -= dt
        self.fogos = [f for f in self.fogos if f["t"] > 0]
        if self.chefe:
            self.atualizar_chefe(dt)
        for a in self.atores:
            if not a.vivo:
                continue
            a.cd -= dt
            a.mov -= dt
            queimou = any(f["x"] == a.x and f["y"] == a.y and (not self.chefe or f["dono"] in (a, self.chefe))
                          for f in self.fogos)
            if queimou or (self.chefe and self.chefe.ocupa(a.x, a.y)):
                a.vivo = False
                play_sfx("lose")
                continue
            if a.cd > 0:
                continue
            if a.humano:
                d = None
                if a.jogador_id == 1:
                    if teclas[pygame.K_w] or (self.num_jogadores < 2 and teclas[pygame.K_UP]): d = DIRS[0]
                    elif teclas[pygame.K_s] or (self.num_jogadores < 2 and teclas[pygame.K_DOWN]): d = DIRS[1]
                    elif teclas[pygame.K_a] or (self.num_jogadores < 2 and teclas[pygame.K_LEFT]): d = DIRS[2]
                    elif teclas[pygame.K_d] or (self.num_jogadores < 2 and teclas[pygame.K_RIGHT]): d = DIRS[3]
                elif a.jogador_id == 2:
                    if teclas[pygame.K_UP]: d = DIRS[0]
                    elif teclas[pygame.K_DOWN]: d = DIRS[1]
                    elif teclas[pygame.K_LEFT]: d = DIRS[2]
                    elif teclas[pygame.K_RIGHT]: d = DIRS[3]
                if d:
                    self.mover(a, d)
                    a.cd = 130
            else:
                self.bot(a)
                a.cd = 260

        humanos = [a for a in self.atores if a.humano]
        if self.chefe:
            if self.chefe.vida <= 0:
                self.fim = "Chefão derrotado!"
                if not self.som_win_tocado:
                    self.som_win_tocado = True
                    pygame.mixer.music.stop()  # Para a música de fundo
                    SOUNDS["win"].play()        # Toca win.wav UMA vez (remove o -1)
            elif not any(a.vivo for a in humanos):
                self.fim = "Derrota para o chefão!"
        elif len(humanos) == 1:
            if not self.atores[0].vivo:
                self.fim = "Você foi eliminado!"
            elif not any(a.vivo for a in self.atores[1:]):
                self.fim = "Você venceu!"
                if not self.som_win_tocado:
                    self.som_win_tocado = True
                    pygame.mixer.music.stop()
                    SOUNDS["win"].play()
        elif len(humanos) == 2:
            vivos = [a for a in humanos if a.vivo]
            if not vivos:
                self.fim = "Empate!"
            elif len(vivos) == 1:
                v = vivos[0].jogador_id
                self.vencedor = v - 1
                if self.rotulos:
                    self.fim = f"{self.rotulos[v - 1]} venceu!"
                else:
                    self.fim = "Jogador 1 (WASD) venceu!" if v == 1 else "Jogador 2 (Setas) venceu!"
                if not self.som_win_tocado:
                    self.som_win_tocado = True
                    play_sfx("win")

    def desenhar(self):
        tela_render.fill((0, 0, 0))
        for y in range(H):
            for x in range(W):
                g = self.grade[y][x]
                r = pygame.Rect(x * T, y * T + HUD, T, T)
                tm = self.tema
                cor = tm["parede"] if g == 1 else tm["bloco"] if g == 2 else tm["chao"][(x + y) % 2]
                pygame.draw.rect(tela_render, cor, r)
                if g == 2:
                    pygame.draw.rect(tela_render, tm["bloco_borda"], r.inflate(-6, -6), 2)
                p = self.pu[y][x]
                if g == 0 and p:
                    pygame.draw.rect(tela_render, (255, 89, 94) if p == "r" else (25, 130, 196), r.inflate(-20, -20))
                    tela_render.blit(fonte.render("R" if p == "r" else "+", True, (255, 255, 255)), (r.x + 14, r.y + 12))
        for b in self.bombas:
            raio = 13 + int(2 * pygame.math.Vector2(1, 0).rotate(b["t"] * 0.2).x)
            pygame.draw.circle(tela_render, (150, 20, 20) if self.chefe and b["dono"] is self.chefe else (17, 17, 17), (b["x"] * T + 20, b["y"] * T + 22 + HUD), raio)
            pygame.draw.rect(tela_render, (255, 159, 28), (b["x"] * T + 18, b["y"] * T + 4 + HUD, 4, 6))
        for f in self.fogos:
            cor = (255, 183, 3) if f["t"] > 200 else (251, 86, 7)
            pygame.draw.rect(tela_render, cor, (f["x"] * T + 4, f["y"] * T + 4 + HUD, T - 8, T - 8))
        if (pygame.time.get_ticks() // 120) % 2:   # casas que vão ser atingidas piscam
            cor_aviso = (255, 40, 40)
        else:
            cor_aviso = (255, 230, 80)
        for av in self.avisos:
            for x, y in av["casas"]:
                pygame.draw.rect(tela_render, cor_aviso, (x * T + 3, y * T + 3 + HUD, T - 6, T - 6), 3)
        for a in self.atores:
            if a.vivo:
                cx, base = a.x * T + 20, a.y * T + HUD + T
                pygame.draw.ellipse(tela_render, a.cor, (cx - 16, base - 9, 32, 12), 3)
                spr = SPR_P[a.id][0 if a.mov <= 0 else 1 + a.passo]
                tela_render.blit(spr, spr.get_rect(midbottom=(cx, base)))
        if self.chefe:
            c = self.chefe
            c.desenhar(tela_render)
            pygame.draw.rect(tela_render, (40, 10, 10), (150, HUD + 10, 300, 20))
            pygame.draw.rect(tela_render, (230, 50, 50), (150, HUD + 10, 300 * max(c.vida, 0) // c.vida_max, 20))
            t = fonte.render(f"CHEFÃO  {max(c.vida, 0)}/{c.vida_max}", True, (255, 255, 255))
            tela_render.blit(t, t.get_rect(center=(300, HUD + 20)))
        x = 6
        for a in self.atores:
            img = fonte.render(("" if a.vivo else "X ") + NOMES[a.id], True, a.cor)
            tela_render.blit(img, (x, 10))
            x += img.get_width() + 16
        if self.fim:
            sombra = pygame.Surface(tela_render.get_size(), pygame.SRCALPHA)
            if self.fim.lower() == "empate!":
                cor_sombra = (128, 128, 128, 140)
            elif "venceu" in self.fim.lower() or "derrotado" in self.fim.lower():
                cor_sombra = (0, 200, 0, 170)
            else:
                cor_sombra = (200, 0, 0, 170)
            sombra.fill(cor_sombra)
            tela_render.blit(sombra, (0, 0))
            t = fonte_g.render(self.fim, True, (255, 255, 255))
            tela_render.blit(t, t.get_rect(center=(tela_render.get_width() // 2, 250)))
            t = fonte.render(self.dica_fim, True, (255, 255, 255))
            tela_render.blit(t, t.get_rect(center=(tela_render.get_width() // 2, 300)))

        tela.fill((20, 22, 31))
        tela.blit(tela_render, ((TELA_W - tela_render.get_width()) // 2, (TELA_H - tela_render.get_height()) // 2))


def abertura():
    """Tela de abertura com a logo (sprites/logo.png). Enter ou clique vai para o menu; Esc fecha o jogo."""
    try:
        logo = pygame.image.load(os.path.join(BASE, "sprites", "logo.png")).convert_alpha()
        logo = pygame.transform.scale(logo, (logo.get_width() * 3 // 4, logo.get_height() * 3 // 4))
    except (FileNotFoundError, pygame.error):
        logo = None

    play_music("menu")
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN or (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE)):
                return
        tela.fill((20, 22, 31))
        if logo:
            tela.blit(logo, logo.get_rect(center=(TELA_W // 2, 250)))
        else:
            blit_centralizado(fonte_g, "BomberWeb", (255, 159, 28), 250)
        if (pygame.time.get_ticks() // 500) % 2:
            blit_centralizado(fonte, "Aperte Enter para começar", (220, 220, 220), 500)
        pygame.display.flip()
        clock.tick(60)


def desenhar_menu(opcoes, selecionado, titulo):
    tela.fill((20, 22, 31))
    blit_centralizado(fonte_g, titulo, (255, 159, 28), 60)
    for i, op in enumerate(opcoes):
        y = 170 + i * 80
        cor = (255, 159, 28) if i == selecionado else (220, 220, 220)
        blit_centralizado(fonte_m, op, cor, y)
    pygame.display.flip()


def menu_manual():
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                return
        tela.fill((20, 22, 31))
        blit_centralizado(fonte_g, "Manual", (255, 159, 28), 50)
        texto = [
            "Objetivo: Elimine todos os outros jogadores/bots usando bombas.",
            "Controles: J1 usa WASD + Espaço; J2 usa Setas + Enter.",
            "(No modo 1 Jogador, ambos os esquemas funcionam.)",
            "",
            "Power-ups:",
            "- R (Vermelho): Aumenta o alcance da explosão.",
            "- + (Azul): Aumenta o número de bombas ativas.",
            "",
            "Dica: Cuidado para não se prender com suas próprias bombas!",
            "",
            "Modo Competitivo: 4 jogadores no mesmo PC, jogando 2 por vez.",
            "Semifinais, disputa de 3º lugar e final no Coliseu, depois o pódio.",
            "Modo Chefão: todos contra a bomba gigante, sem fogo amigo.",
        ]
        for i, linha in enumerate(texto):
            t = fonte_p.render(linha, True, (255, 255, 255))
            tela.blit(t, (100, 110 + i * 30))
        blit_centralizado(fonte_p, "Aperte Esc para voltar.", (150, 150, 150), 520)
        pygame.display.flip()
        clock.tick(60)


def tela_inicial():
    """Menu principal com opções."""
    opcoes = ["Jogar", "Manual", "Sair"]
    selecionado = 0
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_UP:
                    selecionado = (selecionado - 1) % len(opcoes)
                elif e.key == pygame.K_DOWN:
                    selecionado = (selecionado + 1) % len(opcoes)
                elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    play_sfx("select")
                    if selecionado == 0:
                        return
                    elif selecionado == 1:
                        menu_manual()
                    elif selecionado == 2:
                        pygame.quit()
                        sys.exit()
        desenhar_menu(opcoes, selecionado, "BomberWeb")
        clock.tick(60)


def escolha_modo():
    """Tela com 3 cards para escolher o modo. Retorna 2 (2 jogadores), 1 (vs bots) ou 4 (competitivo); None se Esc."""
    selecionado = 0
    valores = [2, 1, 4, "chefe"]
    titulos = ["2 Jogadores", "1 Jogador vs Bots", "Competitivo", "Chefão"]
    textos = [
        ["Local, no mesmo PC", "", "J1: WASD + Espaço", "J2: Setas + Enter"],
        ["Você contra 3 bots", "", "WASD ou Setas", "Espaço/Enter = bomba"],
        ["Mata-mata, 4 jogam", "", "2 por vez no PC", "Semi, 3º lugar, final"],
        ["Cooperativo", "", "Todos contra", "a bomba gigante"],
    ]
    cartas = [pygame.Rect(22 + i * 195, 190, 180, 170) for i in range(4)]
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                for i, c in enumerate(cartas):
                    if c.collidepoint(e.pos):
                        if i == selecionado:
                            return valores[i]
                        selecionado = i
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    return None
                if e.key == pygame.K_LEFT:
                    selecionado = (selecionado - 1) % len(cartas)
                if e.key == pygame.K_RIGHT:
                    selecionado = (selecionado + 1) % len(cartas)
                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    play_sfx("select")
                    return valores[selecionado]
        tela.fill((20, 22, 31))
        blit_centralizado(fonte_g, "Escolha o modo", (255, 159, 28), 60)
        for i, c in enumerate(cartas):
            pygame.draw.rect(tela, (35, 39, 56), c, border_radius=12)
            if i == selecionado:
                pygame.draw.rect(tela, (255, 159, 28), c, 3, border_radius=12)
            tit = fonte_m.render(titulos[i], True, (255, 159, 28) if i == selecionado else (255, 255, 255))
            tela.blit(tit, tit.get_rect(center=(c.centerx, c.y + 30)))
            for j, lin in enumerate(textos[i]):
                tt = fonte.render(lin, True, (200, 200, 200))
                tela.blit(tt, tt.get_rect(center=(c.centerx, c.y + 72 + j * 24)))
        blit_centralizado(fonte, "Clique ou use as setas, Enter para escolher   |   Esc = voltar", (150, 150, 150), 500)
        pygame.display.flip()
        clock.tick(60)


def escolha_equipe():
    """Formação da equipe contra o chefão. Retorna (humanos, bots, True) ou None se Esc."""
    opcoes = ["1 Jogador (solo)", "1 Jogador + 3 Bots", "2 Jogadores", "2 Jogadores + 2 Bots"]
    equipes = [(1, 0, True), (1, 3, True), (2, 0, True), (2, 2, True)]
    selecionado = 0
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE: return None
                if e.key == pygame.K_UP: selecionado = (selecionado - 1) % len(opcoes)
                if e.key == pygame.K_DOWN: selecionado = (selecionado + 1) % len(opcoes)
                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    play_sfx("select")
                    return equipes[selecionado]
        desenhar_menu(opcoes, selecionado, "Equipe contra o Chefão")
        clock.tick(60)


def selecao(num_jogadores):
    """Cada jogador (1, 2 ou 4) escolhe um personagem, sem repetição quando há mais de um.
    Layout em grade de 5 colunas e 6 linhas (30 personagens).
    Retorna a lista de personagens na ordem dos jogadores, ou None se apertarem Esc."""
    COLUNAS = 5
    escolhidos = []

    cartas = [
        pygame.Rect(13 + (i % COLUNAS) * 156, 88 + (i // COLUNAS) * 73, 150, 70)
        for i in range(N)
    ]
    botao = pygame.Rect(TELA_W // 2 - 80, 556, 160, 36)
    foco = 0

    def confirmar(escolha):
        nonlocal foco
        if num_jogadores >= 2 and escolha in escolhidos:
            return None
        escolhidos.append(escolha)
        if len(escolhidos) < num_jogadores:
            while foco in escolhidos:
                foco = (foco + 1) % len(cartas)
            return None
        return escolhidos

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                clicou_carta = False
                for i, c in enumerate(cartas):
                    if c.collidepoint(e.pos):
                        clicou_carta = True
                        foco = i
                        res = confirmar(i)
                        if res is not None:
                            return res
                        break
                if not clicou_carta and botao.collidepoint(e.pos):
                    res = confirmar(foco)
                    if res is not None:
                        return res
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    return None
                if e.key == pygame.K_RIGHT:
                    foco = (foco + 1) % len(cartas)
                if e.key == pygame.K_LEFT:
                    foco = (foco - 1) % len(cartas)
                if e.key == pygame.K_DOWN:
                    foco = (foco + COLUNAS) % len(cartas)
                if e.key == pygame.K_UP:
                    foco = (foco - COLUNAS) % len(cartas)
                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    res = confirmar(foco)
                    if res is not None:
                        return res

        jogador_atual = len(escolhidos)
        tela.fill((20, 22, 31))
        blit_centralizado(fonte_g, "BomberWeb", (255, 159, 28), 34)
        txt_jogador = (
            "Escolha seu personagem"
            if num_jogadores == 1
            else f"Jogador {jogador_atual + 1}: Escolha seu personagem"
        )
        blit_centralizado(fonte, txt_jogador, (220, 220, 220), 72)

        bloqueado_foco = num_jogadores >= 2 and foco in escolhidos

        for i, c in enumerate(cartas):
            bloqueado = num_jogadores >= 2 and i in escolhidos
            cor_borda = ((255, 89, 94) if bloqueado else (255, 159, 28)) if i == foco else (35, 39, 56)
            cor_fundo = (50, 52, 64) if bloqueado else (35, 39, 56)
            pygame.draw.rect(tela, cor_fundo, c, border_radius=12)
            pygame.draw.rect(tela, cor_borda, c, 3 if i == foco else 1, border_radius=12)

            quadro = [0, 1, 0, 2][(pygame.time.get_ticks() // 160) % 4] if (i == foco and not bloqueado) else 0
            tela.blit(SPR_G[i][quadro], SPR_G[i][quadro].get_rect(center=(c.x + 30, c.centery)))

            cor_nome = (140, 140, 140) if bloqueado else (255, 255, 255)
            n = fonte.render(NOMES[i], True, cor_nome)
            if n.get_width() > c.width - 62:          # nomes longos usam a fonte menor
                n = fonte_p.render(NOMES[i], True, cor_nome)
            tela.blit(n, n.get_rect(center=(c.x + 100, c.centery)))

            if bloqueado:
                sombra_bloq = pygame.Surface((c.width, c.height), pygame.SRCALPHA)
                sombra_bloq.fill((0, 0, 0, 140))
                tela.blit(sombra_bloq, c.topleft)
                badge = fonte_p.render(f"J{escolhidos.index(i) + 1} (Escolhido)", True, (255, 89, 94))
                tela.blit(badge, badge.get_rect(center=(c.x + 100, c.y + 12)))

        cor_btn = (90, 90, 100) if bloqueado_foco else (255, 159, 28)
        cor_txt_btn = (160, 160, 160) if bloqueado_foco else (0, 0, 0)
        pygame.draw.rect(tela, cor_btn, botao, border_radius=10)
        t = fonte.render("OK", True, cor_txt_btn)
        tela.blit(t, t.get_rect(center=botao.center))

        if num_jogadores == 1:
            msg, cor_msg = "Enter/ESPAÇO para confirmar   |   Esc = voltar", (150, 150, 150)
        elif bloqueado_foco:
            msg, cor_msg = (f"Personagem já escolhido pelo Jogador {escolhidos.index(foco) + 1}! Escolha outro.   |   Esc = voltar",
                            (255, 89, 94))
        else:
            msg, cor_msg = f"J{jogador_atual + 1}: Escolha seu personagem   |   Esc = voltar", (150, 150, 150)

        blit_centralizado(fonte, msg, cor_msg, 540)
        pygame.display.flip()
        clock.tick(60)


def previa(m, cel=8):
    """Desenha uma miniatura do mapa (usada na tela de escolha)."""
    tm = m["tema"]
    s = pygame.Surface((W * cel, H * cel))
    for y, linha in enumerate(m["layout"]):
        for x, c in enumerate(linha):
            cor = tm["parede"] if c == "#" else tm["bloco"] if c in "X*" else tm["chao"][(x + y) % 2]
            pygame.draw.rect(s, cor, (x * cel, y * cel, cel, cel))
    for k, (sx, sy) in enumerate(SPAWNS):
        pygame.draw.circle(s, CORES[k], (sx * cel + cel // 2, sy * cel + cel // 2), cel // 2 - 1)
    return s


PREVIAS = [previa(m) for m in MAPAS]
PREVIAS_CHEFE = [previa(arena_limpa(m)) for m in MAPAS]


def selecao_mapa(aviso=None, previas=PREVIAS):
    """Retorna o índice do mapa escolhido, ou None se o jogador apertar Esc."""
    escolhido = 0
    cartas = [pygame.Rect(120 + (i % 3) * 200, 130 + (i // 3) * 185, 160, 170) for i in range(len(MAPAS))]
    botao = pygame.Rect(TELA_W // 2 - 80, 520, 160, 50)
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                for i, c in enumerate(cartas):
                    if c.collidepoint(e.pos):
                        if i == escolhido:
                            return escolhido
                        escolhido = i
                        break
                if botao.collidepoint(e.pos):
                    return escolhido
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    return None
                if e.key == pygame.K_RIGHT:
                    escolhido = (escolhido + 1) % len(cartas)
                if e.key == pygame.K_LEFT:
                    escolhido = (escolhido - 1) % len(cartas)
                if e.key == pygame.K_DOWN:
                    escolhido = (escolhido + 3) % len(cartas)
                if e.key == pygame.K_UP:
                    escolhido = (escolhido - 3) % len(cartas)
                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return escolhido
        tela.fill((20, 22, 31))
        blit_centralizado(fonte_g, "Escolha o mapa", (255, 159, 28), 50)
        blit_centralizado(fonte, "Clique ou use as setas, Enter para jogar   |   Esc = voltar", (220, 220, 220), 92)
        if aviso:
            blit_centralizado(fonte_p, aviso, (255, 202, 58), 114)
        for i, c in enumerate(cartas):
            pygame.draw.rect(tela, (35, 39, 56), c, border_radius=12)
            if i == escolhido:
                pygame.draw.rect(tela, (255, 159, 28), c, 3, border_radius=12)
            tela.blit(previas[i], previas[i].get_rect(center=(c.centerx, c.y + 70)))
            n = fonte.render(MAPAS[i]["nome"], True, (255, 255, 255))
            tela.blit(n, n.get_rect(center=(c.centerx, c.y + 148)))
        pygame.draw.rect(tela, (255, 159, 28), botao, border_radius=10)
        t = fonte.render("JOGAR", True, (0, 0, 0))
        tela.blit(t, t.get_rect(center=botao.center))
        pygame.display.flip()
        clock.tick(60)


def executar_partida(personagens, mapa, modo, extra):
    """Roda a partida até o jogador voltar ao menu com Esc."""
    parar_musica()
    jogo = Jogo(personagens, mapa, modo, **extra)
    while True:
        dt = clock.tick(60)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE and jogo.fim:
                    play_music("menu")
                    return
                if e.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if jogo.fim:
                        jogo = Jogo(personagens, mapa, modo, **extra)
                    elif modo >= 2:
                        if jogo.atores[0].jogador_id == 1 and e.key == pygame.K_SPACE:
                            jogo.por_bomba(jogo.atores[0])
                        elif (
                            len(jogo.atores) > 1
                            and jogo.atores[1].humano
                            and jogo.atores[1].jogador_id == 2
                            and e.key == pygame.K_RETURN
                        ):
                            jogo.por_bomba(jogo.atores[1])
                    else:
                        jogo.por_bomba(jogo.atores[0])
        if not jogo.fim:
            jogo.atualizar(dt, pygame.key.get_pressed())
        jogo.desenhar()
        pygame.display.flip()


# ---------- MODO COMPETITIVO ----------
def tela_proxima_partida(fase, a, b, nome_mapa, historico):
    """Apresenta a próxima partida do torneio. Retorna True para começar ou False para abandonar o torneio."""
    inicio = pygame.time.get_ticks()
    while True:
        agora = pygame.time.get_ticks()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    return False
                if e.key in (pygame.K_RETURN, pygame.K_SPACE) and agora - inicio > 500:
                    return True
        tela.fill((20, 22, 31))
        blit_centralizado(fonte_g, fase, (255, 159, 28), 56)
        blit_centralizado(fonte, "Mapa: " + nome_mapa, (200, 200, 200), 100)
        quadro = [0, 1, 0, 2][(agora // 160) % 4]
        for ident, cx, cor, ctrl in ((a, 200, CORES[0], "WASD + Espaço"), (b, 600, CORES[1], "Setas + Enter")):
            spr = SPR_XL[ident][quadro]
            pygame.draw.ellipse(tela, cor, (cx - 34, 302, 68, 20), 3)
            tela.blit(spr, spr.get_rect(midbottom=(cx, 316)))
            nome = fonte_m.render(NOMES[ident], True, (255, 255, 255))
            tela.blit(nome, nome.get_rect(center=(cx, 345)))
            c = fonte.render(ctrl, True, cor)
            tela.blit(c, c.get_rect(center=(cx, 372)))
        blit_centralizado(fonte_g, "VS", (255, 255, 255), 250)
        y = 430
        for linha in historico[-4:]:
            blit_centralizado(fonte_p, linha, (170, 170, 170), y)
            y += 22
        blit_centralizado(fonte, "Enter = começar   |   Esc = abandonar torneio", (150, 150, 150), 560)
        pygame.display.flip()
        clock.tick(60)


def partida_torneio(fase, a, b, mapa, historico):
    """Joga uma partida do torneio: 'a' usa WASD + Espaço e 'b' usa Setas + Enter.
    Se der empate, a partida é repetida. Retorna 0 se 'a' venceu, 1 se 'b' venceu ou None se abandonarem o torneio."""
    if not tela_proxima_partida(fase, a, b, mapa["nome"], historico):
        return None
    rotulos = [NOMES[a], NOMES[b]]
    while True:
        jogo = Jogo([a, b], mapa, 2, bots=False, rotulos=rotulos)
        fim_t, esc_t, repetir = None, -5000, False
        while not repetir:
            dt = clock.tick(60)
            agora = pygame.time.get_ticks()
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type != pygame.KEYDOWN:
                    continue
                if e.key == pygame.K_ESCAPE:
                    if agora - esc_t < 2000:
                        return None
                    esc_t = agora
                elif jogo.fim:
                    # pequena pausa pra ninguém pular o resultado sem querer apertando bomba
                    if e.key in (pygame.K_RETURN, pygame.K_SPACE) and agora - fim_t > 1000:
                        if jogo.vencedor is None:
                            repetir = True
                        else:
                            return jogo.vencedor
                elif e.key == pygame.K_SPACE:
                    jogo.por_bomba(jogo.atores[0])
                elif e.key == pygame.K_RETURN:
                    jogo.por_bomba(jogo.atores[1])
            if not jogo.fim:
                jogo.atualizar(dt, pygame.key.get_pressed())
                if jogo.fim:
                    fim_t = agora
                    jogo.dica_fim = "Enter = repetir a partida" if jogo.vencedor is None else "Enter = continuar"
            jogo.desenhar()
            if agora - esc_t < 2000:
                blit_centralizado(fonte_p, "Aperte Esc de novo para abandonar o torneio", (255, 202, 58), 10)
            pygame.display.flip()


def tela_podio(campeao, vice, terceiro, quarto):
    """Pódio final do torneio, com confete. Enter ou Esc volta ao menu."""
    inicio = pygame.time.get_ticks()
    cores_confete = CORES + [(255, 255, 255), (255, 159, 28)]
    confete = [[random.randint(0, TELA_W), random.randint(-TELA_H, 0), random.uniform(1.5, 4.0),
                random.choice(cores_confete), random.randint(4, 8)] for _ in range(90)]
    base = 500
    blocos = [  # (personagem, centro x, altura, cor, posição)
        (vice, 230, 120, (192, 192, 205), "2"),
        (campeao, 400, 170, (255, 202, 58), "1"),
        (terceiro, 570, 80, (205, 127, 50), "3"),
    ]
    while True:
        agora = pygame.time.get_ticks()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE)                     and agora - inicio > 800:
                return
        tela.fill((20, 22, 31))
        blit_centralizado(fonte_g, "PÓDIO", (255, 202, 58), 50)
        for c in confete:
            c[1] += c[2]
            if c[1] > TELA_H:
                c[0], c[1] = random.randint(0, TELA_W), -10
            pygame.draw.rect(tela, c[3], (c[0], c[1], c[4], c[4] + 2))
        for ident, cx, alt, cor, pos in blocos:
            r = pygame.Rect(cx - 80, base - alt, 160, alt)
            pygame.draw.rect(tela, cor, r)
            pygame.draw.rect(tela, (max(cor[0] - 70, 0), max(cor[1] - 70, 0), max(cor[2] - 70, 0)), r, 3)
            num = fonte_g.render(pos, True, (40, 40, 50))
            tela.blit(num, num.get_rect(center=(cx, base - alt + 45)))
            campeao_aqui = pos == "1"
            quadro = [0, 1, 0, 2][(agora // 160) % 4] if campeao_aqui else 0
            salto = abs(int(10 * math.sin(agora / 180))) if campeao_aqui else 0
            spr = SPR_XL[ident][quadro]
            tela.blit(spr, spr.get_rect(midbottom=(cx, base - alt - salto)))
            nome = fonte_m.render(NOMES[ident], True, (255, 255, 255))
            tela.blit(nome, nome.get_rect(center=(cx, base - alt - 122)))
            if campeao_aqui:
                rot = fonte_m.render("CAMPEÃO", True, (255, 202, 58))
                tela.blit(rot, rot.get_rect(center=(cx, base - alt - 148)))
        blit_centralizado(fonte, f"4º lugar: {NOMES[quarto]}", (170, 170, 170), 535)
        blit_centralizado(fonte_p, "Enter = voltar ao menu", (150, 150, 150), 572)
        pygame.display.flip()
        clock.tick(60)


def torneio():
    """Modo competitivo: 4 jogadores, 2 por vez. Semifinal 1, semifinal 2, disputa de 3º lugar e final no Coliseu,
    terminando no pódio. Retorna False se voltarem antes de começar (volta à escolha de modo)
    e True se o torneio terminou ou foi abandonado (volta ao menu principal)."""
    jog = selecao(4)
    if jog is None:
        return False
    idx_mapa = selecao_mapa("A final será no mapa Coliseu!")
    if idx_mapa is None:
        return False
    mapa = MAPAS[idx_mapa]
    historico = []

    def jogar(fase, a, b, mapa_partida):
        parar_musica()
        r = partida_torneio(fase, a, b, mapa_partida, historico)
        play_music("menu")
        if r is None:
            return None
        vencedor, perdedor = (a, b) if r == 0 else (b, a)
        historico.append(f"{fase}: {NOMES[vencedor]} venceu {NOMES[perdedor]}")
        return vencedor, perdedor

    s1 = jogar("SEMIFINAL 1", jog[0], jog[1], mapa)
    if s1 is None:
        return True
    s2 = jogar("SEMIFINAL 2", jog[2], jog[3], mapa)
    if s2 is None:
        return True
    disputa = jogar("DISPUTA DE 3º LUGAR", s1[1], s2[1], mapa)
    if disputa is None:
        return True
    final = jogar("FINAL", s1[0], s2[0], MAPA_FINAL)
    if final is None:
        return True
    tela_podio(final[0], final[1], disputa[0], disputa[1])
    return True


def main():
    abertura()
    while True:
        tela_inicial()
        while True:
            modo = escolha_modo()
            if modo is None:
                break
            extra = {}
            if modo == "chefe":
                equipe = escolha_equipe()
                if equipe is None:
                    continue
                modo, extra = equipe[0], {"num_bots": equipe[1], "chefao": True}
            if modo == 4:
                if torneio():
                    break
                continue
            voltar_ao_menu = False
            while not voltar_ao_menu:
                personagens = selecao(modo)
                if personagens is None:
                    break
                while not voltar_ao_menu:
                    idx_mapa = selecao_mapa("Arena limpa: sem cobertura!", PREVIAS_CHEFE) if extra else selecao_mapa()
                    if idx_mapa is None:
                        break
                    executar_partida(personagens, MAPAS[idx_mapa], modo, extra)
                    voltar_ao_menu = True
            if voltar_ao_menu:
                break


if __name__ == "__main__":
    main()