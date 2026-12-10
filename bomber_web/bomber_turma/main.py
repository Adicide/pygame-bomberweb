"""Bomber Turma - jogo estilo Bomberman feito com pygame-ce (com sprites).
Instalar:  pip install pygame-ce
Rodar:     python main.py
Os sprites ficam em sprites/personagemN_parado.png, _andando1.png e _andando2.png (N = 1 a 6)."""
import os, random, sys
import pygame

BASE = os.path.dirname(os.path.abspath(__file__))
NOMES = ["LG TV", "Toguro", "Renan", "Azevedo", "Minora", "Silvia"]
N = len(NOMES)
POSES = ["parado", "andando1", "andando2"]

W, H, T, HUD = 15, 13, 40, 40
CORES = [(255, 89, 94), (25, 130, 196), (138, 201, 38), (255, 202, 58)]
DIRS = [(0, -1), (0, 1), (-1, 0), (1, 0)]
SPAWNS = [(1, 1), (13, 11), (13, 1), (1, 11)]

pygame.init()
tela = pygame.display.set_mode((W * T, H * T + HUD))
pygame.display.set_caption("Bomber Turma")
clock = pygame.time.Clock()
fonte = pygame.font.SysFont(None, 24)
fonte_g = pygame.font.SysFont(None, 56)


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
SPR_G = [[pygame.transform.scale(carregar(i, p), (80, 100)) for p in POSES] for i in range(N)]  # no menu


class Ator:
    def __init__(self, ident, pos, humano, cor):
        self.id, self.x, self.y = ident, pos[0], pos[1]
        self.humano, self.vivo, self.cd = humano, True, 0
        self.max_bombas, self.alcance, self.cor = 1, 2, cor
        self.mov, self.passo = 0, 0   # animação de caminhada


class Jogo:
    def __init__(self, escolhido):
        self.grade = [[0] * W for _ in range(H)]
        self.pu = [[None] * W for _ in range(H)]
        self.bombas, self.fogos = [], []
        for y in range(H):
            for x in range(W):
                borda = x in (0, W - 1) or y in (0, H - 1) or (x % 2 == 0 and y % 2 == 0)
                perto = any(abs(sx - x) + abs(sy - y) < 3 for sx, sy in SPAWNS)
                self.grade[y][x] = 1 if borda else (2 if not perto and random.random() < .7 else 0)
                if random.random() < .3:
                    self.pu[y][x] = random.choice("rb")
        outros = [i for i in range(N) if i != escolhido]
        random.shuffle(outros)
        ids = [escolhido] + outros[:3]
        self.atores = [Ator(i, SPAWNS[k], k == 0, CORES[k]) for k, i in enumerate(ids)]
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
            d = self.passo_seguro(a, pg)
            if d:
                self.mover(a, d)
            return
        alvos = self.explosao(a.x, a.y, a.alcance)
        vale = any(self.grade[y][x] == 2 or any(o is not a and o.vivo and (o.x, o.y) == (x, y) for o in self.atores)
                   for x, y in alvos)
        if vale and self.ativas(a) < a.max_bombas and random.random() < .8:
            hip = {"x": a.x, "y": a.y, "r": a.alcance}
            if self.passo_seguro(a, self.perigo([hip])):
                self.por_bomba(a)
                return
        opcoes = [d for d in DIRS if self.livre(a.x + d[0], a.y + d[1]) and (a.x + d[0], a.y + d[1]) not in pg]
        if not opcoes:
            return
        inim = [o for o in self.atores if o is not a and o.vivo]
        d = random.choice(opcoes)
        if inim and random.random() < .55:
            t = min(inim, key=lambda o: abs(o.x - a.x) + abs(o.y - a.y))
            d = min(opcoes, key=lambda d: abs(t.x - a.x - d[0]) + abs(t.y - a.y - d[1]))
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
                continue
            if a.cd > 0:
                continue
            if a.humano:
                d = None
                if teclas[pygame.K_UP] or teclas[pygame.K_w]: d = DIRS[0]
                elif teclas[pygame.K_DOWN] or teclas[pygame.K_s]: d = DIRS[1]
                elif teclas[pygame.K_LEFT] or teclas[pygame.K_a]: d = DIRS[2]
                elif teclas[pygame.K_RIGHT] or teclas[pygame.K_d]: d = DIRS[3]
                if d:
                    self.mover(a, d)
                    a.cd = 130
            else:
                self.bot(a)
                a.cd = 260
        if not self.atores[0].vivo:
            self.fim = "Você foi eliminado!"
        elif not any(a.vivo for a in self.atores[1:]):
            self.fim = "Você venceu!"

    # ---------- desenho ----------
    def desenhar(self):
        tela.fill((0, 0, 0))
        for y in range(H):
            for x in range(W):
                g = self.grade[y][x]
                r = pygame.Rect(x * T, y * T + HUD, T, T)
                cor = (75, 79, 107) if g == 1 else (181, 101, 29) if g == 2 else ((46, 125, 50) if (x + y) % 2 else (42, 112, 48))
                pygame.draw.rect(tela, cor, r)
                if g == 2:
                    pygame.draw.rect(tela, (122, 63, 10), r.inflate(-6, -6), 2)
                p = self.pu[y][x]
                if g == 0 and p:
                    pygame.draw.rect(tela, (255, 89, 94) if p == "r" else (25, 130, 196), r.inflate(-20, -20))
                    tela.blit(fonte.render("R" if p == "r" else "+", True, (255, 255, 255)), (r.x + 14, r.y + 12))
        for b in self.bombas:
            raio = 13 + int(2 * pygame.math.Vector2(1, 0).rotate(b["t"] * 0.2).x)
            pygame.draw.circle(tela, (17, 17, 17), (b["x"] * T + 20, b["y"] * T + 22 + HUD), raio)
            pygame.draw.rect(tela, (255, 159, 28), (b["x"] * T + 18, b["y"] * T + 4 + HUD, 4, 6))
        for f in self.fogos:
            cor = (255, 183, 3) if f["t"] > 200 else (251, 86, 7)
            pygame.draw.rect(tela, cor, (f["x"] * T + 4, f["y"] * T + 4 + HUD, T - 8, T - 8))
        for a in self.atores:
            if a.vivo:
                cx, base = a.x * T + 20, a.y * T + HUD + T
                pygame.draw.ellipse(tela, a.cor, (cx - 16, base - 9, 32, 12), 3)   # anel da cor do jogador
                spr = SPR_P[a.id][0 if a.mov <= 0 else 1 + a.passo]
                tela.blit(spr, spr.get_rect(midbottom=(cx, base)))
        x = 6
        for a in self.atores:
            img = fonte.render(("" if a.vivo else "X ") + NOMES[a.id], True, a.cor)
            tela.blit(img, (x, 10))
            x += img.get_width() + 16
        if self.fim:
            sombra = pygame.Surface(tela.get_size(), pygame.SRCALPHA)
            sombra.fill((0, 0, 0, 170))
            tela.blit(sombra, (0, 0))
            t = fonte_g.render(self.fim, True, (255, 255, 255))
            tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 250)))
            t = fonte.render("Enter = jogar de novo   |   Esc = menu", True, (255, 255, 255))
            tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 300)))


