import pygame
import sys
import random
import math
import json
import os
import numpy as np

# ==========================================
# 1. INITIALIZATION & SOUND SYNTHESIS (CO2 & CO5)
# ==========================================
# Pre-initialize audio mixer for low latency sound synthesis
try:
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()
    pygame.mixer.init()
    HAS_AUDIO = True
except Exception:
    pygame.init()
    HAS_AUDIO = False
pygame.font.init()

WIDTH, HEIGHT = 800, 650
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("FPV Rock Paper Scissors AI - CSM216 Upgraded")
CLOCK = pygame.time.Clock()
FPS = 60

# Color Palette
BG_COLOR = (15, 23, 42)
CARD_BG = (30, 41, 59)
TEXT_COLOR = (248, 250, 252)
ACCENT = (56, 189, 248)
WIN_COLOR = (34, 197, 94)
LOSE_COLOR = (239, 68, 68)
DRAW_COLOR = (234, 179, 8)
BUTTON_HOVER = (51, 65, 85)

# Fonts
FONT_MED = pygame.font.SysFont("Segoe UI", 22, bold=True)
FONT_LARGE_EMOJI = pygame.font.SysFont("Segoe UI Emoji", 85)
FONT_SMALL = pygame.font.SysFont("Segoe UI", 15)

RULES = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
COUNTER_RULES = {"rock": "paper", "paper": "scissors", "scissors": "rock"}
EMOJIS = {"rock": "✊", "paper": "✋", "scissors": "✌️"}


# --- NUMPY SYNTHESIZED SOUND GENERATOR (Fulfills CO2: NumPy Module) ---
def create_sine_wave(freq, duration, volume=0.25):
    """Generates procedural sound waves using NumPy arrays (CO2)."""
    if not HAS_AUDIO:
        return None
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    t = np.linspace(0, duration, n_samples, False)
    wave = np.sin(2 * np.pi * freq * t) * volume

    # Apply fade out envelope to avoid speaker pops
    fade = np.linspace(1, 0, n_samples)
    audio_data = (wave * fade * 32767).astype(np.int16)

    # Convert to 2-channel stereo
    stereo = np.column_stack((audio_data, audio_data))
    return pygame.sndarray.make_sound(stereo)


SOUNDS = {
    "beep": create_sine_wave(440, 0.08, 0.15),
    "shoot": create_sine_wave(880, 0.15, 0.3),
    "win": create_sine_wave(587.33, 0.3, 0.25),
    "lose": create_sine_wave(220, 0.35, 0.3),
    "draw": create_sine_wave(329.63, 0.2, 0.2)
}


def play_sfx(sound_key):
    if HAS_AUDIO and SOUNDS.get(sound_key):
        SOUNDS[sound_key].play()


# ==========================================
# 2. NON-REPETITIVE ADAPTIVE AI ENGINE (CO1 & CO6)
# ==========================================
class AdvancedRPSAI:
    """
    Prevents repetitive AI loops using an ensemble of:
    1. 2nd-Order Markov Chain (Pattern recognition based on player sequence history)
    2. Win-Stay, Lose-Shift (WSLS) Human Psychological Model
    3. Epsilon-Greedy Random Noise (20% dynamic exploration rate)
    """
    def __init__(self):
        self.history = []
        self.markov_chain = {}  # (prev_move1, prev_move2) -> {"rock": c1, "paper": c2, "scissors": c3}
        self.last_player_move = None
        self.last_ai_move = None
        self.last_result = None

    def record_round(self, player_move, ai_move, result):
        self.history.append(player_move)

        # Build 2nd-Order Markov Chain transitions
        if len(self.history) >= 3:
            state = (self.history[-3], self.history[-2])
            next_move = self.history[-1]
            if state not in self.markov_chain:
                self.markov_chain[state] = {"rock": 0, "paper": 0, "scissors": 0}
            self.markov_chain[state][next_move] += 1

        self.last_player_move = player_move
        self.last_ai_move = ai_move
        self.last_result = result

    def predict_next_player_move(self):
        # Strategy A: Markov Chain Prediction (Pattern Analysis)
        if len(self.history) >= 2:
            current_state = (self.history[-2], self.history[-1])
            if current_state in self.markov_chain:
                counts = self.markov_chain[current_state]
                if sum(counts.values()) > 0:
                    return max(counts, key=counts.get)

        # Strategy B: Win-Stay Lose-Shift Psychology Heuristic
        if self.last_result and self.last_player_move:
            if self.last_result == "player_win":
                # Winners tend to repeat their winning move
                return self.last_player_move
            elif self.last_result == "player_lose":
                # Losers tend to switch to the move that counters what just beat them
                return COUNTER_RULES[self.last_ai_move]

        # Strategy C: Random default weighted choice
        return random.choice(["rock", "paper", "scissors"])

    def choose_move(self):
        # 20% Epsilon-Greedy noise prevents the AI from falling into predictable feedback loops
        if random.random() < 0.20 or len(self.history) < 2:
            return random.choice(["rock", "paper", "scissors"])

        predicted_player_move = self.predict_next_player_move()
        # Return move that counters the predicted player move
        return COUNTER_RULES[predicted_player_move]


