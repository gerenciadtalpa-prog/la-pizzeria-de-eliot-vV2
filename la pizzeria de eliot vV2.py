
import os
import pygame
import pgzrun
from math import cos, radians, sin
from random import randint
from pgzero.actor import Actor

os.chdir(os.path.dirname(os.path.abspath(__file__)))

WIDTH = 1597
HEIGHT = 800
CLICK_RADIUS = 40

nivel = 1
personajes = ["eliotvv2", "noodvv2","007n7vv2","shedletskyvv2","veronicavv2"]
time_left = 90
vidas = 5
dots = []
direcciones = []
lines = []
next_dot = 0
message = ""
game_over = False
SEPARACION_PERSONAJES = 8
musica_activa = False
volumen = 0.3
fuego_fondo = None
os.environ["SDL_VIDEO_CENTERED"] = "1"

def establecer_volumen():
    music.set_volume(volumen)
    sounds.touch.set_volume(volumen)
    sounds.lose.set_volume(volumen)
    sounds.win.set_volume(volumen)


def iniciar_musica():
    global musica_activa
    if musica_activa:
        return
    establecer_volumen()
    music.play("game_loop")
    musica_activa = True


def detener_musica():
    global musica_activa
    if musica_activa:
        music.stop()
        musica_activa = False


def reproducir_tiempo_agotado():
    detener_musica()
    sounds.lose.play()


def reproducir_ganar():
    detener_musica()
    sounds.win.play()


def reproducir_perder():
    detener_musica()
    sounds.lose.play()


def hay_superposicion(personaje, x, y, indice_actual=-1):
    for indice, otro in enumerate(dots):
        if indice == indice_actual:
            continue

        distancia_x = abs(x - otro.x)
        distancia_y = abs(y - otro.y)
        ancho = (personaje.width + otro.width) / 2 + SEPARACION_PERSONAJES
        alto = (personaje.height + otro.height) / 2 + SEPARACION_PERSONAJES

        if distancia_x < ancho and distancia_y < alto:
            return True

    return False

def crear_nivel():
    global dots, direcciones, time_left

    time_left = max(10, 90 - (nivel - 1) * 10)
    dots = []
    direcciones = []
    cantidad = 8 + nivel * 2  # Nivel 1: 10 Eliot; nivel 2: 12...

    for _ in range(cantidad):
        actor = Actor(personajes[_ % len(personajes)])

        limite_x = actor.width / 2
        limite_y = actor.height / 2
        posicion_encontrada = False

        for _intento in range(300):
            x = randint(int(limite_x), int(WIDTH - limite_x))
            y = randint(int(limite_y), int(HEIGHT - limite_y))
            if not hay_superposicion(actor, x, y):
                actor.pos = x, y
                posicion_encontrada = True
                break

        if not posicion_encontrada:
            for y in range(int(limite_y), HEIGHT - int(limite_y), 40):
                for x in range(int(limite_x), WIDTH - int(limite_x), 40):
                    if not hay_superposicion(actor, x, y):
                        actor.pos = x, y
                        posicion_encontrada = True
                        break
                if posicion_encontrada:
                    break

        dots.append(actor)
        angulo = radians(randint(0, 359))
        direcciones.append((cos(angulo), sin(angulo)))


crear_nivel()

