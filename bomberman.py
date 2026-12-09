# ATENÇÃO: Esse código é o inicial e VAI SER ALTERADO DEPOIS!!!
import pygame

pygame.init()

tela = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Meu jogo com pygame-ce")
clock = pygame.time.Clock()

rodando = True
while rodando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

    tela.fill((30, 30, 40))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()