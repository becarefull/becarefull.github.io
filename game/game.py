import json
import math
import random
from pathlib import Path

import pygame


WIDTH = 800
HEIGHT = 600
FPS = 60
BACKGROUND = (46, 49, 65)
WHITE = (255, 255, 255)
GOOD_DONER = (222, 187, 132)
POISONED_DONER = (176, 75, 82)
PLAYER_COLOR = (126, 143, 196)
HIGH_SCORE_PATH = Path(__file__).with_name("high_score.json")


class Doner:
    def __init__(self, x, y, poisoned):
        self.rect = pygame.Rect(x, y, 54, 38)
        self.poisoned = poisoned
        self.speed = 190


def draw_player(surface, rect, sick=False):
    pygame.draw.ellipse(surface, (28, 30, 42), (rect.x + 8, rect.bottom - 8, rect.width - 16, 16))
    pygame.draw.rect(surface, PLAYER_COLOR, rect, border_radius=14)
    face_color = (198, 226, 191) if sick else (226, 229, 239)
    pygame.draw.circle(surface, face_color, (rect.centerx, rect.y + 4), 22)
    pygame.draw.circle(surface, BACKGROUND, (rect.centerx - 8, rect.y + 2), 3)
    pygame.draw.circle(surface, BACKGROUND, (rect.centerx + 8, rect.y + 2), 3)
    if sick:
        pulse = round(3 + 2 * math.sin(pygame.time.get_ticks() / 90))
        pygame.draw.circle(surface, (127, 180, 118), (rect.centerx, rect.y + 4), 28 + pulse, 3)
        pygame.draw.arc(surface, BACKGROUND, (rect.centerx - 8, rect.y + 12, 16, 8), 3.14, 6.28, 2)
    else:
        pygame.draw.arc(surface, BACKGROUND, (rect.centerx - 8, rect.y + 8, 16, 8), 3.14, 6.28, 2)


def draw_doner(surface, doner):
    color = POISONED_DONER if doner.poisoned else GOOD_DONER
    pygame.draw.rect(surface, (238, 224, 199), doner.rect, border_radius=12)
    filling = pygame.Rect(doner.rect.x + 5, doner.rect.y + 8, doner.rect.width - 10, 22)
    pygame.draw.rect(surface, color, filling, border_radius=8)
    pygame.draw.line(surface, (249, 235, 208), (filling.x + 7, filling.y + 7), (filling.right - 7, filling.y + 7), 3)
    if doner.poisoned:
        pygame.draw.line(surface, WHITE, (doner.rect.centerx - 6, doner.rect.centery - 6), (doner.rect.centerx + 6, doner.rect.centery + 6), 3)
        pygame.draw.line(surface, WHITE, (doner.rect.centerx + 6, doner.rect.centery - 6), (doner.rect.centerx - 6, doner.rect.centery + 6), 3)


def reset_game():
    player = pygame.Rect(WIDTH // 2 - 48, HEIGHT - 88, 96, 58)
    return player, [], 0, 3, False


def load_high_score():
    try:
        saved_data = json.loads(HIGH_SCORE_PATH.read_text(encoding="utf-8"))
        return max(0, int(saved_data.get("high_score", 0)))
    except (OSError, ValueError, TypeError, AttributeError):
        return 0


def save_high_score(score):
    try:
        HIGH_SCORE_PATH.write_text(
            json.dumps({"high_score": score}, indent=2),
            encoding="utf-8",
        )
    except OSError as error:
        print(f"Could not save high score: {error}")


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Don't Eat the Poisoned Doner - V1")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)
    large_font = pygame.font.Font(None, 64)

    player, doners, score, lives, game_over = reset_game()
    high_score = load_high_score()
    new_high_score = False
    game_started = False
    running = True
    last_spawn = pygame.time.get_ticks()
    sick_until = 0

    while running:
        delta_time = clock.tick(FPS) / 1000
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif not game_started and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    player, doners, score, lives, game_over = reset_game()
                    game_started = True
                    last_spawn = now
                elif game_over and event.key == pygame.K_r:
                    player, doners, score, lives, game_over = reset_game()
                    new_high_score = False
                    last_spawn = now
                    sick_until = 0

        if game_started and not game_over:
            difficulty = score // 50
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                player.x -= round(360 * delta_time)
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                player.x += round(360 * delta_time)
            player.clamp_ip(screen.get_rect())

            spawn_interval = max(320, 850 - difficulty * 70)
            if now - last_spawn >= spawn_interval:
                x = random.randint(24, WIDTH - 78)
                doner = Doner(x, -42, random.random() < 0.28)
                doner.speed += difficulty * 24
                doners.append(doner)
                last_spawn = now

            for doner in doners[:]:
                doner.rect.y += round(doner.speed * delta_time)
                if player.colliderect(doner.rect):
                    if doner.poisoned:
                        lives -= 1
                        sick_until = now + 950
                    else:
                        score += 10
                        if score > high_score:
                            high_score = score
                            new_high_score = True
                            save_high_score(high_score)
                    doners.remove(doner)
                elif doner.rect.top > HEIGHT:
                    doners.remove(doner)

            if lives <= 0:
                game_over = True

        screen.fill(BACKGROUND)
        for lane_x in (200, 400, 600):
            pygame.draw.line(screen, (67, 71, 91), (lane_x, 92), (lane_x, HEIGHT - 24), 2)

        pygame.draw.rect(screen, (38, 40, 54), (0, 0, WIDTH, 76))
        screen.blit(font.render(f"Score: {score}", True, WHITE), (24, 23))
        high_score_text = font.render(f"Best: {high_score}", True, WHITE)
        screen.blit(high_score_text, (172, 23))
        screen.blit(font.render(f"Lives: {lives}", True, WHITE), (WIDTH - 124, 23))
        difficulty = score // 50
        level_text = font.render(f"Level: {difficulty + 1}", True, WHITE)
        screen.blit(level_text, level_text.get_rect(center=(WIDTH // 2, 38)))

        for doner in doners:
            draw_doner(screen, doner)
        draw_player(screen, player, now < sick_until)

        if not game_started:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((20, 22, 32, 215))
            screen.blit(overlay, (0, 0))
            title = large_font.render("DON'T EAT THE POISONED DONER", True, WHITE)
            prompt = font.render("Press Enter or Space to start", True, WHITE)
            controls = font.render("Move: Left / Right arrows or A / D", True, WHITE)
            best = font.render(f"High score: {high_score}", True, WHITE)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 75)))
            screen.blit(controls, controls.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 15)))
            screen.blit(best, best.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))
            screen.blit(prompt, prompt.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 85)))
        elif game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((20, 22, 32, 190))
            screen.blit(overlay, (0, 0))
            title = large_font.render("GAME OVER", True, WHITE)
            final_score = font.render(f"Final score: {score}", True, WHITE)
            record = font.render(f"High score: {high_score}", True, WHITE)
            new_record = font.render("NEW HIGH SCORE!" if new_high_score else "", True, WHITE)
            restart = font.render("Press R to play again  |  Esc to quit", True, WHITE)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50)))
            screen.blit(final_score, final_score.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
            screen.blit(record, record.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 36)))
            screen.blit(new_record, new_record.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 68)))
            screen.blit(restart, restart.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 108)))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
