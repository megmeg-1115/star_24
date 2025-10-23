# main.py
# Star Collector - 等速ロケット版（方向補正完全版）

import random
import math
import pygame

WIDTH, HEIGHT = 480, 640
FPS = 60

PLAYER_SPEED = 5
PLAYER_R = 16
STAR_R = 12
STARS_ON_FIELD = 5
GAME_TIME = 20.0

BG_COLOR = (10, 12, 26)
HUD_COLOR = (225, 230, 240)

def dist(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)

def random_star_pos():
    margin = 24
    return (random.randint(margin, WIDTH - margin),
            random.randint(margin + 44, HEIGHT - margin))

def make_star_field(n_bg=120):
    return [(random.randint(0, WIDTH-1), random.randint(0, HEIGHT-1),
             random.choice([1, 2]), random.randint(160, 255))
            for _ in range(n_bg)]

def jp_font(size):
    path = pygame.font.match_font('meiryo,ms gothic,arial unicode ms,arial')
    return pygame.font.Font(path, size)

def draw_star(surface, center, outer_r, color_fill, color_outline):
    cx, cy = center
    inner_r = outer_r * 0.48
    pts = []
    start_angle = -90
    for i in range(10):
        ang = math.radians(start_angle + i * 36)
        r = outer_r if i % 2 == 0 else inner_r
        x = cx + r * math.cos(ang)
        y = cy + r * math.sin(ang)
        pts.append((x, y))
    glow = pygame.Surface((outer_r*4, outer_r*4), pygame.SRCALPHA)
    pygame.draw.polygon(glow, (*color_fill, 45),
                        [(x - (cx - outer_r*2), y - (cy - outer_r*2)) for x, y in pts])
    surface.blit(glow, (cx - outer_r*2, cy - outer_r*2), special_flags=pygame.BLEND_PREMULTIPLIED)
    pygame.draw.polygon(surface, color_fill, pts)
    pygame.draw.polygon(surface, color_outline, pts, 2)