def draw():
    global fuego_fondo

    screen.fill("black")  # pyright: ignore[reportUndefinedVariable]
    if fuego_fondo is None:
        fuego_fondo = pygame.transform.scale(images.fuego, (WIDTH, HEIGHT))
    screen.surface.blit(fuego_fondo, (0, 0))
    screen.draw.text(f"Tiempo: {time_left}", (10, 10), color="white")
    screen.draw.text(f"Nivel: {nivel}", (150, 10), color="white")
    screen.draw.text(f"Vidas: {vidas}", (280, 10), color="white")
    screen.draw.text(f"Volumen: {int(volumen * 100)}% (flechas ↑/↓)", (410, 10), color="white")
    screen.draw.text("Presiona R para volver a jugar", center=(WIDTH // 2, HEIGHT -     50), fontsize=28)

    for line in lines:
        screen.draw.line(line[0], line[1], (255, 0, 0))

    number = 1
    tamano_numero = 45 if nivel >= 5 else 30
    for actor in dots:
        actor.draw()
        screen.draw.text(
            str(number),
            (actor.pos[0] + 12, actor.pos[1] + 12),
            color="purple",
            fontsize=tamano_numero
        )
        number += 1

    if message:
        if message == "Ganaste el juego":
            color_mensaje = "lime"
        elif "perdiste" in message.lower() or message == "Se acabo el tiempo":
            color_mensaje = "red"
        else:
            color_mensaje = "blue"

        screen.draw.text(
            message,
            center=(WIDTH // 2, HEIGHT // 2),
            fontsize=32,
            color=color_mensaje
        )


def update():
    if nivel < 5 or message or game_over:
        return

    velocidad = 1 + (nivel - 5) * 0.5

    for indice, actor in enumerate(dots):
        dx, dy = direcciones[indice]
        x = actor.x + dx * velocidad
        y = actor.y + dy * velocidad
        limite_x = actor.width / 2
        limite_y = actor.height / 2

        if x < limite_x:
            x = limite_x
            dx = abs(dx)
        elif x > WIDTH - limite_x:
            x = WIDTH - limite_x
            dx = -abs(dx)

        if y < limite_y:
            y = limite_y
            dy = abs(dy)
        elif y > HEIGHT - limite_y:
            y = HEIGHT - limite_y
            dy = -abs(dy)

        if hay_superposicion(actor, x, y, indice):
            dx = -dx
            dy = -dy
        else:
            actor.pos = (x, y)

        direcciones[indice] = (dx, dy)


def update_timer():
    global time_left, message, game_over, vidas, next_dot, lines

    if time_left > 0 and not message and not game_over:
        time_left -= 1
        if time_left == 0:
            vidas -= 1
            next_dot = 0
            lines = []
            if vidas == 0:
                message = "Se acabo el tiempo"
                game_over = True
                reproducir_tiempo_agotado()
            else:
                time_left = max(10, 90 - (nivel - 1) * 10)
                sounds.lose.play()


def on_mouse_down(pos):
    global next_dot, lines, message, nivel, time_left, game_over, vidas

    if game_over:
        return

    if message == "lograste salvar las presonas de esta secion de la pizzeria de eliot que coolkid la insendio":
        nivel += 1
        crear_nivel()
        lines = []
        next_dot = 0
        message = ""
        return

    if next_dot < len(dots):
        actor = dots[next_dot]
        dx = pos[0] - actor.x
        dy = pos[1] - actor.y
        clicked_correct_dot = dx * dx + dy * dy <= CLICK_RADIUS * CLICK_RADIUS
    else:
        clicked_correct_dot = False




    if clicked_correct_dot:
        sounds.touch.play()
        if nivel >= 5:
            time_left += 10
        if next_dot > 0:
            lines.append((dots[next_dot - 1].pos, dots[next_dot].pos))
        next_dot += 1
        if next_dot == len(dots):
            if nivel == 10:
                message = "Ganaste el juego"
                game_over = True
                reproducir_ganar()
            else:
                message = "lograste salvar las presonas de esta secion de la pizzeria de eliot que coolkid la insendio"
    else:
        lines = []
        next_dot = 0
        vidas -= 1
        if vidas == 0:
            message = " no has seguido el orden correcto, perdiste y no lo lograste salvar a las personas atrapadas en la pizzeria de eliot que coolkid la insendio"
            game_over = True
            reproducir_perder()
        else:
            sounds.lose.play()


def reset_game():
    global nivel, time_left, next_dot, lines, message, game_over, vidas

    nivel = 1
    vidas = 5
    next_dot = 0
    lines = []
    message = ""
    game_over = False
    crear_nivel()
    iniciar_musica()


def on_key_down(key):
    global volumen

    if key == keys.UP:
        volumen = min(1.0, round(volumen + 0.05, 2))
        establecer_volumen()
    elif key == keys.DOWN:
        volumen = max(0.0, round(volumen - 0.05, 2))
        establecer_volumen()
    elif key == keys.R and game_over:
        reset_game()


clock.schedule_interval(update_timer, 1.0)
iniciar_musica()
pgzrun.go()

# eres un rescatista y debes salvar a las personas atrapadas de la pizzeria de eliot que coolkid la insendio debes recojer a las presonas atrapadas en un orden buena suerte
