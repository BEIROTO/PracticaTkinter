import math
import random
import tkinter as tk
import customtkinter as ctk

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class SpaceShooterApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("NEON OVERDRIVE // ARCADE PY")
        self.geometry("900x700")
        self.resizable(False, False)

        self.is_playing = False
        self.score = 0
        self.hp = 100
        self.dash_ready = True
        self.dash_cooldown = 0
        self.wave = 1

        self.keys = set()

        self.bullets = []
        self.enemies = []
        self.particles = []

        self._create_ui()
        self._bind_inputs()

    def _create_ui(self):
        self.hud_frame = ctk.CTkFrame(self, height=60, corner_radius=0, fg_color="#0b1022")
        self.hud_frame.pack(fill="x", side="top")

        self.lbl_hp = ctk.CTkLabel(
            self.hud_frame,
            text="HULL: 100%",
            font=("Orbitron", 14, "bold"),
            text_color="#00ff9d",
        )
        self.lbl_hp.pack(side="left", padx=20)

        self.lbl_score = ctk.CTkLabel(
            self.hud_frame,
            text="SCORE: 0000",
            font=("Orbitron", 16, "bold"),
            text_color="#00f5ff",
        )
        self.lbl_score.pack(expand=True)

        self.lbl_dash = ctk.CTkLabel(
            self.hud_frame,
            text="DASH: READY",
            font=("Orbitron", 14, "bold"),
            text_color="#ff2a85",
        )
        self.lbl_dash.pack(side="right", padx=20)

        self.canvas = tk.Canvas(
            self, width=900, height=640, bg="#050711", highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)

        self.show_start_overlay()

    def show_start_overlay(self):
        self.canvas.delete("all")
        self.canvas.create_text(
            450, 220, text="NEON OVERDRIVE", font=("Orbitron", 36, "bold"), fill="#00f5ff"
        )
        self.canvas.create_text(
            450, 270, text="-- ARCADE SURVIVAL --", font=("Rajdhani", 18, "bold"), fill="#ff2a85"
        )
        self.canvas.create_text(
            450,
            360,
            text="WASD / Flechas : Mover Nave\nClick Izquierdo : Disparar\nEspacio : Dash de Esquiva",
            font=("Consolas", 14),
            fill="#e2e8f0",
            justify="center",
        )

        self.btn_start = ctk.CTkButton(
            self,
            text="INICIAR PARTIDA",
            font=("Orbitron", 16, "bold"),
            fg_color="#00f5ff",
            text_color="#040711",
            hover_color="#0099ff",
            command=self.start_game,
        )
        self.canvas.create_window(450, 480, window=self.btn_start)

    def start_game(self):
        self.canvas.delete("all")
        self.is_playing = True
        self.score = 0
        self.hp = 100
        self.wave = 1
        self.dash_ready = True
        self.dash_cooldown = 0

        self.bullets.clear()
        self.enemies.clear()
        self.particles.clear()

        self.px = 450
        self.py = 500
        self.p_speed = 6

        self.update_hud()
        self.game_loop()

    def _bind_inputs(self):
        self.bind("<KeyPress>", lambda e: self.keys.add(e.keysym.lower()))
        self.bind("<KeyRelease>", lambda e: self.keys.discard(e.keysym.lower()))
        self.canvas.bind("<Button-1>", self.shoot)
        self.bind("<space>", lambda e: self.trigger_dash())

    def trigger_dash(self):
        if self.is_playing and self.dash_ready:
            self.dash_ready = False
            self.dash_cooldown = 60
            dx, dy = 0, 0
            if "w" in self.keys or "up" in self.keys:
                dy -= 1
            if "s" in self.keys or "down" in self.keys:
                dy += 1
            if "a" in self.keys or "left" in self.keys:
                dx -= 1
            if "d" in self.keys or "right" in self.keys:
                dx += 1

            if dx == 0 and dy == 0:
                dy = -1

            self.px = max(20, min(880, self.px + dx * 90))
            self.py = max(20, min(620, self.py + dy * 90))

            for _ in range(12):
                self.particles.append(
                    [self.px, self.py, random.uniform(-3, 3), random.uniform(-3, 3), 15, "#ff2a85"]
                )

    def shoot(self, event):
        if not self.is_playing:
            return
        dx = event.x - self.px
        dy = event.y - self.py
        dist = math.hypot(dx, dy) or 1
        vx = (dx / dist) * 12
        vy = (dy / dist) * 12

        self.bullets.append([self.px, self.py - 10, vx, vy])

    def spawn_enemy(self):
        if random.random() < 0.04 + (self.score * 0.00002):
            ex = random.randint(30, 870)
            ey = -20
            spd = random.uniform(2.0, 4.5)
            hp = random.choice([1, 2])
            color = "#ff2a85" if hp == 1 else "#ffb800"
            self.enemies.append([ex, ey, spd, hp, color])

    def update_hud(self):
        self.lbl_hp.configure(
            text=f"HULL: {self.hp}%", text_color="#00ff9d" if self.hp > 40 else "#ff2a85"
        )
        self.lbl_score.configure(text=f"SCORE: {self.score:05d}")
        if self.dash_ready:
            self.lbl_dash.configure(text="DASH: READY", text_color="#ff2a85")
        else:
            self.lbl_dash.configure(
                text=f"DASH: {int(self.dash_cooldown / 60 * 100)}%", text_color="#64748b"
            )

    def game_loop(self):
        if not self.is_playing:
            return

        self.canvas.delete("all")

        if ("w" in self.keys or "up" in self.keys) and self.py > 30:
            self.py -= self.p_speed
        if ("s" in self.keys or "down" in self.keys) and self.py < 610:
            self.py += self.p_speed
        if ("a" in self.keys or "left" in self.keys) and self.px > 30:
            self.px -= self.p_speed
        if ("d" in self.keys or "right" in self.keys) and self.px < 870:
            self.px += self.p_speed

        self.canvas.create_polygon(
            self.px,
            self.py - 18,
            self.px - 14,
            self.py + 12,
            self.px + 14,
            self.py + 12,
            fill="#050711",
            outline="#00f5ff",
            width=2,
        )

        if not self.dash_ready:
            self.dash_cooldown -= 1
            if self.dash_cooldown <= 0:
                self.dash_ready = True
            self.update_hud()

        for b in self.bullets[:]:
            b[0] += b[2]
            b[1] += b[3]
            self.canvas.create_oval(b[0] - 3, b[1] - 3, b[0] + 3, b[1] + 3, fill="#00f5ff", outline="")
            if b[1] < -10 or b[0] < -10 or b[0] > 910 or b[1] > 650:
                self.bullets.remove(b)

        self.spawn_enemy()
        for e in self.enemies[:]:
            e[1] += e[2]
            self.canvas.create_polygon(
                e[0],
                e[1] - 12,
                e[0] + 12,
                e[1],
                e[0],
                e[1] + 12,
                e[0] - 12,
                e[1],
                fill="#050711",
                outline=e[4],
                width=2,
            )

            if math.hypot(e[0] - self.px, e[1] - self.py) < 22:
                self.hp -= 20
                self.enemies.remove(e)
                self.update_hud()
                if self.hp <= 0:
                    self.game_over()
                    return
                continue

            for b in self.bullets[:]:
                if math.hypot(e[0] - b[0], e[1] - b[1]) < 16:
                    e[3] -= 1
                    if b in self.bullets:
                        self.bullets.remove(b)
                    if e[3] <= 0:
                        for _ in range(8):
                            self.particles.append(
                                [e[0], e[1], random.uniform(-4, 4), random.uniform(-4, 4), 10, e[4]]
                            )
                        self.score += 100
                        self.update_hud()
                        if e in self.enemies:
                            self.enemies.remove(e)
                        break

            if e[1] > 650 and e in self.enemies:
                self.enemies.remove(e)

        for p in self.particles[:]:
            p[0] += p[2]
            p[1] += p[3]
            p[4] -= 1
            self.canvas.create_rectangle(p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2, fill=p[5], outline="")
            if p[4] <= 0:
                self.particles.remove(p)

        self.after(16, self.game_loop)

    def game_over(self):
        self.is_playing = False
        self.canvas.delete("all")
        self.canvas.create_text(
            450, 260, text="CHASSIS OFFLINE", font=("Orbitron", 34, "bold"), fill="#ff2a85"
        )
        self.canvas.create_text(
            450,
            320,
            text=f"PUNTUACIÓN FINAL: {self.score}",
            font=("Rajdhani", 20, "bold"),
            fill="#00f5ff",
        )

        btn_retry = ctk.CTkButton(
            self,
            text="RECONECTAR",
            font=("Orbitron", 14, "bold"),
            fg_color="#ff2a85",
            text_color="#ffffff",
            hover_color="#d90429",
            command=self.start_game,
        )
        self.canvas.create_window(450, 410, window=btn_retry)


if __name__ == "__main__":
    app = SpaceShooterApp()
    app.mainloop()