# ==========================================
# 3. PARTICLE SYSTEM & PARTICLES (CO5 Graphics)
# ==========================================
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-4, 4)
        self.life = 1.0
        self.decay = random.uniform(0.02, 0.05)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= self.decay

    def draw(self, surface):
        if self.life > 0:
            alpha_color = (
                int(self.color[0] * self.life),
                int(self.color[1] * self.life),
                int(self.color[2] * self.life)
            )
            pygame.draw.circle(surface, alpha_color, (int(self.x), int(self.y)), int(4 * self.life))


# ==========================================
# 4. GAME STATE MANAGEMENT (CO1 & CO5)
# ==========================================
class RockPaperScissorsGame:
    def __init__(self):
        self.ai_engine = AdvancedRPSAI()
        self.player_score = 0
        self.ai_score = 0
        self.round_num = 1
        self.state = "CHOOSING"
        self.timer = 5.0
        self.anim_timer = 0.0
        self.result_delay = 0.0
        self.player_choice = None
        self.ai_choice = None
        self.result_text = ""
        self.result_color = TEXT_COLOR

        self.particles = []
        self.last_beep_second = 5

        # Interactive Pygame Rect Buttons
        self.buttons = {
            "rock": pygame.Rect(180, 550, 130, 60),
            "paper": pygame.Rect(335, 550, 130, 60),
            "scissors": pygame.Rect(490, 550, 130, 60)
        }

    def reset_round(self):
        self.state = "CHOOSING"
        self.timer = 5.0
        self.anim_timer = 0.0
        self.player_choice = None
        self.ai_choice = None
        self.result_text = ""
        self.last_beep_second = 5

    def update(self, dt):
        # Update particles
        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)

        if self.state == "CHOOSING":
            self.timer -= dt

            # Sound countdown trigger
            current_sec = math.ceil(self.timer)
            if current_sec < self.last_beep_second and current_sec > 0:
                play_sfx("beep")
                self.last_beep_second = current_sec

            if self.timer <= 0:
                self.timer = 0
                if not self.player_choice:
                    self.player_choice = random.choice(["rock", "paper", "scissors"])
                self.trigger_shoot_phase()

        elif self.state == "ANIMATING":
            self.anim_timer += dt
            if self.anim_timer >= 1.2:
                self.evaluate_winner()
                self.state = "RESULT"
                self.result_delay = 2.5

        elif self.state == "RESULT":
            self.result_delay -= dt
            if self.result_delay <= 0:
                self.round_num += 1
                self.reset_round()

    def trigger_shoot_phase(self):
        # Double-Blind AI selection (No cheating)
        self.ai_choice = self.ai_engine.choose_move()
        self.state = "ANIMATING"
        self.anim_timer = 0.0
        play_sfx("shoot")

    def evaluate_winner(self):
        round_outcome = ""
        if self.player_choice == self.ai_choice:
            self.result_text = "IT'S A TIE!"
            self.result_color = DRAW_COLOR
            round_outcome = "draw"
            play_sfx("draw")
        elif RULES[self.player_choice] == self.ai_choice:
            self.player_score += 1
            self.result_text = f"YOU WIN! {self.player_choice.upper()} BEATS {self.ai_choice.upper()}"
            self.result_color = WIN_COLOR
            round_outcome = "player_win"
            play_sfx("win")
            self.spawn_particles(WIN_COLOR)
        else:
            self.ai_score += 1
            self.result_text = f"AI WINS! {self.ai_choice.upper()} BEATS {self.player_choice.upper()}"
            self.result_color = LOSE_COLOR
            round_outcome = "player_lose"
            play_sfx("lose")
            self.spawn_particles(LOSE_COLOR)

        # Record round to feed AI Machine Learning model
        self.ai_engine.record_round(self.player_choice, self.ai_choice, round_outcome)

    def spawn_particles(self, color):
        for _ in range(40):
            self.particles.append(Particle(WIDTH // 2, HEIGHT // 2, color))

    def handle_click(self, pos):
        if self.state == "CHOOSING":
            for key, rect in self.buttons.items():
                if rect.collidepoint(pos):
                    self.player_choice = key
                    play_sfx("beep")


# ==========================================
# 5. RENDERER & FPV 3D ANIMATION (CO5)
# ==========================================
def draw_ui(game, mouse_pos):
    SCREEN.fill(BG_COLOR)

    # 1. Header Scoreboard
    score_card = pygame.Rect(150, 15, 500, 60)
    pygame.draw.rect(SCREEN, CARD_BG, score_card, border_radius=12)
    pygame.draw.rect(SCREEN, (51, 65, 85), score_card, 2, border_radius=12)

    p_score_txt = FONT_MED.render(f"PLAYER: {game.player_score}", True, ACCENT)
    round_txt = FONT_MED.render(f"ROUND {game.round_num}", True, TEXT_COLOR)
    ai_score_txt = FONT_MED.render(f"AI: {game.ai_score}", True, LOSE_COLOR)

    SCREEN.blit(p_score_txt, (180, 30))
    SCREEN.blit(round_txt, (350, 30))
    SCREEN.blit(ai_score_txt, (570, 30))

    # 2. Dynamic Countdown Bar
    timer_bg = pygame.Rect(200, 90, 400, 10)
    pygame.draw.rect(SCREEN, CARD_BG, timer_bg, border_radius=5)

    if game.state == "CHOOSING":
        progress_width = int((game.timer / 5.0) * 400)
        timer_bar = pygame.Rect(200, 90, progress_width, 10)
        pygame.draw.rect(SCREEN, ACCENT, timer_bar, border_radius=5)

    # Status Message
    if game.state == "CHOOSING":
        status_msg = f"Select move ({max(0, math.ceil(game.timer))}s)" if not game.player_choice else f"Locked in: {game.player_choice.upper()}"
    elif game.state == "ANIMATING":
        status_msg = "Rock... Paper... Scissors... SHOOT!"
    else:
        status_msg = game.result_text

    status_surf = FONT_MED.render(status_msg, True, TEXT_COLOR if game.state != "RESULT" else game.result_color)
    SCREEN.blit(status_surf, (WIDTH // 2 - status_surf.get_width() // 2, 110))

    # 3. Dynamic FPV Hand Animations (Scale + Perspective Depth)
    ai_y_offset = 0
    player_y_offset = 0
    scale_factor = 1.0
    if game.state == "ANIMATING":
        # 3-Shake Bobbing motion
        sine_val = math.sin(game.anim_timer * 18)
        ai_y_offset = sine_val * 40
        player_y_offset = -sine_val * 40
        # Simulated FPV Depth: Hands get physically larger as they swing forward
        scale_factor = 1.0 + (abs(sine_val) * 0.25)

    # Select Emoji Gestures
    if game.state in ["CHOOSING", "ANIMATING"]:
        ai_hand_char = EMOJIS["rock"]
        player_hand_char = EMOJIS["rock"]
    else:
        ai_hand_char = EMOJIS[game.ai_choice]
        player_hand_char = EMOJIS[game.player_choice]

    # Render AI Hand (Inverted Top View)
    ai_surface = FONT_LARGE_EMOJI.render(ai_hand_char, True, TEXT_COLOR)
    if scale_factor != 1.0:
        new_w = int(ai_surface.get_width() * scale_factor)
        new_h = int(ai_surface.get_height() * scale_factor)
        ai_surface = pygame.transform.smoothscale(ai_surface, (new_w, new_h))

    ai_surface_rotated = pygame.transform.rotate(ai_surface, 180)
    SCREEN.blit(ai_surface_rotated, (WIDTH // 2 - ai_surface_rotated.get_width() // 2, 160 + ai_y_offset))

    # Render Player Hand (FPV Bottom View)
    player_surface = FONT_LARGE_EMOJI.render(player_hand_char, True, TEXT_COLOR)
    if scale_factor != 1.0:
        new_w = int(player_surface.get_width() * scale_factor)
        new_h = int(player_surface.get_height() * scale_factor)
        player_surface = pygame.transform.smoothscale(player_surface, (new_w, new_h))

    SCREEN.blit(player_surface, (WIDTH // 2 - player_surface.get_width() // 2, 360 + player_y_offset))

    # 4. Render Particle Effects
    for p in game.particles:
        p.draw(SCREEN)

    # 5. Interactive Control Buttons
    for key, rect in game.buttons.items():
        is_hovered = rect.collidepoint(mouse_pos)
        is_selected = (game.player_choice == key)

        btn_color = ACCENT if is_selected else (BUTTON_HOVER if is_hovered else CARD_BG)
        pygame.draw.rect(SCREEN, btn_color, rect, border_radius=12)
        pygame.draw.rect(SCREEN, ACCENT if is_hovered or is_selected else (51, 65, 85), rect, 2, border_radius=12)

        btn_txt = FONT_MED.render(f"{EMOJIS[key]} {key.upper()}", True, TEXT_COLOR)
        SCREEN.blit(btn_txt, (rect.centerx - btn_txt.get_width() // 2, rect.centery - btn_txt.get_height() // 2))

    pygame.display.flip()


# ==========================================
# 6. MAIN GAME LOOP
# ==========================================
def main():
    game = RockPaperScissorsGame()
    running = True
    while running:
        dt = CLOCK.tick(FPS) / 1000.0
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                game.handle_click(mouse_pos)
            elif event.type == pygame.KEYDOWN:
                if game.state == "CHOOSING":
                    if event.key == pygame.K_1:
                        game.player_choice = "rock"
                        play_sfx("beep")
                    elif event.key == pygame.K_2:
                        game.player_choice = "paper"
                        play_sfx("beep")
                    elif event.key == pygame.K_3:
                        game.player_choice = "scissors"
                        play_sfx("beep")

        game.update(dt)
        draw_ui(game, mouse_pos)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()