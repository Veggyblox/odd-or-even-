import pygame
import sys
import math

pygame.init()
WIDTH, HEIGHT = 1200, 700
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Odd/Even Flowchart - Clean")
CLOCK = pygame.time.Clock()

# Fonts
FONT = pygame.font.SysFont(None, 20)
MED = pygame.font.SysFont(None, 26)
BIG = pygame.font.SysFont(None, 32)

# Colors
BG = (250, 252, 255)
CARD = (245, 247, 250)
BORDER = (70, 80, 90)
ACCENT = (40, 120, 200)
GOOD = (45, 160, 75)
BAD = (200, 55, 60)
INACTIVE = (190, 195, 200)
SHADOW = (220, 225, 230)
TEXT = (20, 25, 30)

# Node geometry
NODE_W, NODE_H = 200, 70
LEFT_X = 100
CENTER_X = WIDTH // 2 + 60
RIGHT_X = WIDTH - 320

start_rect = pygame.Rect(LEFT_X, 70, NODE_W, NODE_H)       # oval
input_rect = pygame.Rect(LEFT_X, 200, NODE_W, NODE_H)      # parallelogram-like (rounded rect)
decision_center = (CENTER_X, 235)                         # diamond
even_rect = pygame.Rect(RIGHT_X, 140, NODE_W, NODE_H)
odd_rect = pygame.Rect(RIGHT_X, 300, NODE_W, NODE_H)
end_rect = pygame.Rect(RIGHT_X + 220, 220, NODE_W - 40, NODE_H)

# UI elements
input_box = pygame.Rect(CENTER_X - 160, 340, 360, 44)
check_btn = pygame.Rect(CENTER_X + 210, 340, 120, 44)
clear_btn = pygame.Rect(CENTER_X + 340, 340, 80, 44)

input_text = ""
result = None  # None / "even" / "odd" / "invalid"

# Helpers
def draw_shadow(rect, radius=6):
    s = rect.copy()
    s.x += 6; s.y += 6
    pygame.draw.rect(SCREEN, SHADOW, s, border_radius=radius)

def draw_rounded(rect, text, highlight=False, radius=10):
    color = GOOD if highlight and highlight is True else CARD
    pygame.draw.rect(SCREEN, color, rect, border_radius=radius)
    pygame.draw.rect(SCREEN, BORDER, rect, 2, border_radius=radius)
    lbl = MED.render(text, True, TEXT)
    SCREEN.blit(lbl, lbl.get_rect(center=rect.center))

def draw_oval(rect, text, highlight=False):
    # shadow
    s = rect.copy(); s.x += 6; s.y += 6
    pygame.draw.ellipse(SCREEN, SHADOW, s)
    color = CARD if not highlight else GOOD
    border = BORDER if not highlight else (10, 110, 30)
    pygame.draw.ellipse(SCREEN, color, rect)
    pygame.draw.ellipse(SCREEN, border, rect, 2)
    lbl = MED.render(text, True, TEXT)
    SCREEN.blit(lbl, lbl.get_rect(center=rect.center))

