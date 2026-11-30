# ----------------------------------------------------------------------------
# FIS7F1 - 2026/2 - Trabalho de Simulação de Colisões, "bolas de sinuca"      
# Autora: Ana Letícia M. de S. Ferreira                                       
# ----------------------------------------------------------------------------

# ====================== IMPORTAÇÃO DAS BIBLIOTECAS ==========================
import pygame  # Biblioteca para a simulação gráfica
import numpy as np  # Biblioteca para cálculos numéricos e vetoriais
import random  # Biblioteca para gerar números aleatórios
import math  # Biblioteca para as funções trigonométricas (seno e cosseno)
import argparse  # Biblioteca nativa do Python para ler argumentos do terminal

                                      
# ================== LEITURA DE PARÂMETROS E CONFIGURAÇÕES ===================
# Leitura dos parâmetros pela linha de comando
parser = argparse.ArgumentParser(
    description="Simulação de Colisões de Esferas")
parser.add_argument("--n", type=int, default=15, help="Número de esferas")
parser.add_argument("--largura", type=int, default=720,
                    help="Largura da janela")
parser.add_argument("--altura", type=int, default=480, help="Altura da janela")
parser.add_argument("--vel", type=float, default=180.0,
                    help="Velocidade média inicial")
parser.add_argument("--dt", type=float, default=0.016,
                    help="Intervalo de tempo de integração (s)")
parser.add_argument("--raio", type=int, default=18, help="Raio das esferas")
args = parser.parse_args()

# Atribui os valores lidos (ou os padrões, caso nada seja digitado no terminal)
N_PARTICULAS = args.n
LARGURA = args.largura
ALTURA = args.altura
VEL_MEDIA = args.vel
DT = args.dt
RAIO = args.raio

# Define as possíveis cores das partículas (RGB)
PALETA_DE_CORES = [
    (115, 215, 255),  # Azul
    (135, 225, 155),  # Verde
    (195, 135, 255),  # Roxo
    (245, 220, 115),  # Amarelo
    (245, 165, 110),  # Laranja
    (240, 140, 185),  # Rosa
]

# ================= INICIALIZAÇÃO DA JANELA GRÁFICA (PYGAME) =================
pygame.init()
janela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Simulação de Colisões")

# Controlador de tempo (FPS)
FPS = 60
clock = pygame.time.Clock()

# ============== MODELAGEM FÍSICA DA ESFERA (CLASSE PARTÍCULA) ===============
class Particula:
    def __init__(self, posx, posy, vx, vy, raio, cor):
        # Vetores 2D usando NumPy (posição [x, y] e velocidade [vx, vy])
        self.pos = np.array([float(posx), float(posy)])
        self.vel = np.array([float(vx), float(vy)])
        self.raio = raio
        self.cor = cor

    def atualizar_posicao(self, dt):
        self.pos += self.vel * dt

    def colisao_parede(self, largura, altura):
        # Parede Esquerda (x < raio)
        if self.pos[0] - self.raio < 0:
            # Cola a borda da bola exatamente no 0
            self.pos[0] = self.raio
            self.vel[0] = -self.vel[0]      # Inverte a velocidade horizontal

        # Parede Direita (x > largura - raio)
        elif self.pos[0] + self.raio > largura:
            self.pos[0] = largura - self.raio
            self.vel[0] = -self.vel[0]

        # Parede Superior (y < raio)
        if self.pos[1] - self.raio < 0:
            # Cola a borda da bola exatamente no topo
            self.pos[1] = self.raio
            self.vel[1] = -self.vel[1]      # Inverte a velocidade vertical

        # Parede Inferior (y > altura - raio)
        elif self.pos[1] + self.raio > altura:
            self.pos[1] = altura - self.raio
            self.vel[1] = -self.vel[1]

    def colisao_particula(self, outra):
        # Vetor que liga o centro desta bola ao centro da outra
        vetor_dist = outra.pos - self.pos
        distancia = np.linalg.norm(vetor_dist)
        soma_raios = self.raio + outra.raio

        # Verifica se houve toque (e evita divisão por zero se distancia == 0)
        if 0 < distancia <= soma_raios:
            # Vetor unitário normal (direção da linha do impacto)
            normal = vetor_dist / distancia

            # Correção de sobreposição (afasta cada bola metade do que invadiu)
            sobreposicao = soma_raios - distancia
            self.pos -= normal * (sobreposicao / 2.0)
            outra.pos += normal * (sobreposicao / 2.0)

            # Velocidade relativa e produto escalar na direção normal
            vel_relativa = self.vel - outra.vel
            vel_normal = np.dot(vel_relativa, normal)

            # Só troca velocidade se estiverem se aproximando (vel_normal > 0)
            if vel_normal > 0:
                impulso = vel_normal * normal
                self.vel -= impulso
                outra.vel += impulso

    def desenhar(self, superficie):
        # O Pygame exige coordenadas inteiras (int) para desenhar o círculo
        centro = (int(self.pos[0]), int(self.pos[1]))
        pygame.draw.circle(superficie, self.cor, centro, self.raio)

# ======== CRIAÇÃO DAS ESFERAS COM POSIÇÕES E VELOCIDADES ALEATÓRIAS =========
lista_particulas = []

for i in range(N_PARTICULAS):
    # Sorteia posição até achar um espaço livre
    tentativas = 0
    while tentativas < 1000:
        px = random.uniform(RAIO + 5, LARGURA - RAIO - 5)
        py = random.uniform(RAIO + 5, ALTURA - RAIO - 5)
        nova_pos = np.array([px, py])

        # Verifica se está longe o suficiente de todas as bolas já criadas
        livre = True
        for outra in lista_particulas:
            if np.linalg.norm(nova_pos - outra.pos) < (RAIO + outra.raio + 2):
                livre = False
                break

        if livre:
            break
        tentativas += 1

    # Velocidade com módulo próximo à VEL_MEDIA e direção aleatória
    angulo = random.uniform(0, 2 * math.pi)
    modulo_vel = random.uniform(0.8 * VEL_MEDIA, 1.2 * VEL_MEDIA)
    vx = modulo_vel * math.cos(angulo)
    vy = modulo_vel * math.sin(angulo)

    cor = random.choice(PALETA_DE_CORES)
    lista_particulas.append(Particula(px, py, vx, vy, RAIO, cor))

# =========== LOOP PRINCIPAL DA SIMULAÇÃO (INTEGRAÇÃO E COLISÕES) ============
# Loop principal
rodando = True
while rodando:
    # Limita a taxa de quadros da tela a 60 FPS
    clock.tick(FPS)

    # Verifica se o usuário clicou no 'X' para fechar a janela
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            rodando = False

    janela.fill((15, 15, 20))

    # Atualiza posições e colisões com as paredes
    for particula in lista_particulas:
        particula.atualizar_posicao(DT)
        particula.colisao_parede(LARGURA, ALTURA)

    # Testa colisões entre pares únicos de partículas (i com j)
    for i in range(len(lista_particulas)):
        for j in range(i + 1, len(lista_particulas)):
            lista_particulas[i].colisao_particula(lista_particulas[j])

    # Desenha todas as partículas na tela
    for particula in lista_particulas:
        particula.desenhar(janela)

    pygame.display.update()

pygame.quit()