def draw_rocket(screen, center, angle_deg, moving):
    cx, cy = center
    w, h = 40, 54
    surf = pygame.Surface((w, h), pygame.SRCALPHA)

    body_rect = pygame.Rect(w*0.35, h*0.18, w*0.30, h*0.60)
    pygame.draw.ellipse(surf, (245, 245, 255), body_rect)
    nose_pts = [(w*0.50, h*0.02), (w*0.35, h*0.20), (w*0.65, h*0.20)]
    pygame.draw.polygon(surf, (235, 90, 100), nose_pts)
    pygame.draw.circle(surf, (150, 180, 255), (int(w*0.50), int(h*0.38)), 6)
    pygame.draw.circle(surf, (230, 235, 255), (int(w*0.50), int(h*0.38)), 6, 2)
    left_fin = [(w*0.35, h*0.62), (w*0.18, h*0.86), (w*0.38, h*0.82)]
    right_fin = [(w*0.65, h*0.62), (w*0.82, h*0.86), (w*0.62, h*0.82)]
    pygame.draw.polygon(surf, (220, 60, 70), left_fin)
    pygame.draw.polygon(surf, (220, 60, 70), right_fin)
    nozzle = pygame.Rect(w*0.42, h*0.76, w*0.16, h*0.10)
    pygame.draw.rect(surf, (120, 120, 130), nozzle, border_radius=5)

    if moving:
        flame_len = random.randint(8, 14)
        flame_w = random.randint(6, 8)
        fx = int(w*0.50)
        fy = int(h*0.86)
        flame_pts = [(fx - flame_w//2, fy), (fx + flame_w//2, fy), (fx, fy + flame_len)]
        pygame.draw.polygon(surf, (255, 180, 60), flame_pts)
        inner_pts = [(fx - flame_w//3, fy + 1), (fx + flame_w//3, fy + 1), (fx, fy + flame_len - 3)]
        pygame.draw.polygon(surf, (255, 240, 90), inner_pts)

    pygame.draw.ellipse(surf, (180, 185, 220), body_rect, 2)
    # ロケットは上向きが基準なので、90度引く
    rotated = pygame.transform.rotate(surf, -(angle_deg - 90))
    rect = rotated.get_rect(center=(int(cx), int(cy)))
    screen.blit(rotated, rect)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Star Collector - 等速ロケット（最終方向補正）")
    clock = pygame.time.Clock()

    font_s = jp_font(16)
    font_m = jp_font(20)
    font_l = jp_font(40)
    starfield = make_star_field()

    px, py = WIDTH // 2, HEIGHT // 2
    last_angle = 90
    score = 0
    time_left = GAME_TIME
    state = "start"
    result_text = ""
    stars = [random_star_pos() for _ in range(STARS_ON_FIELD)]

    while True:
        dt = clock.tick(FPS)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                return

        keys = pygame.key.get_pressed()

        if state == "start":
            screen.fill(BG_COLOR)
            title = font_l.render("Star Collector", True, (255, 255, 255))
            msg = font_m.render("スペースキーでスタート", True, (230, 230, 240))
            screen.blit(title, title.get_rect(center=(WIDTH//2, HEIGHT//2 - 30)))
            screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2 + 20)))
            pygame.display.flip()
            if keys[pygame.K_SPACE]:
                state = "playing"
                px, py = WIDTH//2, HEIGHT//2
                last_angle = 90
                score = 0
                time_left = GAME_TIME
                stars = [random_star_pos() for _ in range(STARS_ON_FIELD)]
            continue

        moving = False

        if state == "playing":
            time_left -= dt / 1000.0
            if time_left <= 0:
                time_left = 0
                result_text = "クリア！" if score >= 20 else "ゲームオーバー"
                state = "result"

            prev_px, prev_py = px, py
            mouse_buttons = pygame.mouse.get_pressed(3)

            if mouse_buttons[0]:
                mx, my = pygame.mouse.get_pos()
                px, py = mx, my
            else:
                dx = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT])
                dy = (keys[pygame.K_DOWN] - keys[pygame.K_UP])
                if dx or dy:
                    l = math.hypot(dx, dy)
                    dx /= l
                    dy /= l
                    px += dx * PLAYER_SPEED
                    py += dy * PLAYER_SPEED

            px = max(PLAYER_R, min(WIDTH - PLAYER_R, px))
            py = max(PLAYER_R + 36, min(HEIGHT - PLAYER_R, py))

            vx, vy = px - prev_px, py - prev_py
            if abs(vx) > 0.01 or abs(vy) > 0.01:
                moving = True
                # 上下左右がすべて正しくなる角度計算式
                last_angle = (math.degrees(math.atan2(-vy, vx)) + 360) % 360

            for i, (sx, sy) in enumerate(stars):
                if dist(px, py, sx, sy) < (PLAYER_R + STAR_R):
                    score += 1
                    stars[i] = random_star_pos()

        screen.fill(BG_COLOR)
        for x, y, r, a in starfield:
            pygame.draw.circle(screen, (255, 255, 255, a), (x, y), r)
        for sx, sy in stars:
            draw_star(screen, (int(sx), int(sy)), STAR_R, (255, 215, 0), (255, 255, 255))
        draw_rocket(screen, (px, py), last_angle, moving)

        hud1 = font_s.render(f"Time: {time_left:04.1f}s", True, HUD_COLOR)
        hud2 = font_s.render(f"Score: {score}", True, HUD_COLOR)
        screen.blit(hud1, (10, 8))
        screen.blit(hud2, (140, 8))

        if state == "result":
            band = pygame.Surface((WIDTH, 120), pygame.SRCALPHA)
            band.fill((0, 0, 0, 130))
            screen.blit(band, (0, HEIGHT//2 - 70))
            msg = font_l.render(result_text, True, (255, 255, 255))
            sub = font_m.render(f"スコア: {score}   Rキーで再挑戦", True, (225, 230, 240))
            screen.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2 - 8)))
            screen.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2 + 28)))
            if keys[pygame.K_r]:
                state = "start"

        pygame.display.flip()

if __name__ == "__main__":
    main()
