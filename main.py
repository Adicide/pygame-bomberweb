"""BomberWeb - jogo estilo Bomberman feito com pygame-ce (com sprites).
Instalar:  pip install pygame-ce
Rodar:     python main.py
Os sprites ficam em sprites/personagemN_parado.png, _andando1.png e _andando2.png (N = 1 a 10)."""
import os, random, sys
import pygame

BASE = os.path.dirname(os.path.abspath(__file__))
NOMES = ["LG TV", "Toguro", "Renan", "Azevedo", "Minora", "Silvia", "Heytor Japão", "Gilberto", "Dani", "Arthur"]
N = len(NOMES)
POSES = ["parado", "andando1", "andando2"]

W, H, T, HUD = 15, 13, 40, 40
CORES = [(255, 89, 94), (25, 130, 196), (138, 201, 38), (255, 202, 58)]
DIRS = [(0, -1), (0, 1), (-1, 0), (1, 0)]
SPAWNS = [(1, 1), (13, 11), (13, 1), (1, 11)]

# ---------- MAPAS ----------
# Cada mapa é uma lista de 13 linhas com 15 caracteres:
#   #  parede fixa (indestrutível)      .  chão livre
#   X  bloco destrutível (sempre existe) *  bloco destrutível (aparece em ~70% das partidas, sorteado)
# A borda precisa ser toda de '#'. Blocos '*' perto dos cantos de nascimento são removidos
# automaticamente, assim ninguém começa preso. Para criar um mapa novo, é só copiar um e editar.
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


for _m in MAPAS:
    validar_mapa(_m)

# Som de vitória (toca 1 vez ao fim da partida).
# Também coloque os efeitos sonoros para quando o usuário move o seletor e seleciona algo.

# Inicialização de áudio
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

def play_music(key):
    pygame.mixer.music.stop()
    # Para músicas mais longas, idealmente usar mixer.music para streaming,
    # mas para esse projeto simples, mixer.Sound funciona.
    SOUNDS[key].play(-1)

def play_sfx(key):
    SOUNDS[key].play()

pygame.init()
try:   # ícone da janela: usa a logo do jogo (definir antes do set_mode, como o pygame recomenda)
    _icone = pygame.transform.smoothscale(pygame.image.load(os.path.join(BASE, "sprites", "logo.png")), (32, 32))
    pygame.display.set_icon(_icone)
except (FileNotFoundError, pygame.error):
    pass   # sem sprites/logo.png, mantém o ícone padrão
# A janela agora é fixa em 800x600, mas o jogo renderiza na área de 600x560 centralizada
TELA_W, TELA_H = 800, 600
tela_render = pygame.Surface((W * T, H * T + HUD))
tela = pygame.display.set_mode((TELA_W, TELA_H))