def selecao():
    escolhido = 0
    cartas = []
    for i in range(N):
        cartas.append(pygame.Rect(40 + (i % 3) * 180, 120 + (i // 3) * 190, 160, 170))
    botao = pygame.Rect(tela.get_width() // 2 - 80, 510, 160, 50)
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                for i, c in enumerate(cartas):
                    if c.collidepoint(e.pos):
                        escolhido = i
                if botao.collidepoint(e.pos):
                    return escolhido
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RIGHT: escolhido = (escolhido + 1) % len(cartas)
                if e.key == pygame.K_LEFT: escolhido = (escolhido - 1) % len(cartas)
                if e.key in (pygame.K_RETURN, pygame.K_SPACE): return escolhido
        tela.fill((20, 22, 31))
        t = fonte_g.render("Bomber Turma", True, (255, 159, 28))
        tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 50)))
        t = fonte.render("Escolha seu personagem (clique ou setas) e aperte Enter", True, (220, 220, 220))
        tela.blit(t, t.get_rect(center=(tela.get_width() // 2, 90)))
        for i, c in enumerate(cartas):
            pygame.draw.rect(tela, (35, 39, 56), c, border_radius=12)
            if i == escolhido:
                pygame.draw.rect(tela, (255, 159, 28), c, 3, border_radius=12)
            # o personagem selecionado anda; os outros ficam parados
            quadro = [0, 1, 0, 2][(pygame.time.get_ticks() // 160) % 4] if i == escolhido else 0
            tela.blit(SPR_G[i][quadro], SPR_G[i][quadro].get_rect(center=(c.centerx, c.y + 70)))
            n = fonte.render(NOMES[i], True, (255, 255, 255))
            tela.blit(n, n.get_rect(center=(c.centerx, c.y + 148)))
        pygame.draw.rect(tela, (255, 159, 28), botao, border_radius=10)
        t = fonte.render("JOGAR", True, (0, 0, 0))
        tela.blit(t, t.get_rect(center=botao.center))
        pygame.display.flip()
        clock.tick(60)


def main():
    while True:
        escolhido = selecao()
        jogo = Jogo(escolhido)
        while True:
            dt = clock.tick(60)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE:
                        break
                    if e.key in (pygame.K_SPACE, pygame.K_RETURN):
                        if jogo.fim:
                            jogo = Jogo(escolhido)
                        else:
                            jogo.por_bomba(jogo.atores[0])
            else:
                if not jogo.fim:
                    jogo.atualizar(dt, pygame.key.get_pressed())
                jogo.desenhar()
                pygame.display.flip()
                continue
            break  # Esc -> volta ao menu


if __name__ == "__main__":
    main()
