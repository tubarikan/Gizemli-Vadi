
import tkinter as tk
import math
import random
import json
from pathlib import Path

# ==========================================
# MYSTIC VALLEY - LEGENDS
# ==========================================

W, H = 1200, 700

SAVE = Path(__file__).with_name("mystic_save.json")

WORLDS = [
    ("Büyülü Orman", "#102d35", "#39866a"),
    ("Kristal Mağarası", "#25163e", "#a77be9"),
    ("Donmuş Krallık", "#183b59", "#92dcf5"),
    ("Gökyüzü Adaları", "#34466e", "#f4c986"),
    ("Kayıp Tapınak", "#351d3c", "#e77eb1")
]

HEROES = [
    ("Luna", 0, "#a78bfa", 5, 6, 1),
    ("Aria", 500, "#63d99a", 5, 8, 1),
    ("Frost", 1200, "#79cfff", 6, 6, 2),
    ("Phoenix", 2500, "#f4a45d", 6, 7, 3),
    ("Nyx", 5000, "#cf83eb", 7, 8, 3)
]


class Game:

    # ==========================================
    # OYUN BAŞLANGICI
    # ==========================================

    def __init__(self):

        self.root = tk.Tk()
        self.root.title("Mystic Valley - Legends")
        self.root.geometry(f"{W}x{H}")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            self.root,
            width=W,
            height=H,
            highlightthickness=0
        )

        self.canvas.pack()
        self.c = self.canvas

        self.keys = set()
        self.buttons = []
        self.frame = 0
        self.level = 0
        self.state = "menu"
        self.notice = ""

        self.data = {
            "gold": 0,
            "owned": [0],
            "hero": 0,
            "unlocked": 0,
            "best": 0,
            "completed": []
        }

        self.load_save()

        self.root.bind(
            "<KeyPress>",
            self.key_down
        )

        self.root.bind(
            "<KeyRelease>",
            self.key_up
        )

        self.root.bind(
            "<FocusOut>",
            lambda e: self.keys.clear()
        )

        self.canvas.bind(
            "<Button-1>",
            self.click
        )

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close
        )

        self.loop()
        self.root.mainloop()

    # ==========================================
    # OTOMATİK KAYIT SİSTEMİ
    # ==========================================

    def load_save(self):

        try:

            old = json.loads(
                SAVE.read_text(encoding="utf-8")
            )

            self.data.update({
                k: old[k]
                for k in self.data
                if k in old
            })

        except (OSError, ValueError, TypeError):
            pass

    def save(self):

        try:

            SAVE.write_text(
                json.dumps(
                    self.data,
                    ensure_ascii=False,
                    indent=4
                ),
                encoding="utf-8"
            )

        except OSError:
            self.notice = "Kayıt oluşturulamadı."

    def close(self):

        self.save()
        self.root.destroy()

    # ==========================================
    # ARAYÜZ FONKSİYONLARI
    # ==========================================

    def text(
        self, x, y, value,
        size=18,
        color="#eef2ff",
        anchor="center"
    ):

        self.c.create_text(
            x, y,
            text=value,
            font=("Segoe UI", size, "bold"),
            fill=color,
            anchor=anchor
        )

    def rect(
        self, x, y, w, h,
        color, edge=""
    ):

        self.c.create_rectangle(
            x, y, x+w, y+h,
            fill=color,
            outline=edge,
            width=2
        )

    def button(
        self, x, y, w, h,
        label, action=None
    ):

        color = (
            "#25344e"
            if action
            else "#202536"
        )

        self.rect(
            x, y, w, h,
            color,
            "#7285a8"
        )

        self.text(
            x+w/2,
            y+h/2,
            label,
            15
        )

        self.buttons.append(
            (x, y, w, h, action)
        )

    def click(self, event):

        for x, y, w, h, action in self.buttons[:]:

            if (
                action
                and x <= event.x <= x+w
                and y <= event.y <= y+h
            ):

                action()
                break

    def page(self, state):

        self.state = state
        self.notice = ""
        self.keys.clear()

    # ==========================================
    # KLAVYE KONTROLLERİ
    # ==========================================

    def key_down(self, event):

        key = event.keysym.lower()

        first = key not in self.keys

        self.keys.add(key)

        if not first:
            return

        if key == "escape":

            if self.state == "game":
                self.page("pause")

            elif self.state == "pause":
                self.page("game")

            else:
                self.page("menu")

            return

        if self.state != "game":
            return

        if key in ("space", "w", "up"):

            if self.jumps < 2:

                self.vy = -14
                self.jumps += 1

        if key == "e":
            self.open_chest()

    def key_up(self, event):

        self.keys.discard(
            event.keysym.lower()
        )

    # ==========================================
    # ALTIN SİSTEMİ
    # ==========================================

    def gold(self, amount):

        self.data["gold"] += amount
        self.save()

    # ==========================================
    # KARAKTER SATIN ALMA
    # ==========================================

    def buy(self, index):

        if index in self.data["owned"]:

            self.data["hero"] = index

            self.notice = (
                HEROES[index][0]
                + " seçildi!"
            )

        elif self.data["gold"] >= HEROES[index][1]:

            self.data["gold"] -= HEROES[index][1]

            self.data["owned"].append(index)

            self.data["hero"] = index

            self.notice = "Yeni karakter açıldı!"

        else:

            self.notice = "Yeterli altın yok!"

        self.save()

    # ==========================================
    # SÜRPRİZ SANDIKLAR
    # ==========================================

    def open_chest(self):

        for box in self.boxes:

            if (
                not box[2]
                and abs(self.x-box[0]) < 65
                and abs(self.y-box[1]) < 85
            ):

                box[2] = True

                reward = random.choice([
                    "gold",
                    "heal",
                    "shield",
                    "speed"
                ])

                if reward == "gold":

                    self.gold(100)
                    self.notice = "+100 ALTIN"

                elif reward == "heal":

                    self.hp = min(
                        self.hero[3],
                        self.hp+2
                    )

                    self.notice = "+2 CAN"

                elif reward == "shield":

                    self.shield = 360
                    self.notice = "BÜYÜLÜ KALKAN"

                else:

                    self.boost = 360
                    self.notice = "HIZ BONUSU"

                self.message = 180

                break

    # ==========================================
    # BÖLÜM OLUŞTURMA
    # ==========================================

    def start(self, level):

        self.level = level

        self.hero = HEROES[
            self.data["hero"]
        ]

        self.length = 3600+600*level

        self.x = 90
        self.y = 580
        self.vy = 0
        self.jumps = 0
        self.face = 1

        self.hp = self.hero[3]

        self.cam = 0
        self.shield = 0
        self.boost = 0
        self.cool = 0
        self.inv = 0
        self.score = 0
        self.message = 0
        self.notice = ""

        self.shots = []
        self.orbs = []
        self.particles = []

        self.check = 90

        self.plats = []
        self.coins = []
        self.boxes = []
        self.enemies = []

        rng = random.Random(90+level)

        # Zeminler

        for x in range(0, self.length, 400):

            gap = 0

            if (
                level >= 2
                and x > 0
                and x+400 < self.length
            ):

                gap = 35+15*level

            width = min(
                400-gap,
                self.length-x
            )

            self.plats.append(
                (x, 650, width, 50)
            )

        # Yüksek platformlar

        for x in range(
            240,
            self.length-200,
            280
        ):

            heights = [
                [470, 510, 550],
                [420, 480, 540],
                [440, 500, 560],
                [390, 470, 530],
                [410, 490, 550]
            ]

            y = rng.choice(heights[level])

            self.plats.append(
                (x, y, 155, 20)
            )

            self.coins.extend([
                [x+40, y-25],
                [x+110, y-25],
                [x+30, 620]
            ])

        # Sürpriz sandıklar

        for x in range(
            700,
            self.length-400,
            850
        ):

            self.boxes.append(
                [x, 610, False]
            )

        # Canavar sayıları

        counts = [8, 12, 16, 20, 25]

        count = counts[level]

        for i in range(count):

            x = (
                400
                + i*(self.length-850)/count
            )

            self.enemies.append([
                x,
                606,
                1+level,
                1+level,
                x,
                False,
                0
            ])

        # Bölüm sonu koruyucusu

        self.enemies.append([
            self.length-280,
            570,
            5+3*level,
            5+3*level,
            self.length-280,
            True,
            0
        ])

        self.page("game")

    # ==========================================
    # CAN SİSTEMİ
    # ==========================================

    def hit(self):

        if self.inv or self.shield:
            return

        self.hp -= 1

        self.inv = 90

        if self.hp <= 0:

            self.finish(False)

    # ==========================================
    # BÖLÜM TAMAMLAMA
    # ==========================================

    def finish(self, win):

        self.data["best"] = max(
            self.score,
            self.data["best"]
        )

        if win:

            if self.level not in self.data["completed"]:

                self.data["completed"].append(
                    self.level
                )

                self.gold(
                    150+100*self.level
                )

            self.data["unlocked"] = max(
                self.data["unlocked"],
                min(4, self.level+1)
            )

        self.save()

        self.page(
            "win" if win else "lose"
        )

    # ==========================================
    # PARÇACIK EFEKTLERİ
    # ==========================================

    def burst(self, x, y, color):

        for _ in range(18):

            self.particles.append([
                x,
                y,
                random.uniform(-4, 4),
                random.uniform(-5, 2),
                30,
                color
            ])

    # ==========================================
    # OYUNCU HAREKETLERİ
    # ==========================================

    def update(self):

        level = self.level

        self.inv = max(0, self.inv-1)
        self.shield = max(0, self.shield-1)
        self.boost = max(0, self.boost-1)
        self.cool = max(0, self.cool-1)
        self.message = max(0, self.message-1)

        dx = (
            int(bool(self.keys & {"d", "right"}))
            - int(bool(self.keys & {"a", "left"}))
        )

        speed = self.hero[4]

        if self.boost:
            speed += 3

        if dx:
            self.face = dx

        self.x += dx*speed

        self.x = max(
            0,
            min(self.length-38, self.x)
        )

        old_bottom = self.y+50

        self.vy = min(
            18,
            self.vy+0.6
        )

        self.y += self.vy

        # Platform çarpışmaları

        for x, y, w, h in self.plats:

            if (
                self.x+38 > x
                and self.x < x+w
                and old_bottom <= y
                and self.y+50 >= y
                and self.vy >= 0
            ):

                self.y = y-50
                self.vy = 0
                self.jumps = 0

                if y == 650:

                    self.check = max(
                        self.check,
                        x+25
                    )

        # Boşluğa düşme

        if self.y > 800:

            self.hit()

            self.x = self.check
            self.y = 550
            self.vy = 0
            self.jumps = 0

        if self.state != "game":
            return

        # Fantastik büyü küreleri

        if (
            self.keys & {"f", "x"}
            and not self.cool
        ):

            self.shots.append([
                self.x+19,
                self.y+25,
                self.face*12,
                65
            ])

            self.cool = 18

        # Altın toplama

        for coin in self.coins[:]:

            if (
                abs(self.x+19-coin[0]) < 30
                and abs(self.y+25-coin[1]) < 35
            ):

                self.coins.remove(coin)

                self.gold(10)

                self.score += 10

                self.burst(
                    coin[0],
                    coin[1],
                    "#ffd56a"
                )

        # ==========================================
        # CANAVAR YAPAY ZEKÂSI
        # ==========================================

        for enemy in self.enemies:

            size = 80 if enemy[5] else 44

            distance = self.x-enemy[0]

            enemy_speed = 1.2+level*0.35

            if abs(distance) < 330:

                if abs(distance) > 25:

                    enemy[0] += math.copysign(
                        enemy_speed,
                        distance
                    )

            else:

                enemy[0] = (
                    enemy[4]
                    + math.sin(
                        self.frame*0.025+enemy[4]
                    )*75
                )

            # Uçan yaratıklar

            if level == 3 and not enemy[5]:

                enemy[1] = (
                    490
                    + math.sin(
                        self.frame*0.04+enemy[4]
                    )*105
                )

            # Oyuncu ile temas

            if (
                abs(
                    self.x+19-enemy[0]-size/2
                ) < (size+38)/2

                and abs(
                    self.y+25-enemy[1]-size/2
                ) < (size+50)/2
            ):

                self.hit()

            enemy[6] = max(
                0,
                enemy[6]-1
            )

            # Canavarların büyülü küreleri

            if (
                (level >= 1 or enemy[5])
                and abs(distance) < 350
                and not enemy[6]
            ):

                vx = (
                    self.x+19
                    - (enemy[0]+size/2)
                )

                vy = (
                    self.y+25
                    - (enemy[1]+size/2)
                )

                norm = max(
                    1,
                    math.hypot(vx, vy)
                )

                orb_speed = 3+level*0.5

                self.orbs.append([
                    enemy[0]+size/2,
                    enemy[1]+size/2,
                    vx/norm*orb_speed,
                    vy/norm*orb_speed,
                    120
                ])

                enemy[6] = max(
                    55,
                    130-level*12
                )

        if self.state != "game":
            return

        # ==========================================
        # BÜYÜLÜ KÜRE ETKİLEŞİMLERİ
        # ==========================================

        for shot in self.shots[:]:

            shot[0] += shot[2]
            shot[3] -= 1

            hit = False

            for enemy in self.enemies[:]:

                size = 80 if enemy[5] else 44

                if (
                    enemy[0]
                    <= shot[0]
                    <= enemy[0]+size

                    and enemy[1]
                    <= shot[1]
                    <= enemy[1]+size
                ):

                    enemy[2] -= self.hero[5]

                    hit = True

                    self.burst(
                        shot[0],
                        shot[1],
                        "#b8a4ff"
                    )

                    if enemy[2] <= 0:

                        self.enemies.remove(enemy)

                        self.gold(
                            80 if enemy[5]
                            else 20+level*5
                        )

                        self.score += (
                            200 if enemy[5]
                            else 50
                        )

                        self.burst(
                            enemy[0]+size/2,
                            enemy[1]+size/2,
                            WORLDS[level][2]
                        )

                    break

            if hit or shot[3] <= 0:

                self.shots.remove(shot)

        # Canavar küreleri

        for orb in self.orbs[:]:

            orb[0] += orb[2]
            orb[1] += orb[3]
            orb[4] -= 1

            hit = (
                abs(orb[0]-self.x-19) < 25
                and abs(orb[1]-self.y-25) < 30
            )

            if hit:
                self.hit()

            if hit or orb[4] <= 0:

                self.orbs.remove(orb)

        # Kamera takibi

        target = max(
            0,
            min(
                self.length-W,
                self.x-350
            )
        )

        self.cam += (
            target-self.cam
        )*0.15

        # Bölüm sonu

        if (
            self.state == "game"
            and self.x > self.length-125
            and not any(
                enemy[5]
                for enemy in self.enemies
            )
        ):

            self.finish(True)

    # ==========================================
    # ATMOSFER TASARIMI
    # ==========================================

    def background(self, camera=0):

        name, sky, accent = WORLDS[self.level]

        self.c.configure(bg=sky)

        # Ay

        self.c.create_oval(
            865, 55, 1045, 235,
            fill="#52647c",
            outline=""
        )

        self.c.create_oval(
            890, 80, 1020, 210,
            fill="#c6d8e5",
            outline=""
        )

        # Yıldızlar

        for i in range(65):

            x = (
                i*173-camera*0.12
            ) % W

            y = 40+i*79 % 440

            self.c.create_oval(
                x, y,
                x+2, y+2,
                fill="#c7d8e7",
                outline=""
            )

        # Uzak dağlar

        for i in range(12):

            x = (
                i*150
                - camera*0.2 % 150
            )

            h = 120+i*67 % 230

            self.c.create_polygon(
                x-120, 650,
                x, 650-h,
                x+130, 650,
                fill="#263d50",
                outline=""
            )

        # Her dünyaya özel manzara

        for i in range(18):

            x = (
                i*85
                - camera*0.4 % 85
            )

            h = 80+i*47 % 190

            if self.level == 0:

                self.rect(
                    x, 650-h,
                    10, h,
                    "#172e34"
                )

                self.c.create_polygon(
                    x-45, 650-h+65,
                    x+5, 650-h-65,
                    x+55, 650-h+65,
                    fill="#24534b",
                    outline=""
                )

            elif self.level == 1:

                self.c.create_polygon(
                    x-22, 650,
                    x, 650-h,
                    x+24, 650,
                    fill="#604c85",
                    outline=""
                )

            elif self.level == 2:

                self.c.create_polygon(
                    x-45, 650,
                    x, 650-h,
                    x+45, 650,
                    fill="#729db9",
                    outline=""
                )

            elif self.level == 3:

                self.c.create_oval(
                    x-40, 250+h,
                    x+65, 280+h,
                    fill="#8196b5",
                    outline=""
                )

            else:

                self.rect(
                    x, 650-h,
                    28, h,
                    "#65485d"
                )

        # Hareketli ışıklar

        for i in range(25):

            x = (
                i*97+self.frame*0.3
            ) % W

            y = (
                180+i*47
                + self.frame*0.15
            ) % 600

            self.c.create_oval(
                x, y,
                x+3, y+3,
                fill=accent,
                outline=""
            )

    # ==========================================
    # KARAKTER ÇİZİMİ
    # ==========================================

    def avatar(self, x, y, color, scale=1):

        s = scale

        # Pelerin

        self.c.create_polygon(
            x+18*s, y+16*s,
            x-10*s, y+48*s,
            x+35*s, y+48*s,
            fill=color,
            outline=""
        )

        # Gövde

        self.rect(
            x+7*s,
            y+20*s,
            24*s,
            27*s,
            color
        )

        # Baş

        self.c.create_oval(
            x+5*s, y,
            x+33*s, y+28*s,
            fill="#f1d4b8",
            outline=color,
            width=3
        )

        # Saç

        self.c.create_arc(
            x+3*s,
            y-4*s,
            x+35*s,
            y+27*s,
            start=0,
            extent=180,
            fill=color,
            outline=""
        )

        # Gözler

        self.c.create_oval(
            x+13*s,
            y+12*s,
            x+17*s,
            y+16*s,
            fill="#242039"
        )

        self.c.create_oval(
            x+23*s,
            y+12*s,
            x+27*s,
            y+16*s,
            fill="#242039"
        )

        # Büyülü taş

        self.c.create_oval(
            x+14*s,
            y+27*s,
            x+24*s,
            y+37*s,
            fill="#caffff",
            outline="#ffffff"
        )

        # Ayakkabılar

        self.rect(
            x+5*s,
            y+44*s,
            12*s,
            6*s,
            "#242039"
        )

        self.rect(
            x+22*s,
            y+44*s,
            12*s,
            6*s,
            "#242039"
        )

    # ==========================================
    # CANAVAR TASARIMLARI
    # ==========================================

    def draw_enemy(self, enemy):

        x = enemy[0]-self.cam
        y = enemy[1]

        size = 80 if enemy[5] else 44

        accent = WORLDS[self.level][2]

        if not -100 < x < W+100:
            return

        # Orman yaratığı

        if self.level == 0:

            self.c.create_oval(
                x, y,
                x+size, y+size,
                fill="#79ba64",
                outline="#c6ef9d",
                width=2
            )

            for i in range(3):

                self.c.create_polygon(
                    x+i*size/3, y+10,
                    x+i*size/3+size/6, y-10,
                    x+(i+1)*size/3, y+10,
                    fill="#a8df72",
                    outline=""
                )

        # Kristal yaratığı

        elif self.level == 1:

            self.c.create_polygon(
                x+size/2, y-8,
                x+size, y+size/2,
                x+size*0.8, y+size,
                x+size*0.2, y+size,
                x, y+size/2,
                fill=accent,
                outline="#e5e4ff",
                width=2
            )

        # Buz yaratığı

        elif self.level == 2:

            self.rect(
                x, y,
                size, size,
                "#7ccbe8",
                "#e5faff"
            )

            self.c.create_polygon(
                x, y+8,
                x+size/2, y-12,
                x+size, y+8,
                fill="#c6f7ff",
                outline=""
            )

        # Uçan yaratık

        elif self.level == 3:

            flap = math.sin(
                self.frame*0.2
            )*15

            self.c.create_polygon(
                x, y+15,
                x-24, y+flap,
                x, y+size,
                fill=accent
            )

            self.c.create_polygon(
                x+size, y+15,
                x+size+24, y+flap,
                x+size, y+size,
                fill=accent
            )

            self.c.create_oval(
                x, y,
                x+size, y+size,
                fill="#e2a05b",
                outline="#ffe5ad"
            )

        # Gölge yaratığı

        else:

            self.c.create_polygon(
                x+size/2, y-12,
                x+size, y+size/2,
                x+size, y+size,
                x+size*0.6, y+size-10,
                x+size*0.3, y+size,
                x, y+size-10,
                x, y+size/2,
                fill="#bd5da8",
                outline="#f6c3ed",
                width=2
            )

        # Canavar gözleri

        for eye in (0.28, 0.65):

            self.c.create_oval(
                x+size*eye,
                y+size*0.35,
                x+size*eye+7,
                y+size*0.35+7,
                fill="#fff5c4",
                outline=""
            )

        # Canavar can göstergesi

        self.rect(
            x, y-15,
            size, 5,
            "#3a2948"
        )

        self.rect(
            x, y-15,
            size*enemy[2]/enemy[3],
            5,
            "#7ce2ad"
        )

        if enemy[5]:

            self.text(
                x+size/2,
                y-30,
                "KORUYUCU",
                11,
                "#ffda83"
            )

    # ==========================================
    # OYUN EKRANI
    # ==========================================

    def draw_game(self):

        self.background(self.cam)

        accent = WORLDS[self.level][2]

        # Platformlar

        for x, y, w, h in self.plats:

            x -= self.cam

            if -w < x < W:

                self.rect(
                    x, y, w, h,
                    "#273d50"
                )

                self.rect(
                    x, y, w, 6,
                    accent
                )

                for i in range(
                    15, int(w), 35
                ):

                    self.c.create_line(
                        x+i, y+12,
                        x+i-8, y+h-4,
                        fill="#17283c",
                        width=2
                    )

        # Altınlar

        for x, y in self.coins:

            x -= self.cam

            if -20 < x < W+20:

                bob = math.sin(
                    self.frame*0.06+x
                )*4

                self.c.create_oval(
                    x-8, y-10+bob,
                    x+8, y+10+bob,
                    fill="#f6c85f",
                    outline="#fff0ae",
                    width=2
                )

                self.text(
                    x, y+bob,
                    "$", 9,
                    "#946125"
                )

        # Sürpriz sandıklar

        for x, y, opened in self.boxes:

            x -= self.cam

            if -50 < x < W:

                color = (
                    "#514333"
                    if opened
                    else "#b77b3e"
                )

                self.rect(
                    x, y,
                    44, 35,
                    color,
                    "#f8d278"
                )

                self.rect(
                    x, y+10,
                    44, 5,
                    "#e7b760"
                )

                self.text(
                    x+22, y+22,
                    "✓" if opened else "?",
                    19
                )

                if not opened:

                    self.text(
                        x+22,
                        y-15,
                        "E",
                        12
                    )

        # Canavarlar

        for enemy in self.enemies:

            self.draw_enemy(enemy)

        # Büyülü küreler

        for shot in self.shots+self.orbs:

            x = shot[0]-self.cam
            y = shot[1]

            color = (
                "#a9faff"
                if len(shot) == 4
                else "#f5a0d0"
            )

            self.c.create_oval(
                x-12, y-12,
                x+12, y+12,
                outline=color,
                width=2
            )

            self.c.create_oval(
                x-7, y-7,
                x+7, y+7,
                fill=color,
                outline="#ffffff"
            )

        # Oyuncu

        x = self.x-self.cam

        if (
            not self.inv
            or self.frame % 10 < 5
        ):

            self.avatar(
                x,
                self.y,
                self.hero[2]
            )

        # Koruyucu kalkan

        if self.shield:

            self.c.create_oval(
                x-10,
                self.y-10,
                x+48,
                self.y+60,
                outline="#9affef",
                width=3
            )

        # Bölüm sonu portalı

        x = (
            self.length-90-self.cam
        )

        locked = any(
            enemy[5]
            for enemy in self.enemies
        )

        portal_color = (
            "#a77eab"
            if locked
            else "#9dffd6"
        )

        self.c.create_oval(
            x-35, 490,
            x+35, 650,
            fill="#172238",
            outline=portal_color,
            width=5
        )

        for i in range(3):

            radius = (
                15+i*8
                + math.sin(self.frame*0.05)*3
            )

            self.c.create_oval(
                x-radius,
                570-radius,
                x+radius,
                570+radius,
                outline=portal_color
            )

        self.text(
            x, 470,
            "KİLİTLİ" if locked else "ÇIKIŞ",
            12,
            portal_color
        )

        # Parçacık animasyonları

        for particle in self.particles[:]:

            if self.state == "game":

                particle[0] += particle[2]
                particle[1] += particle[3]
                particle[3] += 0.1
                particle[4] -= 1

            px = particle[0]-self.cam
            py = particle[1]

            self.c.create_oval(
                px-2, py-2,
                px+2, py+2,
                fill=particle[5],
                outline=""
            )

            if particle[4] <= 0:

                self.particles.remove(
                    particle
                )

        self.draw_hud()

    # ==========================================
    # OYUN İÇİ KULLANICI ARAYÜZÜ
    # ==========================================

    def draw_hud(self):

        accent = WORLDS[self.level][2]

        self.rect(
            15, 15,
            1170, 100,
            "#101b30",
            "#51627e"
        )

        self.text(
            35, 38,
            WORLDS[self.level][0],
            20,
            accent,
            "w"
        )

        self.text(
            35, 76,
            f"Bölüm {self.level+1}/5"
            f"  |  Puan {self.score}",
            14,
            anchor="w"
        )

        self.text(
            420, 35,
            f"CAN {self.hp}/{self.hero[3]}",
            16
        )

        for i in range(self.hero[3]):

            self.rect(
                335+i*24,
                52,
                19, 12,
                "#f47b9d"
                if i < self.hp
                else "#394155"
            )

        self.text(
            420, 88,
            f"ALTIN: {self.data['gold']}",
            15,
            "#f6c85f"
        )

        self.text(
            710, 38,
            f"Canavar: {len(self.enemies)}",
            17
        )

        self.text(
            710, 76,
            "F: Büyü  |  E: Sandık",
            13
        )

        self.button(
            990, 36,
            170, 50,
            "DURAKLAT",
            lambda: self.page("pause")
        )

        # İlerleme çubuğu

        self.rect(
            20, 125,
            1160, 7,
            "#29394e"
        )

        self.rect(
            20, 125,
            1160*self.x/self.length,
            7,
            accent
        )

        if self.message:

            self.text(
                600, 165,
                self.notice,
                19,
                "#ffdf91"
            )

        if self.shield:

            self.text(
                150, 165,
                "KALKAN AKTİF",
                12,
                "#9affef"
            )

        if self.boost:

            self.text(
                1050, 165,
                "HIZ BONUSU",
                12,
                "#ffd56a"
            )

    # ==========================================
    # ANA MENÜ
    # ==========================================

    def draw_menu(self):

        self.background()

        self.text(
            600, 85,
            "MYSTIC VALLEY",
            44
        )

        self.text(
            600, 145,
            "GİZEMLİ VADİ - LEGENDS",
            18,
            "#b8d8e9"
        )

        self.text(
            1050, 35,
            f"Altın: {self.data['gold']}",
            18,
            "#ffda83"
        )

        if self.state == "menu":

            items = [
                (
                    "MACERAYA BAŞLA",
                    lambda: self.start(0)
                ),
                (
                    "BÖLÜMLER",
                    lambda: self.page("levels")
                ),
                (
                    "KARAKTERLER / MAĞAZA",
                    lambda: self.page("shop")
                ),
                (
                    "BAŞARIMLAR",
                    lambda: self.page("achievements")
                ),
                (
                    "NASIL OYNANIR?",
                    lambda: self.page("help")
                ),
                (
                    "ÇIKIŞ",
                    self.close
                )
            ]

            for i, (label, action) in enumerate(items):

                self.button(
                    410,
                    200+i*65,
                    380,
                    52,
                    label,
                    action
                )

        elif self.state == "shop":

            self.draw_shop()

        elif self.state == "levels":

            self.draw_levels()

        elif self.state == "achievements":

            self.draw_achievements()

        elif self.state == "help":

            self.draw_help()

    # ==========================================
    # KARAKTER MAĞAZASI
    # ==========================================

    def draw_shop(self):

        for i in range(5):

            x = 35+i*230

            name, price, color, hp, speed, power = HEROES[i]

            self.rect(
                x, 205,
                210, 330,
                "#18263e",
                color
            )

            self.avatar(
                x+67,
                225,
                color,
                2
            )

            self.text(
                x+105, 350,
                name,
                22,
                color
            )

            self.text(
                x+105, 390,
                f"Can: {hp}  Hız: {speed}",
                14
            )

            self.text(
                x+105, 420,
                f"Büyü gücü: {power}",
                14
            )

            if self.data["hero"] == i:

                label = "SEÇİLİ"

            elif i in self.data["owned"]:

                label = "SEÇ"

            else:

                label = f"{price} ALTIN"

            self.button(
                x+12, 465,
                186, 48,
                label,
                lambda i=i: self.buy(i)
            )

        self.text(
            600, 560,
            self.notice,
            17,
            "#ffda83"
        )

        self.button(
            450, 605,
            300, 48,
            "ANA MENÜ",
            lambda: self.page("menu")
        )

    # ==========================================
    # BÖLÜM SEÇME EKRANI
    # ==========================================

    def draw_levels(self):

        counts = [8, 12, 16, 20, 25]

        for i in range(5):

            x = 35+i*230

            name, sky, color = WORLDS[i]

            self.rect(
                x, 205,
                210, 330,
                sky,
                color
            )

            self.text(
                x+105, 255,
                str(i+1),
                42,
                color
            )

            self.text(
                x+105, 320,
                name,
                15
            )

            self.text(
                x+105, 360,
                f"Zorluk: {i+1}/5",
                14
            )

            self.text(
                x+105, 395,
                f"Canavar: {counts[i]}",
                13
            )

            self.text(
                x+105, 425,
                f"Harita: {3600+600*i} px",
                12
            )

            unlocked = (
                i <= self.data["unlocked"]
            )

            self.button(
                x+12, 465,
                186, 48,
                "OYNA" if unlocked else "KİLİTLİ",
                (lambda i=i: self.start(i))
                if unlocked else None
            )

        self.button(
            450, 605,
            300, 48,
            "ANA MENÜ",
            lambda: self.page("menu")
        )

    # ==========================================
    # BAŞARIMLAR
    # ==========================================

    def draw_achievements(self):

        lines = [
            (
                "Tamamlanan dünyalar: "
                f"{len(self.data['completed'])}/5"
            ),
            (
                "Açılan karakterler: "
                f"{len(self.data['owned'])}/5"
            ),
            (
                "En yüksek puan: "
                f"{self.data['best']}"
            ),
            (
                "Toplam altın: "
                f"{self.data['gold']}"
            )
        ]

        for i, line in enumerate(lines):

            self.rect(
                350,
                210+i*80,
                500,
                60,
                "#18263e",
                "#66799c"
            )

            self.text(
                600,
                240+i*80,
                line,
                19,
                "#ffda83"
            )

        self.button(
            450, 590,
            300, 50,
            "ANA MENÜ",
            lambda: self.page("menu")
        )

    # ==========================================
    # OYUN KONTROLLERİ
    # ==========================================

    def draw_help(self):

        lines = [
            "A / D veya yön tuşları: Hareket",
            "SPACE: Zıplama ve çift zıplama",
            "F / X: Büyülü enerji küresi",
            "E: Yakındaki sandığı aç",
            "Altın topla ve yeni karakterler aç.",
            "Koruyucuyu geç ve çıkışa ulaş.",
            "ESC: Duraklat / geri dön"
        ]

        for i, line in enumerate(lines):

            self.text(
                600,
                210+i*48,
                line,
                19
            )

        self.button(
            450, 590,
            300, 50,
            "ANA MENÜ",
            lambda: self.page("menu")
        )

    # ==========================================
    # DURAKLATMA MENÜSÜ
    # ==========================================

    def draw_pause(self):

        self.draw_game()

        self.buttons = []

        self.rect(
            350, 200,
            500, 340,
            "#101b30",
            "#a78bfa"
        )

        self.text(
            600, 250,
            "OYUN DURAKLATILDI",
            28
        )

        self.button(
            420, 300,
            360, 55,
            "DEVAM ET",
            lambda: self.page("game")
        )

        self.button(
            420, 370,
            360, 55,
            "YENİDEN BAŞLAT",
            lambda: self.start(self.level)
        )

        self.button(
            420, 440,
            360, 55,
            "ANA MENÜ",
            lambda: self.page("menu")
        )

    # ==========================================
    # KAZANMA VE KAYBETME EKRANI
    # ==========================================

    def draw_result(self):

        self.background()

        if self.state == "win":

            if self.level == 4:

                title = "VADİNİN EFSANESİ!"

            else:

                title = "BÖLÜM TAMAMLANDI!"

        else:

            title = "TEKRAR DENE"

        self.text(
            600, 200,
            title,
            35,
            "#ffda83"
        )

        self.text(
            600, 280,
            f"Puan: {self.score}"
            f"  |  Altın: {self.data['gold']}",
            22
        )

        if (
            self.state == "win"
            and self.level < 4
        ):

            self.button(
                410, 350,
                380, 55,
                "SONRAKİ BÖLÜM",
                lambda: self.start(self.level+1)
            )

        else:

            self.button(
                410, 350,
                380, 55,
                "YENİDEN OYNA",
                lambda: self.start(self.level)
            )

        self.button(
            410, 430,
            380, 55,
            "KARAKTER MAĞAZASI",
            lambda: self.page("shop")
        )

        self.button(
            410, 510,
            380, 55,
            "ANA MENÜ",
            lambda: self.page("menu")
        )

    # ==========================================
    # ANA OYUN DÖNGÜSÜ
    # ==========================================

    def loop(self):

        self.frame += 1

        self.c.delete("all")

        self.buttons = []

        if self.state == "game":

            self.update()

            self.draw_game()

        elif self.state == "pause":

            self.draw_pause()

        elif self.state in ("win", "lose"):

            self.draw_result()

        else:

            self.draw_menu()

        self.root.after(
            16,
            self.loop
        )


# ==========================================
# OYUNU BAŞLAT
# ==========================================

if __name__ == "__main__":

    Game()