# Função auxiliar para desenhar centralizado na tela real (800x600)
def blit_centralizado(fonte_obj, texto, cor, y):
    t = fonte_obj.render(texto, True, cor)
    tela.blit(t, t.get_rect(center=(TELA_W // 2, y)))

# Substituindo chamadas de 'tela' por 'tela_render' ou centralização nas funções de menu
def desenhar_menu(opcoes, selecionado, titulo):
    tela.fill((20, 22, 31))
    t = fonte_g.render(titulo, True, (255, 159, 28))
    tela.blit(t, t.get_rect(center=(TELA_W // 2, 50)))
    for i, op in enumerate(opcoes):
        y = 150 + i * 80
        cor = (255, 159, 28) if i == selecionado else (220, 220, 220)
        t = fonte_m.render(op, True, cor)
        tela.blit(t, t.get_rect(center=(TELA_W // 2, y)))
    pygame.display.flip()

def menu_manual():
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: return
        tela.fill((20, 22, 31))
        t = fonte_g.render("Manual", True, (255, 159, 28))
        tela.blit(t, t.get_rect(center=(TELA_W // 2, 40)))
        texto = [
            "Objetivo: Elimine todos os outros jogadores/bots usando bombas.",
            "Controles: J1 usa WASD + Espaço; J2 usa Setas + Enter.",
            "Power-ups: R (alcance), + (mais bombas).",
            "Aperte Esc para voltar."
        ]
        for i, linha in enumerate(texto):
            t = fonte_p.render(linha, True, (255, 255, 255))
            tela.blit(t, (100, 100 + i * 40))
        pygame.display.flip()
        clock.tick(60)

def menu_config():
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: return
        tela.fill((20, 22, 31))
        blit_centralizado(fonte_g, "Configurações", (255, 159, 28), 40)
        blit_centralizado(fonte_m, "Em breve: Áudio e efeitos sonoros", (220, 220, 220), 200)
        blit_centralizado(fonte_p, "Aperte Esc para voltar.", (150, 150, 150), 500)
        pygame.display.flip()
        clock.tick(60)

def escolha_modo():
    """Tela com 2 cards para escolher o modo. Retorna 2 (2 jogadores) ou 1 (vs bots); None se Esc."""
    selecionado = 0
    # Centralizando os cartões na tela de 800x600
    cartas = [pygame.Rect(175, 190, 210, 170), pygame.Rect(415, 190, 210, 170)]
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                for i, c in enumerate(cartas):
                    if c.collidepoint(e.pos):
                        if i == selecionado: return 2 - i
                        selecionado = i
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE: return None
                if e.key in (pygame.K_LEFT, pygame.K_RIGHT): selecionado = 1 - selecionado
                if e.key in (pygame.K_RETURN, pygame.K_SPACE): return 2 - selecionado
        tela.fill((20, 22, 31))
        blit_centralizado(fonte_g, "Escolha o modo", (255, 159, 28), 50)
        for i, c in enumerate(cartas):
            pygame.draw.rect(tela, (35, 39, 56), c, border_radius=12)
            if i == selecionado:
                pygame.draw.rect(tela, (255, 159, 28), c, 3, border_radius=12)
            tit = fonte_m.render("2 Jogadores" if i == 0 else "1 Jogador vs Bots", True,
                                 (255, 159, 28) if i == selecionado else (255, 255, 255))
            tela.blit(tit, tit.get_rect(center=(c.centerx, c.y + 30)))
            linhas = (["Local, no mesmo PC", "", "J1: WASD+Espaço", "J2: Setas+Enter"] if i == 0
                      else ["Você vs 3 bots", "", "WASD/Setas", "Espaço/Enter=bomba"])
            for j, lin in enumerate(linhas):
                tt = fonte.render(lin, True, (200, 200, 200))
                tela.blit(tt, tt.get_rect(center=(c.centerx, c.y + 72 + j * 24)))
        blit_centralizado(fonte, "Clique ou setas, Enter para escolher | Esc = voltar", (150, 150, 150), 500)
        pygame.display.flip()
        clock.tick(60)

# Para a tela de seleção de personagens e mapa, o ajuste deve seguir a mesma lógica de centralização.
# Como o código é longo, vou focar na renderização principal do jogo (Classe Jogo) primeiro.
# A tela de seleção precisará de ajustes manuais nas coordenadas dos objetos (Rects).
pygame.display.set_caption("BomberWeb")
clock = pygame.time.Clock()
fonte = pygame.font.SysFont(None, 24)
fonte_g = pygame.font.SysFont(None, 56)
fonte_m = pygame.font.SysFont(None, 28)   # subtítulos e botões
fonte_p = pygame.font.SysFont(None, 20)   # textos longos (manual e avisos)


def carregar(i, pose):
    """Carrega o sprite; se não existir, cria um círculo colorido numerado."""
    caminho = os.path.join(BASE, "sprites", f"personagem{i + 1}_{pose}.png")
    try:
        return pygame.image.load(caminho).convert_alpha()
    except (FileNotFoundError, pygame.error):
        s = pygame.Surface((64, 80), pygame.SRCALPHA)
        pygame.draw.circle(s, CORES[i % len(CORES)], (32, 40), 28)
        t = fonte_g.render(str(i + 1), True, (255, 255, 255))
        s.blit(t, t.get_rect(center=(32, 40)))
        return s


SPR_P = [[pygame.transform.scale(carregar(i, p), (32, 40)) for p in POSES] for i in range(N)]  # no jogo
SPR_G = [[pygame.transform.scale(carregar(i, p), (60, 75)) for p in POSES] for i in range(N)]  # no menu


class Ator:
    def __init__(self, ident, pos, humano, cor, jogador_id=None):
        self.id, self.x, self.y = ident, pos[0], pos[1]
        self.humano, self.vivo, self.cd = humano, True, 0
        self.max_bombas, self.alcance, self.cor = 1, 2, cor
        self.mov, self.passo = 0, 0   # animação de caminhada
        self.jogador_id = jogador_id   # 1 = WASD + Espaço, 2 = Setas + Enter (None = bot)


class Jogo:
    def __init__(self, personagens, mapa, num_jogadores=1):
        self.mapa, self.tema = mapa, mapa["tema"]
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
                if g != 1 and random.random() < .3:
                    self.pu[y][x] = random.choice("rb")
        self.num_jogadores = num_jogadores
        atores_info = []
        if num_jogadores >= 1:
            atores_info.append((personagens[0], 0, 1))   # jogador 1 (WASD): spawn (1,1)
        if num_jogadores >= 2:
            atores_info.append((personagens[1], 1, 2))   # jogador 2 (Setas): spawn (13,11)
        usados = [p for p in personagens if p is not None]
        outros = [i for i in range(N) if i not in usados]
        random.shuffle(outros)
        for i in range(4 - len(atores_info)):   # completa com bots até 4 atores
            atores_info.append((outros[i], len(atores_info), None))
        self.atores = [Ator(ident, SPAWNS[pos_idx], jogador_id is not None, CORES[idx % len(CORES)], jogador_id)
                       for idx, (ident, pos_idx, jogador_id) in enumerate(atores_info)]
        self.fim = None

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
        return s

    def mover(self, a, d):
        nx, ny = a.x + d[0], a.y + d[1]
        if self.livre(nx, ny):
            a.x, a.y = nx, ny
            a.mov, a.passo = 220, 1 - a.passo
            p = self.pu[ny][nx]
            if p:
                play_sfx("powerup")
                if p == "r":
                    a.alcance += 1
                else:
                    a.max_bombas += 1
                self.pu[ny][nx] = None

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
            if random.random() < .75:   # 25% de chance de hesitar um instante ao fugir (era 15%)
                d = self.passo_seguro(a, pg)
                if d:
                    self.mover(a, d)
            return
        alvos = self.explosao(a.x, a.y, a.alcance)
        vale = any(self.grade[y][x] == 2 or any(o is not a and o.vivo and (o.x, o.y) == (x, y) for o in self.atores)
                   for x, y in alvos)
        if vale and self.ativas(a) < a.max_bombas and random.random() < .35:   # menor frequência ao plantar bombas (era 55%)
            hip = {"x": a.x, "y": a.y, "r": a.alcance}
            if self.passo_seguro(a, self.perigo([hip])):
                self.por_bomba(a)
                return
        opcoes = [d for d in DIRS if self.livre(a.x + d[0], a.y + d[1]) and (a.x + d[0], a.y + d[1]) not in pg]
        if not opcoes:
            return
        inim = [o for o in self.atores if o is not a and o.vivo]
        d = random.choice(opcoes)
        if inim and random.random() < .25:   # menor frequência de perseguição direta (era 40%)
            t = min(inim, key=lambda o: abs(o.x - a.x) + abs(o.y - a.y))
            d = min(opcoes, key=lambda d: abs(t.x - a.x - d[0]) + abs(t.y - a.y - d[1]))
        if random.random() < .85:   # 15% de chance de hesitar durante movimentação normal
            self.mover(a, d)

    # ---------- atualização ----------
    def atualizar(self, dt, teclas):
        for b in self.bombas:
            b["t"] -= dt
        while True:
            b = next((z for z in self.bombas if z["t"] <= 0), None)
            if not b:
                break
            self.bombas.remove(b)
            play_sfx("explosion")
            for x, y in self.explosao(b["x"], b["y"], b["r"]):
                if self.grade[y][x] == 2:
                    self.grade[y][x] = 0
                self.fogos.append({"x": x, "y": y, "t": 450})
                o = self.bomba_em(x, y)
                if o:
                    o["t"] = 0
        for f in self.fogos:
            f["t"] -= dt
        self.fogos = [f for f in self.fogos if f["t"] > 0]
        for a in self.atores:
            if not a.vivo:
                continue
            a.cd -= dt
            a.mov -= dt
            if any(f["x"] == a.x and f["y"] == a.y for f in self.fogos):
                a.vivo = False
                play_sfx("lose")
                continue
            if a.cd > 0:
                continue
            if a.humano:
                d = None
                if a.jogador_id == 1:   # jogador 1: WASD (no modo 1P, setas também movem)
                    if teclas[pygame.K_w] or (self.num_jogadores < 2 and teclas[pygame.K_UP]): d = DIRS[0]
                    elif teclas[pygame.K_s] or (self.num_jogadores < 2 and teclas[pygame.K_DOWN]): d = DIRS[1]
                    elif teclas[pygame.K_a] or (self.num_jogadores < 2 and teclas[pygame.K_LEFT]): d = DIRS[2]
                    elif teclas[pygame.K_d] or (self.num_jogadores < 2 and teclas[pygame.K_RIGHT]): d = DIRS[3]
                elif a.jogador_id == 2:   # jogador 2: Setas (exclusivo)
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
        if len(humanos) == 1:
            if not self.atores[0].vivo:
                self.fim = "Você foi eliminado!"
            elif not any(a.vivo for a in self.atores[1:]):
                self.fim = "Você venceu!"
        elif len(humanos) == 2:   # modo local: o último humano vivo vence
            vivos = [a for a in humanos if a.vivo]
            if not vivos:
                self.fim = "Empate!"
            elif len(vivos) == 1:
                self.fim = "Jogador 1 (WASD) venceu!" if vivos[0].jogador_id == 1 else "Jogador 2 (Setas) venceu!"

    # Em vez de desenhar diretamente na 'tela', desenhamos na 'tela_render'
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
            pygame.draw.circle(tela_render, (17, 17, 17), (b["x"] * T + 20, b["y"] * T + 22 + HUD), raio)
            pygame.draw.rect(tela_render, (255, 159, 28), (b["x"] * T + 18, b["y"] * T + 4 + HUD, 4, 6))
        for f in self.fogos:
            cor = (255, 183, 3) if f["t"] > 200 else (251, 86, 7)
            pygame.draw.rect(tela_render, cor, (f["x"] * T + 4, f["y"] * T + 4 + HUD, T - 8, T - 8))
        for a in self.atores:
            if a.vivo:
                cx, base = a.x * T + 20, a.y * T + HUD + T
                pygame.draw.ellipse(tela_render, a.cor, (cx - 16, base - 9, 32, 12), 3)   # anel da cor do jogador
                spr = SPR_P[a.id][0 if a.mov <= 0 else 1 + a.passo]
                tela_render.blit(spr, spr.get_rect(midbottom=(cx, base)))
        x = 6
        for a in self.atores:
            img = fonte.render(("" if a.vivo else "X ") + NOMES[a.id], True, a.cor)
            tela_render.blit(img, (x, 10))
            x += img.get_width() + 16
        if self.fim:
            sombra = pygame.Surface(tela_render.get_size(), pygame.SRCALPHA)
            cor_sombra = (128, 128, 128, 100) if self.fim.lower() == "empate!" else (200, 0, 0, 170) if "venceu" not in self.fim.lower() else (0, 200, 0, 170)
            sombra.fill(cor_sombra)
            tela_render.blit(sombra, (0, 0))
            t = fonte_g.render(self.fim, True, (255, 255, 255))
            tela_render.blit(t, t.get_rect(center=(tela_render.get_width() // 2, 250)))
            t = fonte.render("Enter = jogar de novo   |   Esc = menu", True, (255, 255, 255))
            tela_render.blit(t, t.get_rect(center=(tela_render.get_width() // 2, 300)))

        # Blita o render final na tela centralizada
        tela.fill((20, 22, 31))
        tela.blit(tela_render, ((TELA_W - tela_render.get_width()) // 2, (TELA_H - tela_render.get_height()) // 2))


def abertura():
    """Tela de abertura com a logo (sprites/logo.png). Enter ou clique vai para o menu; Esc fecha o jogo."""
    try:
        logo = pygame.image.load(os.path.join(BASE, "sprites", "logo.png")).convert_alpha()
        logo = pygame.transform.scale(logo, (logo.get_width() * 3 // 4, logo.get_height() * 3 // 4))
    except (FileNotFoundError, pygame.error):
        logo = None   # sem logo.png, mostra só o título em texto
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN or (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE)):
                return
        tela.fill((20, 22, 31))
        if logo:
            tela.blit(logo, logo.get_rect(center=(tela.get_width() // 2, 250)))
        else:
            t = fonte_g.render("BomberWeb", True, (255, 159, 28))
            tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 250)))
        if (pygame.time.get_ticks() // 500) % 2:
            t = fonte.render("Aperte Enter para começar", True, (220, 220, 220))
            tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 500)))
        pygame.display.flip()
        clock.tick(60)


def desenhar_menu(opcoes, selecionado, titulo):
    tela.fill((20, 22, 31))
    t = fonte_g.render(titulo, True, (255, 159, 28))
    tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 50)))
    for i, op in enumerate(opcoes):
        y = 150 + i * 80
        cor = (255, 159, 28) if i == selecionado else (220, 220, 220)
        t = fonte_m.render(op, True, cor)
        tela.blit(t, t.get_rect(center=(tela.get_width() // 2, y)))
    pygame.display.flip()


def menu_manual():
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: return
        tela.fill((20, 22, 31))
        t = fonte_g.render("Manual", True, (255, 159, 28))
        tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 40)))
        texto = [
            "Objetivo: Elimine todos os outros jogadores/bots usando bombas.",
            "Controles: J1 usa WASD + Espaço; J2 usa Setas + Enter (no modo 1P, os dois esquemas funcionam).",
            "Power-ups:",
            "- R (Vermelho): Aumenta o alcance da explosão.",
            "- + (Azul): Aumenta o número de bombas que você pode ter ativas.",
            "Dicas: Cuidado para não se prender com suas próprias bombas!",
            "Aperte Esc para voltar."
        ]
        for i, linha in enumerate(texto):
            t = fonte_p.render(linha, True, (255, 255, 255))
            tela.blit(t, (40, 100 + i * 30))
        pygame.display.flip()
        clock.tick(60)


def menu_config():
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: return
        tela.fill((20, 22, 31))
        t = fonte_g.render("Configurações", True, (255, 159, 28))
        tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 40)))
        t = fonte_m.render("Em breve: Áudio e efeitos sonoros", True, (220, 220, 220))
        tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 200)))
        t = fonte_p.render("Aperte Esc para voltar.", True, (150, 150, 150))
        tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 500)))
        pygame.display.flip()
        clock.tick(60)


def tela_inicial():
    """Menu principal com opções."""
    opcoes = ["Jogar", "Manual", "Configurações", "Sair"]
    selecionado = 0
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_UP: selecionado = (selecionado - 1) % len(opcoes)
                if e.key == pygame.K_DOWN: selecionado = (selecionado + 1) % len(opcoes)
                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if selecionado == 0: return # jogar
                    elif selecionado == 1: menu_manual()
                    elif selecionado == 2: menu_config()
                    elif selecionado == 3:
                        pygame.quit(); sys.exit()
        desenhar_menu(opcoes, selecionado, "BomberWeb")
        clock.tick(60)


def escolha_modo():
    """Tela com 2 cards para escolher o modo. Retorna 2 (2 jogadores) ou 1 (vs bots); None se Esc."""
    selecionado = 0
    cartas = [pygame.Rect(75, 190, 210, 170), pygame.Rect(315, 190, 210, 170)]
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                for i, c in enumerate(cartas):
                    if c.collidepoint(e.pos):
                        if i == selecionado: return 2 - i   # 1º card = 2 jogadores, 2º = 1 jogador
                        selecionado = i
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE: return None
                if e.key in (pygame.K_LEFT, pygame.K_RIGHT): selecionado = 1 - selecionado
                if e.key in (pygame.K_RETURN, pygame.K_SPACE): return 2 - selecionado
        tela.fill((20, 22, 31))
        t = fonte_g.render("Escolha o modo", True, (255, 159, 28))
        tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 50)))
        for i, c in enumerate(cartas):
            pygame.draw.rect(tela, (35, 39, 56), c, border_radius=12)
            if i == selecionado:
                pygame.draw.rect(tela, (255, 159, 28), c, 3, border_radius=12)
            tit = fonte_m.render("2 Jogadores" if i == 0 else "1 Jogador vs Bots", True,
                                 (255, 159, 28) if i == selecionado else (255, 255, 255))
            tela.blit(tit, tit.get_rect(center=(c.centerx, c.y + 30)))
            linhas = (["Local, no mesmo PC", "", "J1: WASD + Espaço", "J2: Setas + Enter"] if i == 0
                      else ["Você contra 3 bots", "", "WASD ou Setas", "Espaço/Enter = bomba"])
            for j, lin in enumerate(linhas):
                tt = fonte.render(lin, True, (200, 200, 200))
                tela.blit(tt, tt.get_rect(center=(c.centerx, c.y + 72 + j * 24)))
        t = fonte.render("Clique ou use as setas, Enter para escolher   |   Esc = voltar", True, (150, 150, 150))
        tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 500)))
        pygame.display.flip()
        clock.tick(60)


def selecao(num_jogadores):
    """Escolhe o personagem do J1 e, se num_jogadores==2, do J2 sem permitir repetição."""
    escolhidos = [None, None]
    jogador_atual = 0  # 0 para J1, 1 para J2

    # Centralizando os cartões na tela de 800x600 (ajustado para 4 colunas)
    cartas = []
    for i in range(N):
        cartas.append(pygame.Rect(70 + (i % 4) * 165, 120 + (i // 4) * 130, 140, 120))
    botao = pygame.Rect(TELA_W // 2 - 80, 520, 160, 50)

    # Índice do personagem sendo focado pelo cursor
    foco = 0

    def confirmar(escolha):
        nonlocal jogador_atual, foco
        # No modo 2 jogadores, não permite escolher o mesmo personagem
        if num_jogadores == 2 and escolha in escolhidos:
            return None

        escolhidos[jogador_atual] = escolha
        if num_jogadores == 2 and jogador_atual == 0:
            jogador_atual = 1
            # Move o foco automaticamente para um personagem ainda livre
            while foco in escolhidos:
                foco = (foco + 1) % len(cartas)
            return None
        else:
            return escolhidos

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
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
                if e.key == pygame.K_ESCAPE: return None
                if e.key == pygame.K_RIGHT: foco = (foco + 1) % len(cartas)
                if e.key == pygame.K_LEFT: foco = (foco - 1) % len(cartas)
                if e.key == pygame.K_DOWN: foco = (foco + 4) % len(cartas)
                if e.key == pygame.K_UP: foco = (foco - 4) % len(cartas)

                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    res = confirmar(foco)
                    if res is not None:
                        return res

        tela.fill((20, 22, 31))
        t = fonte_g.render("BomberWeb", True, (255, 159, 28))
        tela.blit(t, t.get_rect(center=(TELA_W // 2, 40)))

        if num_jogadores == 1:
            txt_jogador = "Escolha seu personagem"
        else:
            txt_jogador = f"Jogador {jogador_atual + 1}: Escolha seu personagem"
        t = fonte.render(txt_jogador, True, (220, 220, 220))
        tela.blit(t, t.get_rect(center=(TELA_W // 2, 85)))

        bloqueado_foco = (num_jogadores == 2 and jogador_atual == 1 and foco == escolhidos[0])

        for i, c in enumerate(cartas):
            bloqueado = (num_jogadores == 2 and jogador_atual == 1 and i == escolhidos[0])

            if i == foco:
                cor_borda = (255, 89, 94) if bloqueado else (255, 159, 28)
            else:
                cor_borda = (35, 39, 56)

            cor_fundo = (50, 52, 64) if bloqueado else (35, 39, 56)
            pygame.draw.rect(tela, cor_fundo, c, border_radius=12)
            pygame.draw.rect(tela, cor_borda, c, 3 if i == foco else 1, border_radius=12)

            quadro = [0, 1, 0, 2][(pygame.time.get_ticks() // 160) % 4] if (i == foco and not bloqueado) else 0
            tela.blit(SPR_G[i][quadro], SPR_G[i][quadro].get_rect(center=(c.centerx, c.y + 50)))

            cor_nome = (140, 140, 140) if bloqueado else (255, 255, 255)
            n = fonte.render(NOMES[i], True, cor_nome)
            tela.blit(n, n.get_rect(center=(c.centerx, c.y + 102)))

            if bloqueado:
                sombra_bloq = pygame.Surface((c.width, c.height), pygame.SRCALPHA)
                sombra_bloq.fill((0, 0, 0, 140))
                tela.blit(sombra_bloq, c.topleft)
                badge = fonte_p.render("J1 (Escolhido)", True, (255, 89, 94))
                tela.blit(badge, badge.get_rect(center=(c.centerx, c.y + 18)))

        # Desenhar botão de avançar/confirmação
        cor_btn = (90, 90, 100) if bloqueado_foco else (255, 159, 28)
        cor_txt_btn = (160, 160, 160) if bloqueado_foco else (0, 0, 0)
        pygame.draw.rect(tela, cor_btn, botao, border_radius=10)
        t = fonte.render("OK", True, cor_txt_btn)
        tela.blit(t, t.get_rect(center=botao.center))

        # Mensagem de instrução na parte inferior
        if num_jogadores == 1:
            msg = "Enter/ESPAÇO para confirmar   |   Esc = voltar"
            cor_msg = (150, 150, 150)
        elif jogador_atual == 0:
            msg = "J1: Escolha seu personagem   |   Esc = voltar"
            cor_msg = (150, 150, 150)
        else:
            if bloqueado_foco:
                msg = "Personagem já escolhido pelo Jogador 1! Escolha outro.   |   Esc = voltar"
                cor_msg = (255, 89, 94)
            else:
                msg = "J2: Escolha seu personagem   |   Esc = voltar"
                cor_msg = (150, 150, 150)

        t = fonte.render(msg, True, cor_msg)
        tela.blit(t, t.get_rect(center=(TELA_W // 2, 500)))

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
    for k, (sx, sy) in enumerate(SPAWNS):   # bolinhas coloridas = pontos de nascimento
        pygame.draw.circle(s, CORES[k], (sx * cel + cel // 2, sy * cel + cel // 2), cel // 2 - 1)
    return s


PREVIAS = [previa(m) for m in MAPAS]


def selecao_mapa():
    """Retorna o índice do mapa escolhido, ou None se o jogador apertar Esc (volta aos personagens)."""
    escolhido = 0
    cartas = [pygame.Rect(95 + (i % 3) * 200, 150 + (i // 3) * 190, 160, 170) for i in range(len(MAPAS))]
    botao = pygame.Rect(TELA_W // 2 - 80, 520, 160, 50)
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE: return None
                if e.key == pygame.K_RIGHT: escolhido = (escolhido + 1) % len(cartas)
                if e.key == pygame.K_LEFT: escolhido = (escolhido - 1) % len(cartas)
                if e.key == pygame.K_DOWN: escolhido = (escolhido + 3) % len(cartas)
                if e.key == pygame.K_UP: escolhido = (escolhido - 3) % len(cartas)
                if e.key in (pygame.K_RETURN, pygame.K_SPACE): return escolhido
        tela.fill((20, 22, 31))
        t = fonte_g.render("Escolha o mapa", True, (255, 159, 28))
        tela.blit(t, t.get_rect(center=(TELA_W // 2, 50)))
        t = fonte.render("Clique ou use as setas, Enter para jogar   |   Esc = voltar", True, (220, 220, 220))
        tela.blit(t, t.get_rect(center=(TELA_W // 2, 90)))
        for i, c in enumerate(cartas):
            pygame.draw.rect(tela, (35, 39, 56), c, border_radius=12)
            if i == escolhido:
                pygame.draw.rect(tela, (255, 159, 28), c, 3, border_radius=12)
            tela.blit(PREVIAS[i], PREVIAS[i].get_rect(center=(c.centerx, c.y + 70)))
            n = fonte.render(MAPAS[i]["nome"], True, (255, 255, 255))
            tela.blit(n, n.get_rect(center=(c.centerx, c.y + 148)))
        pygame.draw.rect(tela, (255, 159, 28), botao, border_radius=10)
        t = fonte.render("JOGAR", True, (0, 0, 0))
        tela.blit(t, t.get_rect(center=botao.center))
        pygame.display.flip()
        clock.tick(60)


def main():
    abertura()
    while True:
        tela_inicial()   # menu; só sai daqui quando o jogador escolhe "Jogar"
        while True:
            modo = escolha_modo()
            if modo is None: break   # Esc na tela de modo -> volta ao menu principal

            while True:
                personagens = selecao(modo)
                if personagens is None: break # Esc -> volta à escolha do modo

                while True:
                    idx_mapa = selecao_mapa()
                    if idx_mapa is None: break # Esc -> volta à escolha de personagem

                    mapa = MAPAS[idx_mapa]
                    jogo = Jogo(personagens, mapa, modo)

                    voltar_ao_menu = False
                    while not voltar_ao_menu:
                        dt = clock.tick(60)
                        for e in pygame.event.get():
                            if e.type == pygame.QUIT:
                                pygame.quit(); sys.exit()
                            if e.type == pygame.KEYDOWN:
                                if e.key == pygame.K_ESCAPE and jogo.fim:
                                    voltar_ao_menu = True
                                    break
                                if e.key in (pygame.K_SPACE, pygame.K_RETURN):
                                    if jogo.fim:
                                        jogo = Jogo(personagens, mapa, modo)
                                    else:
                                        if modo >= 2:   # 2P: J1 usa ESPAÇO, J2 usa ENTER
                                            if jogo.atores[0].jogador_id == 1 and e.key == pygame.K_SPACE:
                                                jogo.por_bomba(jogo.atores[0])
                                            elif len(jogo.atores) > 1 and jogo.atores[1].humano and jogo.atores[1].jogador_id == 2 and e.key == pygame.K_RETURN:
                                                jogo.por_bomba(jogo.atores[1])
                                        else:   # 1P: qualquer um funciona
                                            jogo.por_bomba(jogo.atores[0])

                        if voltar_ao_menu: break

                        if not jogo.fim:
                            jogo.atualizar(dt, pygame.key.get_pressed())
                        jogo.desenhar()
                        pygame.display.flip()

                    if voltar_ao_menu:
                        break # Sai da seleção de mapa e volta ao menu

                if idx_mapa is None:
                    continue # Volta para selecao(modo)
                break # Se saiu do jogo (voltar_ao_menu), quebra loop de personagens

            if personagens is None:
                continue # Volta para escolha_modo()
            break # Se saiu do jogo, quebra loop de modo e volta para tela_inicial()


if __name__ == "__main__":
    main()