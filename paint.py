import pygame
from datetime import datetime
from tools import flood_fill   # ← ВАЖНО

def main():
    pygame.init()

    WIDTH, HEIGHT = 640, 480
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Paint")

    clock = pygame.time.Clock()

    canvas = pygame.Surface((WIDTH, HEIGHT))
    canvas.fill((255, 255, 255))

    font = pygame.font.SysFont("Arial", 24)

    size_map = {
        pygame.K_1: 2,
        pygame.K_2: 5,
        pygame.K_3: 10
    }
    brush_size = 5

    color_map = {
        'r': (255, 0, 0),
        'g': (0, 255, 0),
        'b': (0, 0, 255),
        'k': (0, 0, 0)
    }

    tool_map = {
        'q': 'pencil',
        'w': 'line',
        'e': 'rect',
        'c': 'circle',
        'f': 'fill',
        't': 'text'
    }

    current_color = color_map['b']
    current_tool = 'pencil'

    drawing = False
    start_pos = None
    last_pos = None
    current_pos = None

    typing = False
    text_input = ""
    text_pos = None

    running = True
    while running:

        screen.blit(canvas, (0, 0))

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE and not typing:
                    running = False

                # SAVE
                if event.key == pygame.K_s and (event.mod & pygame.KMOD_CTRL):
                    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                    filename = f"drawing_{timestamp}.png"
                    pygame.image.save(canvas, filename)
                    print("Saved:", filename)

                # TEXT
                if current_tool == 'text' and typing:

                    if event.key == pygame.K_RETURN:
                        text_surface = font.render(text_input, True, current_color)
                        canvas.blit(text_surface, text_pos)
                        typing = False
                        text_input = ""

                    elif event.key == pygame.K_ESCAPE:
                        typing = False
                        text_input = ""

                    elif event.key == pygame.K_BACKSPACE:
                        text_input = text_input[:-1]

                    else:
                        text_input += event.unicode

                    continue

                if event.key in size_map:
                    brush_size = size_map[event.key]

                key = pygame.key.name(event.key)

                if key in color_map:
                    current_color = color_map[key]

                elif key in tool_map:
                    current_tool = tool_map[key]

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                if current_tool == 'fill':
                    x, y = event.pos
                    flood_fill(canvas, x, y, current_color)

                elif current_tool == 'text':
                    text_pos = event.pos
                    text_input = ""
                    typing = True

                else:
                    drawing = True
                    start_pos = event.pos
                    last_pos = event.pos

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                drawing = False
                end = event.pos

                if current_tool == 'line' and start_pos:
                    pygame.draw.line(canvas, current_color, start_pos, end, brush_size)

                elif current_tool == 'rect' and start_pos:
                    pygame.draw.rect(canvas, current_color,
                                     (start_pos[0], start_pos[1],
                                      end[0] - start_pos[0],
                                      end[1] - start_pos[1]),
                                     brush_size)

                elif current_tool == 'circle' and start_pos:
                    dx = end[0] - start_pos[0]
                    dy = end[1] - start_pos[1]
                    radius = int((dx**2 + dy**2) ** 0.5)

                    pygame.draw.circle(canvas, current_color, start_pos, radius, brush_size)

                start_pos = None
                last_pos = None
                current_pos = None

            if event.type == pygame.MOUSEMOTION and drawing:

                if current_tool == 'pencil' and last_pos:
                    pygame.draw.line(canvas, current_color, last_pos, event.pos, brush_size)
                    last_pos = event.pos

                elif current_tool in ['line', 'rect', 'circle']:
                    current_pos = event.pos

        if drawing and start_pos and current_pos:

            if current_tool == 'line':
                pygame.draw.line(screen, current_color, start_pos, current_pos, brush_size)

            elif current_tool == 'rect':
                pygame.draw.rect(screen, current_color,
                                 (start_pos[0], start_pos[1],
                                  current_pos[0] - start_pos[0],
                                  current_pos[1] - start_pos[1]),
                                 brush_size)

            elif current_tool == 'circle':
                dx = current_pos[0] - start_pos[0]
                dy = current_pos[1] - start_pos[1]
                radius = int((dx**2 + dy**2) ** 0.5)

                pygame.draw.circle(screen, current_color, start_pos, radius, brush_size)

        if typing and text_input:
            text_surface = font.render(text_input, True, current_color)
            screen.blit(text_surface, text_pos)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


main()