def draw_diamond(center, w=220, h=100, highlight=False, label=None):
    cx, cy = center
    pts = [(cx, cy - h//2), (cx + w//2, cy), (cx, cy + h//2), (cx - w//2, cy)]
    # shadow
    sh_pts = [(x+6,y+6) for x,y in pts]
    pygame.draw.polygon(SCREEN, SHADOW, sh_pts)
    color = CARD if not highlight else CARD
    border = BORDER if not highlight else (10, 90, 20)
    pygame.draw.polygon(SCREEN, color, pts)
    pygame.draw.polygon(SCREEN, border, pts, 2)
    if label:
        lbl = MED.render(label, True, TEXT)
        SCREEN.blit(lbl, lbl.get_rect(center=(cx, cy)))

def draw_parallelogram(rect, text, skew=18, highlight=False):
    # create a subtle parallelogram for Input node
    x, y, w, h = rect
    pts = [(x+skew, y), (x + w + skew, y), (x + w - skew, y + h), (x - skew, y + h)]
    # shadow
    sh = [(px+6, py+6) for px,py in pts]
    pygame.draw.polygon(SCREEN, SHADOW, sh)
    color = CARD if not highlight else GOOD
    pygame.draw.polygon(SCREEN, color, pts)
    pygame.draw.polygon(SCREEN, BORDER, pts, 2)
    lbl = MED.render(text, True, TEXT)
    SCREEN.blit(lbl, lbl.get_rect(center=(x + w//2 + skew//2, y + h//2)))

def draw_arrow(start, end, color=BORDER, width=3, label=None, label_offset=(0, -12)):
    pygame.draw.line(SCREEN, color, start, end, width)
    # arrowhead
    angle = math.atan2(end[1]-start[1], end[0]-start[0])
    ah = 10
    left = (end[0] - ah*math.cos(angle - math.pi/6), end[1] - ah*math.sin(angle - math.pi/6))
    right = (end[0] - ah*math.cos(angle + math.pi/6), end[1] - ah*math.sin(angle + math.pi/6))
    pygame.draw.polygon(SCREEN, color, [end, left, right])
    if label:
        mx = (start[0]+end[0])//2 + label_offset[0]
        my = (start[1]+end[1])//2 + label_offset[1]
        lbl = FONT.render(label, True, TEXT)
        SCREEN.blit(lbl, lbl.get_rect(center=(mx,my)))

def render():
    SCREEN.fill(BG)

    # Decide highlight booleans
    dec_high = result in ("even","odd")
    even_high = result == "even"
    odd_high = result == "odd"
    end_high = dec_high

    # Shadows then nodes
    draw_oval(start_rect, "Start", highlight=False)
    draw_parallelogram(input_rect, "Input number", highlight=False)
    draw_diamond(decision_center, w=220, h=120, highlight=dec_high, label="n % 2 == 0?")
    draw_rounded(even_rect, "Even", highlight=even_high)
    draw_rounded(odd_rect, "Odd", highlight=odd_high)
    draw_rounded(end_rect, "End", highlight=end_high)

    # Arrows with labels (clean straight lines)
    # Start -> Input (vertical)
    s1 = (start_rect.centerx, start_rect.bottom - 8)
    e1 = (input_rect.centerx, input_rect.top + 8)
    draw_arrow(s1, e1, color=GOOD if False else BORDER)

    # Input -> Decision
    s2 = (input_rect.right + 8, input_rect.centery)
    e2 = (decision_center[0] - 100, decision_center[1])
    draw_arrow(s2, e2, color=BORDER)

    # Decision -> Even (upper path; label Yes)
    ds = (decision_center[0] + 80, decision_center[1] - 18)
    de = (even_rect.left - 6, even_rect.centery - 18)
    draw_arrow(ds, de, color=GOOD if even_high else BORDER, label="Yes", label_offset=(-20,-12))

    # Decision -> Odd (lower path; label No)
    ds2 = (decision_center[0] + 80, decision_center[1] + 18)
    de2 = (odd_rect.left - 6, odd_rect.centery + 18)
    draw_arrow(ds2, de2, color=BAD if odd_high else BORDER, label="No", label_offset=(-20,12))

    # Even -> End
    deven_s = (even_rect.right + 6, even_rect.centery)
    deven_e = (end_rect.left + 6, end_rect.centery - 16)
    draw_arrow(deven_s, deven_e, color=GOOD if even_high else BORDER)

    # Odd -> End
    dodd_s = (odd_rect.right + 6, odd_rect.centery)
    dodd_e = (end_rect.left + 6, end_rect.centery + 16)
    draw_arrow(dodd_s, dodd_e, color=BAD if odd_high else BORDER)

    # Input box and buttons
    pygame.draw.rect(SCREEN, (255,255,255), input_box, border_radius=8)
    pygame.draw.rect(SCREEN, BORDER, input_box, 2, border_radius=8)
    text_display = input_text if input_text else "Type integer..."
    color_text = TEXT if input_text else INACTIVE
    txt_surf = MED.render(text_display, True, color_text)
    SCREEN.blit(txt_surf, (input_box.x + 12, input_box.y + input_box.h//2 - txt_surf.get_height()//2))

    # Check button
    pygame.draw.rect(SCREEN, ACCENT, check_btn, border_radius=8)
    pygame.draw.rect(SCREEN, (30,70,120), check_btn, 2, border_radius=8)
    SCREEN.blit(MED.render("Check", True, (255,255,255)), check_btn.inflate(-20,-12).topleft)

    # Clear button
    pygame.draw.rect(SCREEN, INACTIVE, clear_btn, border_radius=8)
    pygame.draw.rect(SCREEN, BORDER, clear_btn, 2, border_radius=8)
    SCREEN.blit(MED.render("Clear (C)", True, TEXT), clear_btn.inflate(-18,-12).topleft)

    # Result text
    if result == "even":
        rtxt = BIG.render("Result: Even", True, GOOD)
        SCREEN.blit(rtxt, (CENTER_X - 160, 410))
    elif result == "odd":
        rtxt = BIG.render("Result: Odd", True, BAD)
        SCREEN.blit(rtxt, (CENTER_X - 160, 410))
    elif result == "invalid":
        rtxt = BIG.render("Invalid input: enter an integer", True, (180,80,10))
        SCREEN.blit(rtxt, (CENTER_X - 160, 410))

    # Small instructions
    inst = FONT.render("Click box, type number, press Enter or click Check. Press C to clear.", True, INACTIVE)
    SCREEN.blit(inst, (LEFT_X, HEIGHT - 40))

    pygame.display.flip()

def check_input():
    global input_text, result
    s = input_text.strip()
    if s == "":
        result = "invalid"
        return
    try:
        n = int(s)
    except ValueError:
        result = "invalid"
        return
    result = "even" if n % 2 == 0 else "odd"

def main_loop():
    global input_text, result
    active = False
    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if input_box.collidepoint(ev.pos):
                    active = True
                else:
                    active = False
                if check_btn.collidepoint(ev.pos):
                    check_input()
                if clear_btn.collidepoint(ev.pos):
                    input_text = ""
                    result = None
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_c:
                    input_text = ""
                    result = None
                if active:
                    if ev.key == pygame.K_RETURN:
                        check_input()
                    elif ev.key == pygame.K_BACKSPACE:
                        input_text = input_text[:-1]
                    else:
                        ch = ev.unicode
                        if ch.isdigit() or (ch == '-' and len(input_text) == 0):
                            input_text += ch
        render()
        CLOCK.tick(60)

if __name__ == "__main__":
    main_loop()
