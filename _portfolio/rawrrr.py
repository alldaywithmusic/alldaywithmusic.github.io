import math
import random
import sys
import pygame

# ตั้งค่าพื้นฐานของหน้าจอและแผนที่
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

MAP_WIDTH = 4000
MAP_HEIGHT = 4000
HALF_W = MAP_WIDTH // 2
HALF_H = MAP_HEIGHT // 2

# ข้อมูลสายพันธุ์และวิวัฒนาการทั้ง 6 เลเวล
SPECIES_DATA = {
    1: {
        "name": "Compsognathus",
        "thai_desc": "กินเฟิร์นและผลเบอร์รี",
        "diet": "herbivore",
        "edible_food": ["fern", "berry"],
        "max_prey_level": 0,
        "radius": 16,
        "speed": 215,
        "water_mult": 0.65,
        "max_hp": 100,
        "attack": 15,
        "exp_needed": 100,
        "color": (118, 194, 88),
        "accent": (72, 135, 52),
    },
    2: {
        "name": "Triceratops",
        "thai_desc": "กินพืชขนาดใหญ่และพุ่มไม้",
        "diet": "herbivore",
        "edible_food": ["fern", "berry", "bush", "large_plant"],
        "max_prey_level": 0,
        "radius": 26,
        "speed": 235,
        "water_mult": 0.65,
        "max_hp": 190,
        "attack": 32,
        "exp_needed": 220,
        "color": (92, 158, 114),
        "accent": (56, 108, 76),
    },
    3: {
        "name": "Velociraptor",
        "thai_desc": "ล่าสัตว์เล็กและไดโนเสาร์เลเวล 1-2",
        "diet": "carnivore",
        "edible_food": ["critter", "meat"],
        "max_prey_level": 2,
        "radius": 31,
        "speed": 270,
        "water_mult": 0.70,
        "max_hp": 280,
        "attack": 55,
        "exp_needed": 380,
        "color": (214, 126, 62),
        "accent": (156, 78, 32),
    },
    4: {
        "name": "Allosaurus",
        "thai_desc": "ล่าสัตว์กินพืชกลางและกินเนื้อเล็ก",
        "diet": "carnivore",
        "edible_food": ["critter", "meat"],
        "max_prey_level": 3,
        "radius": 40,
        "speed": 290,
        "water_mult": 0.70,
        "max_hp": 410,
        "attack": 85,
        "exp_needed": 580,
        "color": (196, 76, 64),
        "accent": (132, 42, 36),
    },
    5: {
        "name": "Tyrannosaurus Rex",
        "thai_desc": "ล่าไดโนเสาร์ทุกชนิดในฉาก",
        "diet": "carnivore",
        "edible_food": ["critter", "meat"],
        "max_prey_level": 5,
        "radius": 50,
        "speed": 310,
        "water_mult": 0.72,
        "max_hp": 580,
        "attack": 135,
        "exp_needed": 850,
        "color": (148, 52, 58),
        "accent": (92, 28, 34),
    },
    6: {
        "name": "Spinosaurus",
        "thai_desc": "ร่างสูงสุด เร็วทั้งในน้ำและบนบก",
        "diet": "apex",
        "edible_food": ["critter", "meat"],
        "max_prey_level": 6,
        "radius": 58,
        "speed": 335,
        "water_mult": 1.25,
        "max_hp": 800,
        "attack": 190,
        "exp_needed": 1200,
        "color": (62, 128, 152),
        "accent": (224, 118, 54),
    },
}

# ข้อมูลไบโอมทั้ง 4 โซน
BIOME_INFO = {
    "grassland": {
        "name": "ทุ่งหญ้า (Grassland)",
        "color": (92, 168, 74),
        "rec_level": "เหมาะสำหรับเลเวล 1-2",
    },
    "rainforest": {
        "name": "ป่าดิบชื้น (Rainforest)",
        "color": (38, 96, 48),
        "rec_level": "เหมาะสำหรับเลเวล 3",
    },
    "desert": {
        "name": "ทะเลทราย (Desert)",
        "color": (218, 190, 116),
        "rec_level": "เหมาะสำหรับเลเวล 4",
    },
    "volcano_swamp": {
        "name": "ภูเขาไฟและหนองน้ำ (Volcano & Swamp)",
        "color": (66, 64, 72),
        "rec_level": "เหมาะสำหรับเลเวล 5-6",
    },
}


def get_thai_font(size, bold=False):
    """ค้นหาฟอนต์ในระบบที่รองรับภาษาไทย"""
    candidates = [
        "tahoma",
        "leelawadeeui",
        "sukhumvitset",
        "thonburi",
        "angsanaupc",
        "notosansthai",
        "garuda",
        "waree",
        "loma",
        "freesans",
        "arialunicode",
    ]
    for name in candidates:
        matched = pygame.font.match_font(name, bold=bold)
        if matched:
            return pygame.font.Font(matched, size)
    return pygame.font.SysFont("sans", size, bold=bold)


def get_biome_at(x, y):
    """คืนค่าชื่อรหัสไบโอมตามพิกัดบนแผนที่"""
    if x < HALF_W and y < HALF_H:
        return "grassland"
    if x >= HALF_W and y < HALF_H:
        return "rainforest"
    if x < HALF_W and y >= HALF_H:
        return "desert"
    return "volcano_swamp"


def draw_dinosaur_shape(surface, x, y, angle, radius, level, color, accent, anim_time, moving=True, bite_timer=0.0):
    """วาดไดโนเสาร์แต่ละสายพันธุ์ด้วยรูปทรงเรขาคณิตจากมุมมองด้านบน"""
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)

    def to_world(lx, ly):
        return (x + lx * cos_a - ly * sin_a, y + lx * sin_a + ly * cos_a)

    wag = math.sin(anim_time * (10.0 if moving else 3.0)) * (0.28 if moving else 0.08)
    leg_swing = math.sin(anim_time * 12.0) * (radius * 0.25 if moving else 0.0)

    # เงาใต้ตัวไดโนเสาร์
    shadow_pos = to_world(-radius * 0.1, radius * 0.15)
    pygame.draw.circle(surface, (20, 25, 20), (int(shadow_pos[0]), int(shadow_pos[1])), int(radius * 0.92))

    # วาดขา (4 ขาสำหรับ Triceratops และ Spinosaurus, 2 ขาหลังสำหรับสายพันธุ์อื่น)
    leg_color = (max(0, accent[0] - 15), max(0, accent[1] - 15), max(0, accent[2] - 15))
    if level in (2, 6):
        leg_offsets = [
            (radius * 0.35 + leg_swing, -radius * 0.72),
            (radius * 0.35 - leg_swing, radius * 0.72),
            (-radius * 0.35 - leg_swing, -radius * 0.75),
            (-radius * 0.35 + leg_swing, radius * 0.75),
        ]
    else:
        leg_offsets = [
            (-radius * 0.1 + leg_swing, -radius * 0.78),
            (-radius * 0.1 - leg_swing, radius * 0.78),
        ]

    for lx, ly in leg_offsets:
        wx, wy = to_world(lx, ly)
        pygame.draw.circle(surface, leg_color, (int(wx), int(wy)), max(3, int(radius * 0.24)))

    # วาดหางแบบข้อต่อขยับได้
    tail_length = radius * (1.8 if level in (1, 3, 6) else 1.45)
    tail_segments = 5
    prev_left = to_world(-radius * 0.5, -radius * 0.35)
    prev_right = to_world(-radius * 0.5, radius * 0.35)
    for i in range(1, tail_segments + 1):
        t = i / tail_segments
        tx = -radius * 0.5 - tail_length * t
        ty = math.sin(wag * 2.5 - t * 2.2) * (radius * 0.45 * t)
        half_thick = radius * 0.35 * (1.0 - t * 0.85)
        cur_left = to_world(tx, ty - half_thick)
        cur_right = to_world(tx, ty + half_thick)
        poly = [prev_left, cur_left, cur_right, prev_right]
        pygame.draw.polygon(surface, color, poly)
        prev_left, prev_right = cur_left, cur_right

    # วาดลำตัวหลัก
    body_pts = []
    num_pts = 16
    for i in range(num_pts):
        theta = (2 * math.pi * i) / num_pts
        rx = math.cos(theta) * radius * 0.95
        ry = math.sin(theta) * radius * (0.68 if level == 2 else 0.58)
        body_pts.append(to_world(rx, ry))
    pygame.draw.polygon(surface, color, body_pts)

    # ลวดลายบนหลังตามสายพันธุ์
    if level in (3, 4, 5):
        for s in (-0.35, 0.0, 0.35):
            p1 = to_world(radius * s, -radius * 0.38)
            p2 = to_world(radius * s, radius * 0.38)
            pygame.draw.line(surface, accent, p1, p2, max(2, int(radius * 0.1)))

    # ครีบหลังขนาดใหญ่เฉพาะ Spinosaurus (เลเวล 6)
    if level == 6:
        sail_pts = [
            to_world(-radius * 0.75, 0),
            to_world(-radius * 0.35, -radius * 0.22),
            to_world(0.0, -radius * 0.26),
            to_world(radius * 0.45, -radius * 0.18),
            to_world(radius * 0.55, 0),
            to_world(radius * 0.45, radius * 0.18),
            to_world(0.0, radius * 0.26),
            to_world(-radius * 0.35, radius * 0.22),
        ]
        pygame.draw.polygon(surface, accent, sail_pts)
        pygame.draw.line(surface, (255, 210, 130), to_world(-radius * 0.7, 0), to_world(radius * 0.5, 0), 3)

    # วาดส่วนหัวและรายละเอียดเฉพาะสายพันธุ์
    head_offset = radius * 0.85
    if level == 2:
        # แผงคอและเขา 3 เขาของ Triceratops
        frill = [
            to_world(radius * 0.45, -radius * 0.75),
            to_world(radius * 0.75, -radius * 0.85),
            to_world(radius * 0.95, 0),
            to_world(radius * 0.75, radius * 0.85),
            to_world(radius * 0.45, radius * 0.75),
        ]
        pygame.draw.polygon(surface, accent, frill)
        head_poly = [
            to_world(radius * 0.65, -radius * 0.42),
            to_world(radius * 1.32, -radius * 0.22),
            to_world(radius * 1.32, radius * 0.22),
            to_world(radius * 0.65, radius * 0.42),
        ]
        pygame.draw.polygon(surface, color, head_poly)
        # เขา 3 เขา
        horn_color = (245, 242, 225)
        pygame.draw.polygon(
            surface,
            horn_color,
            [to_world(radius * 0.85, -radius * 0.28), to_world(radius * 1.58, -radius * 0.38), to_world(radius * 0.95, -radius * 0.14)],
        )
        pygame.draw.polygon(
            surface,
            horn_color,
            [to_world(radius * 0.85, radius * 0.28), to_world(radius * 1.58, radius * 0.38), to_world(radius * 0.95, radius * 0.14)],
        )
        pygame.draw.polygon(
            surface,
            horn_color,
            [to_world(radius * 1.25, -radius * 0.08), to_world(radius * 1.48, 0), to_world(radius * 1.25, radius * 0.08)],
        )
    elif level == 6:
        # ปากเรียวยาวคล้ายจระเข้ของ Spinosaurus
        snout = [
            to_world(radius * 0.65, -radius * 0.38),
            to_world(radius * 1.65, -radius * 0.16),
            to_world(radius * 1.75, 0),
            to_world(radius * 1.65, radius * 0.16),
            to_world(radius * 0.65, radius * 0.38),
        ]
        pygame.draw.polygon(surface, color, snout)
    else:
        # หัวของสายพันธุ์กินเนื้อและ Compsognathus
        jaw_open = 0.12 if bite_timer > 0 else 0.0
        head_poly = [
            to_world(head_offset - radius * 0.25, -radius * 0.42),
            to_world(head_offset + radius * 0.58, -radius * (0.20 + jaw_open)),
            to_world(head_offset + radius * 0.65, 0),
            to_world(head_offset + radius * 0.58, radius * (0.20 + jaw_open)),
            to_world(head_offset - radius * 0.25, radius * 0.42),
        ]
        pygame.draw.polygon(surface, color, head_poly)

    # ดวงตา
    eye_color = (255, 230, 80) if level >= 3 else (20, 20, 20)
    eye_l = to_world(radius * 0.92, -radius * 0.24)
    eye_r = to_world(radius * 0.92, radius * 0.24)
    eye_r_size = max(2, int(radius * 0.11))
    pygame.draw.circle(surface, eye_color, (int(eye_l[0]), int(eye_l[1])), eye_r_size)
    pygame.draw.circle(surface, eye_color, (int(eye_r[0]), int(eye_r[1])), eye_r_size)

    # เอฟเฟกต์วงคลื่นการกัดเมื่อโจมตี
    if bite_timer > 0:
        bite_pos = to_world(radius * 1.35, 0)
        pygame.draw.circle(surface, (255, 240, 180), (int(bite_pos[0]), int(bite_pos[1])), int(radius * 0.55), 2)


class Food:
    """คลาสอาหาร ครอบคลุมพืช 4 ชนิด สัตว์ขนาดเล็ก และชิ้นเนื้อ"""

    def __init__(self, x, y, food_type):
        self.x = x
        self.y = y
        self.food_type = food_type
        self.anim_offset = random.uniform(0, math.pi * 2)
        self.angle = random.uniform(0, math.pi * 2)
        self.move_timer = random.uniform(1.0, 3.0)

        if food_type == "fern":
            self.radius = 12
            self.exp_value = 22
            self.hp_restore = 8
        elif food_type == "berry":
            self.radius = 13
            self.exp_value = 28
            self.hp_restore = 12
        elif food_type == "bush":
            self.radius = 20
            self.exp_value = 48
            self.hp_restore = 18
        elif food_type == "large_plant":
            self.radius = 24
            self.exp_value = 65
            self.hp_restore = 24
        elif food_type == "critter":
            self.radius = 13
            self.exp_value = 55
            self.hp_restore = 22
        else:  # meat
            self.radius = 15
            self.exp_value = 60
            self.hp_restore = 28

    def update(self, dt):
        """อัปเดตการเคลื่อนที่สำหรับสัตว์ขนาดเล็ก (critter)"""
        if self.food_type != "critter":
            return
        self.move_timer -= dt
        if self.move_timer <= 0:
            self.angle += random.uniform(-1.8, 1.8)
            self.move_timer = random.uniform(1.0, 2.8)

        speed = 75.0
        self.x += math.cos(self.angle) * speed * dt
        self.y += math.sin(self.angle) * speed * dt
        self.x = max(40, min(MAP_WIDTH - 40, self.x))
        self.y = max(40, min(MAP_HEIGHT - 40, self.y))

    def draw(self, surface, cam_x, cam_y, current_time):
        """วาดอาหารด้วยรูปทรงเรขาคณิต"""
        sx = self.x - cam_x
        sy = self.y - cam_y
        if sx < -60 or sx > SCREEN_WIDTH + 60 or sy < -60 or sy > SCREEN_HEIGHT + 60:
            return

        sway = math.sin(current_time * 2.5 + self.anim_offset) * 2.0

        if self.food_type == "fern":
            # วาดใบเฟิร์นแฉกสีเขียวสด
            for i in range(6):
                ang = (math.pi * 2 * i) / 6 + self.anim_offset
                tip_x = sx + math.cos(ang) * (self.radius + 3) + sway
                tip_y = sy + math.sin(ang) * (self.radius + 3)
                side1 = (sx + math.cos(ang - 0.35) * 5, sy + math.sin(ang - 0.35) * 5)
                side2 = (sx + math.cos(ang + 0.35) * 5, sy + math.sin(ang + 0.35) * 5)
                pygame.draw.polygon(surface, (68, 195, 76), [(sx, sy), side1, (tip_x, tip_y), side2])
            pygame.draw.circle(surface, (42, 130, 50), (int(sx), int(sy)), 4)

        elif self.food_type == "berry":
            # วาดพุ่มใบเล็กพร้อมผลเบอร์รีสีแดงและม่วง
            pygame.draw.circle(surface, (46, 138, 56), (int(sx), int(sy)), self.radius)
            berries = [(-5, -4), (5, -3), (0, 5), (-4, 4), (4, 3)]
            for bx, by in berries:
                pygame.draw.circle(surface, (230, 48, 72), (int(sx + bx + sway * 0.5), int(sy + by)), 4)

        elif self.food_type == "bush":
            # วาดพุ่มไม้ขนาดกลางหลายชั้น
            offsets = [(-7, -5, 13), (7, -4, 13), (0, 6, 14), (0, -2, 15)]
            for ox, oy, r in offsets:
                pygame.draw.circle(surface, (36, 118, 48), (int(sx + ox), int(sy + oy)), r)
            pygame.draw.circle(surface, (74, 168, 76), (int(sx + sway), int(sy - 2)), 11)

        elif self.food_type == "large_plant":
            # วาดพืชดึกดำบรรพ์ขนาดใหญ่ใบแฉกยาว
            for i in range(8):
                ang = (math.pi * 2 * i) / 8 + self.anim_offset * 0.5
                tip = (sx + math.cos(ang) * (self.radius + 6) + sway, sy + math.sin(ang) * (self.radius + 6))
                left = (sx + math.cos(ang - 0.28) * 9, sy + math.sin(ang - 0.28) * 9)
                right = (sx + math.cos(ang + 0.28) * 9, sy + math.sin(ang + 0.28) * 9)
                pygame.draw.polygon(surface, (28, 145, 72), [(sx, sy), left, tip, right])
            pygame.draw.circle(surface, (165, 128, 52), (int(sx), int(sy)), 7)

        elif self.food_type == "critter":
            # วาดสัตว์เลื้อยคลานขนาดเล็กมีหางและขา
            cos_a = math.cos(self.angle)
            sin_a = math.sin(self.angle)
            tail = (sx - cos_a * 16, sy - sin_a * 16)
            head = (sx + cos_a * 11, sy + sin_a * 11)
            pygame.draw.line(surface, (168, 132, 92), (sx, sy), tail, 3)
            pygame.draw.circle(surface, (194, 156, 108), (int(sx), int(sy)), 7)
            pygame.draw.circle(surface, (176, 138, 92), (int(head[0]), int(head[1])), 5)

        else:
            # วาดชิ้นเนื้อสำหรับสายพันธุ์กินเนื้อ
            pygame.draw.circle(surface, (212, 62, 62), (int(sx), int(sy)), self.radius)
            pygame.draw.circle(surface, (245, 165, 165), (int(sx - 3), int(sy - 3)), 5)
            pygame.draw.rect(surface, (245, 240, 225), (int(sx + 5), int(sy - 3), 8, 5))


class Player:
    """คลาสผู้เล่น จัดการการเคลื่อนที่ การกินอาหาร การเติบโต และวิวัฒนาการ"""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0
        self.level = 1
        self.exp = 0
        self.score = 0
        self.kills = 0
        self.anim_time = 0.0
        self.bite_timer = 0.0
        self.attack_cooldown = 0.0
        self.invuln_timer = 0.0
        self.evolve_flash = 0.0
        self.in_water = False
        self.apply_species_stats(reset_hp=True)

    def apply_species_stats(self, reset_hp=True):
        """อัปเดตค่าสถานะตามสายพันธุ์ของเลเวลปัจจุบัน"""
        data = SPECIES_DATA[self.level]
        self.species_name = data["name"]
        self.diet = data["diet"]
        self.edible_food = data["edible_food"]
        self.max_prey_level = data["max_prey_level"]
        self.base_radius = data["radius"]
        self.radius = float(self.base_radius)
        self.speed = data["speed"]
        self.water_mult = data["water_mult"]
        self.max_hp = data["max_hp"]
        self.attack = data["attack"]
        self.exp_needed = data["exp_needed"]
        self.color = data["color"]
        self.accent = data["accent"]
        if reset_hp:
            self.hp = float(self.max_hp)

    def update(self, dt, keys, water_pools):
        """รับคำสั่งควบคุม WASD หรือปุ่มลูกศร และอัปเดตสถานะผู้เล่น"""
        self.anim_time += dt
        if self.bite_timer > 0:
            self.bite_timer = max(0.0, self.bite_timer - dt)
        if self.attack_cooldown > 0:
            self.attack_cooldown = max(0.0, self.attack_cooldown - dt)
        if self.invuln_timer > 0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)
        if self.evolve_flash > 0:
            self.evolve_flash = max(0.0, self.evolve_flash - dt)

        move_x = 0.0
        move_y = 0.0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            move_y -= 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            move_y += 1.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move_x -= 1.0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move_x += 1.0

        length = math.hypot(move_x, move_y)
        self.moving = length > 0.01

        # ตรวจสอบว่าอยู่ในแอ่งน้ำหรือไม่
        self.in_water = False
        for wx, wy, wr in water_pools:
            if math.hypot(self.x - wx, self.y - wy) < wr:
                self.in_water = True
                break

        effective_speed = self.speed * (self.water_mult if self.in_water else 1.0)

        if self.moving:
            move_x /= length
            move_y /= length
            self.vx = move_x * effective_speed
            self.vy = move_y * effective_speed
            target_angle = math.atan2(move_y, move_x)
            diff = (target_angle - self.angle + math.pi) % (2 * math.pi) - math.pi
            self.angle += diff * min(1.0, 12.0 * dt)
        else:
            self.vx *= max(0.0, 1.0 - 10.0 * dt)
            self.vy *= max(0.0, 1.0 - 10.0 * dt)

        self.x += self.vx * dt
        self.y += self.vy * dt
        self.x = max(self.radius, min(MAP_WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(MAP_HEIGHT - self.radius, self.y))

        # ขยายขนาดตัวตามสัดส่วนค่าประสบการณ์ในเลเวลปัจจุบัน
        growth_ratio = min(1.0, self.exp / self.exp_needed)
        self.radius = self.base_radius * (1.0 + 0.24 * growth_ratio)

    def can_eat_food(self, food_type):
        return food_type in self.edible_food

    def can_hunt_dino(self, target_level):
        if self.max_prey_level <= 0:
            return False
        return target_level <= self.max_prey_level

    def gain_exp(self, amount, hp_heal=0):
        """เพิ่มค่าประสบการณ์ ฟื้นฟูพลังชีวิต และตรวจสอบการวิวัฒนาการ"""
        self.exp += amount
        self.score += amount
        self.hp = min(self.max_hp, self.hp + hp_heal)

        evolved = False
        while self.exp >= self.exp_needed and self.level < 6:
            self.exp -= self.exp_needed
            self.level += 1
            self.apply_species_stats(reset_hp=True)
            self.evolve_flash = 1.2
            evolved = True

        if self.level == 6 and self.exp > self.exp_needed:
            self.exp = self.exp_needed

        return evolved

    def take_damage(self, amount):
        if self.invuln_timer > 0:
            return False
        self.hp = max(0.0, self.hp - amount)
        self.invuln_timer = 0.45
        return True

    def draw(self, surface, cam_x, cam_y):
        sx = self.x - cam_x
        sy = self.y - cam_y

        # วงแหวนแสงเมื่อวิวัฒนาการ
        if self.evolve_flash > 0:
            ring_r = int(self.radius * (1.2 + (1.2 - self.evolve_flash) * 1.8))
            pygame.draw.circle(surface, (255, 240, 120), (int(sx), int(sy)), ring_r, 4)

        # วงคลื่นน้ำเมื่อเคลื่อนที่ในน้ำ
        if self.in_water:
            ripple = int(self.radius * 1.18 + math.sin(self.anim_time * 8) * 3)
            pygame.draw.circle(surface, (150, 220, 245), (int(sx), int(sy)), ripple, 2)

        # กะพริบเล็กน้อยเมื่อเพิ่งโดนโจมตี
        if self.invuln_timer > 0 and int(self.invuln_timer * 20) % 2 == 0:
            return

        draw_dinosaur_shape(
            surface,
            sx,
            sy,
            self.angle,
            self.radius,
            self.level,
            self.color,
            self.accent,
            self.anim_time,
            self.moving,
            self.bite_timer,
        )


class AIDinosaur:
    """คลาสไดโนเสาร์ AI เดินสุ่ม ไล่ล่าผู้เล่นเลเวลต่ำกว่า และหนีผู้เล่นเลเวลสูงกว่า"""

    def __init__(self, x, y, level):
        self.x = x
        self.y = y
        self.level = level
        data = SPECIES_DATA[level]
        self.species_name = data["name"]
        self.radius = float(data["radius"])
        self.base_speed = data["speed"] * 0.6
        self.water_mult = data["water_mult"]
        self.max_hp = float(data["max_hp"])
        self.hp = self.max_hp
        self.attack = data["attack"] * 0.85
        self.color = data["color"]
        self.accent = data["accent"]
        self.exp_reward = 45 * level

        self.angle = random.uniform(0, math.pi * 2)
        self.state = "wander"
        self.wander_timer = random.uniform(1.0, 3.5)
        self.anim_time = random.uniform(0, 10.0)
        self.bite_timer = 0.0
        self.attack_cooldown = 0.0
        self.in_water = False

    def update(self, dt, player, water_pools):
        """อัปเดตการตัดสินใจและการเคลื่อนที่ของ AI"""
        self.anim_time += dt
        if self.bite_timer > 0:
            self.bite_timer = max(0.0, self.bite_timer - dt)
        if self.attack_cooldown > 0:
            self.attack_cooldown = max(0.0, self.attack_cooldown - dt)

        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        detect_range = 390.0

        # ตัดสินใจตามความต่างของเลเวล
        if dist < detect_range and player.hp > 0:
            if self.level > player.level:
                self.state = "chase"
                target_angle = math.atan2(dy, dx)
                diff = (target_angle - self.angle + math.pi) % (2 * math.pi) - math.pi
                self.angle += diff * min(1.0, 7.0 * dt)
            elif self.level < player.level:
                self.state = "flee"
                target_angle = math.atan2(-dy, -dx)
                diff = (target_angle - self.angle + math.pi) % (2 * math.pi) - math.pi
                self.angle += diff * min(1.0, 8.0 * dt)
            else:
                self.state = "wander"
        else:
            self.state = "wander"

        if self.state == "wander":
            self.wander_timer -= dt
            if self.wander_timer <= 0:
                self.angle += random.uniform(-1.6, 1.6)
                self.wander_timer = random.uniform(1.5, 4.0)

        # ตรวจสอบพื้นที่น้ำ
        self.in_water = False
        for wx, wy, wr in water_pools:
            if math.hypot(self.x - wx, self.y - wy) < wr:
                self.in_water = True
                break

        speed_mult = 0.55 if self.state == "wander" else 1.0
        water_factor = self.water_mult if self.in_water else 1.0
        speed = self.base_speed * speed_mult * water_factor

        self.x += math.cos(self.angle) * speed * dt
        self.y += math.sin(self.angle) * speed * dt

        # สะท้อนกลับเมื่อชนขอบแผนที่
        margin = self.radius + 20
        if self.x < margin:
            self.x = margin
            self.angle = math.pi - self.angle
        elif self.x > MAP_WIDTH - margin:
            self.x = MAP_WIDTH - margin
            self.angle = math.pi - self.angle

        if self.y < margin:
            self.y = margin
            self.angle = -self.angle
        elif self.y > MAP_HEIGHT - margin:
            self.y = MAP_HEIGHT - margin
            self.angle = -self.angle

    def draw(self, surface, cam_x, cam_y, player_level, font_small):
        sx = self.x - cam_x
        sy = self.y - cam_y
        if sx < -120 or sx > SCREEN_WIDTH + 120 or sy < -120 or sy > SCREEN_HEIGHT + 120:
            return

        if self.in_water:
            pygame.draw.circle(surface, (140, 210, 235), (int(sx), int(sy)), int(self.radius * 1.15), 2)

        draw_dinosaur_shape(
            surface,
            sx,
            sy,
            self.angle,
            self.radius,
            self.level,
            self.color,
            self.accent,
            self.anim_time,
            True,
            self.bite_timer,
        )

        # ป้ายเลเวลและหลอดเลือดเหนือหัว AI (สีแดง = อันตราย, สีเขียว = ล่าได้, สีเหลือง = เลเวลเท่ากัน)
        if self.level > player_level:
            tag_color = (245, 85, 85)
        elif self.level < player_level:
            tag_color = (95, 230, 120)
        else:
            tag_color = (245, 215, 90)

        label = font_small.render(f"Lv.{self.level} {self.species_name}", True, tag_color)
        surface.blit(label, (int(sx - label.get_width() // 2), int(sy - self.radius - 26)))

        if self.hp < self.max_hp:
            bar_w = int(self.radius * 1.8)
            bar_h = 5
            bx = int(sx - bar_w // 2)
            by = int(sy - self.radius - 10)
            pygame.draw.rect(surface, (30, 30, 30), (bx, by, bar_w, bar_h))
            fill_w = int(bar_w * (self.hp / self.max_hp))
            pygame.draw.rect(surface, tag_color, (bx, by, fill_w, bar_h))


class Game:
    """คลาสจัดการเกม ควบคุมฉาก ไบโอม กล้อง การชน และหน้าจอ UI"""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Dino Evolution - เกมวิวัฒนาการไดโนเสาร์")
        self.clock = pygame.time.Clock()

        self.font_small = get_thai_font(15, bold=True)
        self.font_med = get_thai_font(20, bold=True)
        self.font_large = get_thai_font(34, bold=True)
        self.font_title = get_thai_font(52, bold=True)

        self.reset_game()

    def reset_game(self):
        """รีเซ็ตสถานะทั้งหมดเพื่อเริ่มเกมใหม่"""
        # เริ่มต้นที่ไบโอมทุ่งหญ้า (มุมซ้ายบนของแผนที่)
        self.player = Player(900, 900)
        self.cam_x = self.player.x - SCREEN_WIDTH // 2
        self.cam_y = self.player.y - SCREEN_HEIGHT // 2

        self.foods = []
        self.ai_dinos = []
        self.particles = []
        self.floating_texts = []
        self.game_over = False
        self.restart_btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 130, SCREEN_HEIGHT // 2 + 95, 260, 56)

        self._generate_environment()
        self._populate_initial_entities()

    def _generate_environment(self):
        """สร้างองค์ประกอบฉาก แอ่งน้ำ ต้นไม้ใหญ่ และรายละเอียดแต่ละไบโอม"""
        rng = random.Random(42)

        # แอ่งน้ำในป่าดิบชื้น ทะเลทราย และหนองน้ำภูเขาไฟ
        self.water_pools = [
            # ป่าดิบชื้น
            (2500, 650, 190),
            (3400, 1350, 230),
            # โอเอซิสทะเลทราย
            (950, 3050, 160),
            # หนองน้ำในไบโอมภูเขาไฟและหนองน้ำ (พื้นที่ได้เปรียบของ Spinosaurus)
            (2450, 2450, 280),
            (3250, 2600, 320),
            (2750, 3350, 340),
            (3550, 3450, 260),
        ]

        # บ่อลาวาตกแต่งในไบโอมภูเขาไฟ
        self.lava_pools = [
            (2250, 3650, 120),
            (3750, 2250, 140),
            (3100, 3100, 95),
        ]

        # ต้นไม้ใหญ่ในป่าดิบชื้น
        self.rainforest_trees = []
        for _ in range(55):
            tx = rng.randint(HALF_W + 80, MAP_WIDTH - 80)
            ty = rng.randint(80, HALF_H - 80)
            tr = rng.randint(48, 85)
            self.rainforest_trees.append((tx, ty, tr))

        # กอหญ้าตกแต่งในทุ่งหญ้า
        self.grass_decor = []
        for _ in range(180):
            gx = rng.randint(50, HALF_W - 50)
            gy = rng.randint(50, HALF_H - 50)
            self.grass_decor.append((gx, gy))

        # โขดหินและกระบองเพชรในทะเลทราย
        self.desert_decor = []
        for _ in range(95):
            dx = rng.randint(60, HALF_W - 60)
            dy = rng.randint(HALF_H + 60, MAP_HEIGHT - 60)
            kind = rng.choice(["cactus", "dune"])
            self.desert_decor.append((dx, dy, kind))

    def _spawn_food_in_biome(self, biome):
        """สุ่มเกิดอาหารให้เหมาะสมกับแต่ละไบโอม"""
        if biome == "grassland":
            x = random.uniform(60, HALF_W - 60)
            y = random.uniform(60, HALF_H - 60)
            ftype = random.choices(["fern", "berry", "bush"], weights=[45, 35, 20])[0]
        elif biome == "rainforest":
            x = random.uniform(HALF_W + 60, MAP_WIDTH - 60)
            y = random.uniform(60, HALF_H - 60)
            ftype = random.choices(["large_plant", "bush", "critter"], weights=[35, 25, 40])[0]
        elif biome == "desert":
            x = random.uniform(60, HALF_W - 60)
            y = random.uniform(HALF_H + 60, MAP_HEIGHT - 60)
            ftype = random.choices(["bush", "critter", "fern"], weights=[25, 55, 20])[0]
        else:
            x = random.uniform(HALF_W + 60, MAP_WIDTH - 60)
            y = random.uniform(HALF_H + 60, MAP_HEIGHT - 60)
            ftype = random.choices(["critter", "meat"], weights=[65, 35])[0]

        self.foods.append(Food(x, y, ftype))

    def _spawn_ai_in_biome(self, biome):
        """สุ่มเกิดไดโนเสาร์ AI ให้สอดคล้องกับระดับเลเวลของไบโอม"""
        if biome == "grassland":
            x = random.uniform(100, HALF_W - 100)
            y = random.uniform(100, HALF_H - 100)
            level = random.choices([1, 2], weights=[65, 35])[0]
        elif biome == "rainforest":
            x = random.uniform(HALF_W + 100, MAP_WIDTH - 100)
            y = random.uniform(100, HALF_H - 100)
            level = random.choices([2, 3], weights=[45, 55])[0]
        elif biome == "desert":
            x = random.uniform(100, HALF_W - 100)
            y = random.uniform(HALF_H + 100, MAP_HEIGHT - 100)
            level = random.choices([3, 4], weights=[40, 60])[0]
        else:
            x = random.uniform(HALF_W + 100, MAP_WIDTH - 100)
            y = random.uniform(HALF_H + 100, MAP_HEIGHT - 100)
            level = random.choices([4, 5, 6], weights=[30, 45, 25])[0]

        # ป้องกันไม่ให้เกิดทับตัวผู้เล่นในระยะประชิด
        if math.hypot(x - self.player.x, y - self.player.y) < 420:
            return
        self.ai_dinos.append(AIDinosaur(x, y, level))

    def _populate_initial_entities(self):
        """เติมอาหารและไดโนเสาร์ AI เริ่มต้นทั่วทั้ง 4 ไบโอม"""
        for _ in range(95):
            self._spawn_food_in_biome("grassland")
        for _ in range(65):
            self._spawn_food_in_biome("rainforest")
        for _ in range(38):
            self._spawn_food_in_biome("desert")
        for _ in range(32):
            self._spawn_food_in_biome("volcano_swamp")

        for _ in range(12):
            self._spawn_ai_in_biome("grassland")
        for _ in range(11):
            self._spawn_ai_in_biome("rainforest")
        for _ in range(10):
            self._spawn_ai_in_biome("desert")
        for _ in range(10):
            self._spawn_ai_in_biome("volcano_swamp")

    def add_particles(self, x, y, color, count=10):
        for _ in range(count):
            ang = random.uniform(0, math.pi * 2)
            spd = random.uniform(40, 160)
            self.particles.append(
                {
                    "x": x,
                    "y": y,
                    "vx": math.cos(ang) * spd,
                    "vy": math.sin(ang) * spd,
                    "life": random.uniform(0.3, 0.7),
                    "color": color,
                    "size": random.randint(3, 6),
                }
            )

    def add_floating_text(self, x, y, text, color):
        self.floating_texts.append({"x": x, "y": y, "text": text, "color": color, "life": 1.1})

    def update(self, dt):
        """อัปเดตตรรกะทั้งหมดของเกมในแต่ละเฟรม"""
        if self.game_over:
            return

        keys = pygame.key.get_pressed()
        self.player.update(dt, keys, self.water_pools)

        # ระบบกล้องติดตามผู้เล่นอย่างลื่นไหล
        target_cam_x = self.player.x - SCREEN_WIDTH // 2
        target_cam_y = self.player.y - SCREEN_HEIGHT // 2
        target_cam_x = max(0, min(MAP_WIDTH - SCREEN_WIDTH, target_cam_x))
        target_cam_y = max(0, min(MAP_HEIGHT - SCREEN_HEIGHT, target_cam_y))
        smooth = min(1.0, 6.5 * dt)
        self.cam_x += (target_cam_x - self.cam_x) * smooth
        self.cam_y += (target_cam_y - self.cam_y) * smooth

        # อัปเดตอาหารและการกินอาหารของผู้เล่น
        for food in self.foods[:]:
            food.update(dt)
            dist = math.hypot(self.player.x - food.x, self.player.y - food.y)
            if dist < self.player.radius + food.radius:
                if self.player.can_eat_food(food.food_type):
                    self.foods.remove(food)
                    self.player.bite_timer = 0.22
                    evolved = self.player.gain_exp(food.exp_value, food.hp_restore)
                    self.add_particles(food.x, food.y, (120, 235, 110), 8)
                    self.add_floating_text(self.player.x, self.player.y - 30, f"+{food.exp_value} EXP", (130, 255, 140))
                    if evolved:
                        self.add_particles(self.player.x, self.player.y, (255, 230, 90), 28)
                        self.add_floating_text(
                            self.player.x,
                            self.player.y - 55,
                            f"วิวัฒนาการ! {self.player.species_name}",
                            (255, 235, 100),
                        )

        # อัปเดตไดโนเสาร์ AI และการต่อสู้
        for ai in self.ai_dinos[:]:
            ai.update(dt, self.player, self.water_pools)
            dist = math.hypot(self.player.x - ai.x, self.player.y - ai.y)
            if dist < self.player.radius + ai.radius:
                # ผู้เล่นโจมตีเหยื่อที่ล่าได้
                if self.player.can_hunt_dino(ai.level) and self.player.attack_cooldown <= 0:
                    self.player.attack_cooldown = 0.35
                    self.player.bite_timer = 0.25
                    ai.hp -= self.player.attack
                    self.add_particles(ai.x, ai.y, (255, 95, 85), 10)
                    self.add_floating_text(ai.x, ai.y - 20, f"-{int(self.player.attack)}", (255, 120, 100))

                    # ผลักเหยื่อออกเล็กน้อย
                    if dist > 0.1:
                        ai.x += ((ai.x - self.player.x) / dist) * 18
                        ai.y += ((ai.y - self.player.y) / dist) * 18

                    if ai.hp <= 0:
                        self.ai_dinos.remove(ai)
                        self.player.kills += 1
                        evolved = self.player.gain_exp(ai.exp_reward, int(ai.max_hp * 0.25))
                        self.add_particles(ai.x, ai.y, (240, 60, 60), 20)
                        self.add_floating_text(
                            self.player.x,
                            self.player.y - 35,
                            f"ล่าสำเร็จ +{ai.exp_reward} EXP",
                            (255, 220, 90),
                        )
                        if evolved:
                            self.add_particles(self.player.x, self.player.y, (255, 230, 90), 28)
                            self.add_floating_text(
                                self.player.x,
                                self.player.y - 60,
                                f"วิวัฒนาการ! {self.player.species_name}",
                                (255, 235, 100),
                            )
                        continue

                # ศัตรูที่เลเวลสูงกว่าหรือเท่ากันโจมตีผู้เล่น
                if ai.level > self.player.level or (ai.level == self.player.level and ai.level >= 3):
                    if ai.attack_cooldown <= 0:
                        ai.attack_cooldown = 0.65
                        ai.bite_timer = 0.25
                        if self.player.take_damage(ai.attack):
                            self.add_particles(self.player.x, self.player.y, (255, 50, 50), 12)
                            self.add_floating_text(
                                self.player.x,
                                self.player.y - 25,
                                f"-{int(ai.attack)} HP",
                                (255, 75, 75),
                            )
                            if self.player.hp <= 0:
                                self.game_over = True

        # เติมจำนวนอาหารและไดโนเสาร์ AI ให้สมดุลตลอดเวลา
        if len(self.foods) < 220:
            biome = random.choice(["grassland", "rainforest", "desert", "volcano_swamp"])
            self._spawn_food_in_biome(biome)

        if len(self.ai_dinos) < 42:
            biome = random.choice(["grassland", "rainforest", "desert", "volcano_swamp"])
            self._spawn_ai_in_biome(biome)

        # อัปเดตเอฟเฟกต์อนุภาคและข้อความลอย
        for p in self.particles[:]:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["life"] -= dt
            if p["life"] <= 0:
                self.particles.remove(p)

        for ft in self.floating_texts[:]:
            ft["y"] -= 35 * dt
            ft["life"] -= dt
            if ft["life"] <= 0:
                self.floating_texts.remove(ft)

    def draw_world(self):
        """วาดพื้นหลังทั้ง 4 ไบโอม แอ่งน้ำ ลาวา และองค์ประกอบธรรมชาติ"""
        # พื้นหลัก 4 ไบโอม
        biomes_rects = [
            (pygame.Rect(0 - self.cam_x, 0 - self.cam_y, HALF_W, HALF_H), BIOME_INFO["grassland"]["color"]),
            (pygame.Rect(HALF_W - self.cam_x, 0 - self.cam_y, HALF_W, HALF_H), BIOME_INFO["rainforest"]["color"]),
            (pygame.Rect(0 - self.cam_x, HALF_H - self.cam_y, HALF_W, HALF_H), BIOME_INFO["desert"]["color"]),
            (pygame.Rect(HALF_W - self.cam_x, HALF_H - self.cam_y, HALF_W, HALF_H), BIOME_INFO["volcano_swamp"]["color"]),
        ]
        for rect, col in biomes_rects:
            pygame.draw.rect(self.screen, col, rect)

        # เส้นรอยต่อไบโอมให้กลมกลืน
        seam_x = HALF_W - self.cam_x
        seam_y = HALF_H - self.cam_y
        if -40 <= seam_x <= SCREEN_WIDTH + 40:
            pygame.draw.line(self.screen, (65, 115, 65), (seam_x, 0), (seam_x, SCREEN_HEIGHT), 16)
        if -40 <= seam_y <= SCREEN_HEIGHT + 40:
            pygame.draw.line(self.screen, (115, 125, 78), (0, seam_y), (SCREEN_WIDTH, seam_y), 16)

        # ตกแต่งทุ่งหญ้า
        for gx, gy in self.grass_decor:
            sx, sy = gx - self.cam_x, gy - self.cam_y
            if -20 <= sx <= SCREEN_WIDTH + 20 and -20 <= sy <= SCREEN_HEIGHT + 20:
                pygame.draw.line(self.screen, (70, 142, 56), (sx, sy), (sx - 4, sy - 9), 2)
                pygame.draw.line(self.screen, (70, 142, 56), (sx, sy), (sx + 4, sy - 8), 2)

        # ตกแต่งทะเลทราย
        for dx, dy, kind in self.desert_decor:
            sx, sy = dx - self.cam_x, dy - self.cam_y
            if -50 <= sx <= SCREEN_WIDTH + 50 and -50 <= sy <= SCREEN_HEIGHT + 50:
                if kind == "dune":
                    pygame.draw.ellipse(self.screen, (204, 174, 102), (sx - 35, sy - 12, 70, 24))
                else:
                    pygame.draw.circle(self.screen, (62, 138, 68), (int(sx), int(sy)), 9)
                    pygame.draw.circle(self.screen, (62, 138, 68), (int(sx - 9), int(sy - 3)), 5)
                    pygame.draw.circle(self.screen, (62, 138, 68), (int(sx + 9), int(sy + 2)), 5)

        # วาดแอ่งน้ำและหนองน้ำ
        for wx, wy, wr in self.water_pools:
            sx, sy = wx - self.cam_x, wy - self.cam_y
            if -wr - 20 <= sx <= SCREEN_WIDTH + wr + 20 and -wr - 20 <= sy <= SCREEN_HEIGHT + wr + 20:
                pygame.draw.circle(self.screen, (45, 105, 125), (int(sx), int(sy)), wr)
                pygame.draw.circle(self.screen, (58, 135, 162), (int(sx), int(sy)), int(wr * 0.88))

        # วาดบ่อลาวาในไบโอมภูเขาไฟ
        for lx, ly, lr in self.lava_pools:
            sx, sy = lx - self.cam_x, ly - self.cam_y
            if -lr - 20 <= sx <= SCREEN_WIDTH + lr + 20 and -lr - 20 <= sy <= SCREEN_HEIGHT + lr + 20:
                pygame.draw.circle(self.screen, (185, 52, 24), (int(sx), int(sy)), lr)
                pygame.draw.circle(self.screen, (245, 135, 35), (int(sx), int(sy)), int(lr * 0.68))

    def draw_rainforest_canopy(self):
        """วาดยอดไม้ใหญ่ในป่าดิบชื้นเหนือตัวละคร"""
        for tx, ty, tr in self.rainforest_trees:
            sx, sy = tx - self.cam_x, ty - self.cam_y
            if -tr - 20 <= sx <= SCREEN_WIDTH + tr + 20 and -tr - 20 <= sy <= SCREEN_HEIGHT + tr + 20:
                pygame.draw.circle(self.screen, (22, 64, 30), (int(sx), int(sy)), tr)
                pygame.draw.circle(self.screen, (32, 86, 42), (int(sx - 6), int(sy - 6)), int(tr * 0.78))

    def draw_hud(self):
        """วาดข้อมูลสถานะผู้เล่นมุมซ้ายบนและแผนที่ย่อมุมขวาล่าง"""
        current_biome_key = get_biome_at(self.player.x, self.player.y)
        biome_data = BIOME_INFO[current_biome_key]
        species_info = SPECIES_DATA[self.player.level]

        # กล่องพื้นหลัง HUD มุมซ้ายบน
        panel = pygame.Surface((370, 175), pygame.SRCALPHA)
        panel.fill((18, 22, 26, 200))
        pygame.draw.rect(panel, (95, 110, 125, 220), (0, 0, 370, 175), 2, border_radius=10)
        self.screen.blit(panel, (16, 16))

        # เลเวลและชื่อสายพันธุ์
        title_surf = self.font_med.render(f"เลเวล {self.player.level} : {self.player.species_name}", True, (255, 232, 115))
        self.screen.blit(title_surf, (30, 26))

        # คำแนะนำอาหารของสายพันธุ์ปัจจุบัน
        diet_surf = self.font_small.render(f"อาหาร: {species_info['thai_desc']}", True, (205, 220, 230))
        self.screen.blit(diet_surf, (30, 52))

        # หลอดพลังชีวิต (HP)
        hp_label = self.font_small.render(f"พลังชีวิต: {int(self.player.hp)} / {int(self.player.max_hp)}", True, (255, 255, 255))
        self.screen.blit(hp_label, (30, 76))
        pygame.draw.rect(self.screen, (55, 25, 25), (30, 96, 340, 16), border_radius=5)
        hp_ratio = max(0.0, min(1.0, self.player.hp / self.player.max_hp))
        pygame.draw.rect(self.screen, (225, 65, 65), (30, 96, int(340 * hp_ratio), 16), border_radius=5)

        # หลอดค่าประสบการณ์ (EXP)
        if self.player.level < 6:
            exp_text = f"ค่าประสบการณ์: {int(self.player.exp)} / {self.player.exp_needed}"
            exp_ratio = max(0.0, min(1.0, self.player.exp / self.player.exp_needed))
        else:
            exp_text = "วิวัฒนาการขั้นสูงสุดแล้ว (MAX LEVEL)"
            exp_ratio = 1.0

        exp_label = self.font_small.render(exp_text, True, (255, 255, 255))
        self.screen.blit(exp_label, (30, 118))
        pygame.draw.rect(self.screen, (25, 45, 55), (30, 138, 340, 14), border_radius=5)
        pygame.draw.rect(self.screen, (65, 195, 245), (30, 138, int(340 * exp_ratio), 14), border_radius=5)

        # ชื่อไบโอมปัจจุบัน
        biome_surf = self.font_small.render(f"ไบโอม: {biome_data['name']}", True, (150, 240, 165))
        self.screen.blit(biome_surf, (30, 160))

        # วาดแผนที่ย่อ (Minimap) มุมขวาล่าง
        mm_size = 160
        mm_x = SCREEN_WIDTH - mm_size - 16
        mm_y = SCREEN_HEIGHT - mm_size - 16
        half_mm = mm_size // 2

        pygame.draw.rect(self.screen, BIOME_INFO["grassland"]["color"], (mm_x, mm_y, half_mm, half_mm))
        pygame.draw.rect(self.screen, BIOME_INFO["rainforest"]["color"], (mm_x + half_mm, mm_y, half_mm, half_mm))
        pygame.draw.rect(self.screen, BIOME_INFO["desert"]["color"], (mm_x, mm_y + half_mm, half_mm, half_mm))
        pygame.draw.rect(self.screen, BIOME_INFO["volcano_swamp"]["color"], (mm_x + half_mm, mm_y + half_mm, half_mm, half_mm))

        # แสดงตำแหน่งไดโนเสาร์ AI บนแผนที่ย่อ
        for ai in self.ai_dinos:
            ax = mm_x + int((ai.x / MAP_WIDTH) * mm_size)
            ay = mm_y + int((ai.y / MAP_HEIGHT) * mm_size)
            dot_col = (255, 70, 70) if ai.level > self.player.level else (90, 245, 110)
            pygame.draw.circle(self.screen, dot_col, (ax, ay), 2)

        # แสดงตำแหน่งผู้เล่นบนแผนที่ย่อ
        px = mm_x + int((self.player.x / MAP_WIDTH) * mm_size)
        py = mm_y + int((self.player.y / MAP_HEIGHT) * mm_size)
        pygame.draw.circle(self.screen, (255, 255, 255), (px, py), 4)
        pygame.draw.rect(self.screen, (230, 235, 240), (mm_x, mm_y, mm_size, mm_size), 2)

    def draw_game_over(self):
        """วาดหน้าจอจบเกมพร้อมปุ่มเริ่มเกมใหม่"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 12, 16, 185))
        self.screen.blit(overlay, (0, 0))

        title = self.font_title.render("จบเกม (GAME OVER)", True, (245, 80, 80))
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, SCREEN_HEIGHT // 2 - 130))

        summary = self.font_med.render(
            f"สายพันธุ์สูงสุด: {self.player.species_name} (เลเวล {self.player.level})  |  คะแนน: {self.player.score}",
            True,
            (235, 240, 245),
        )
        self.screen.blit(summary, (SCREEN_WIDTH // 2 - summary.get_width() // 2, SCREEN_HEIGHT // 2 - 45))

        sub = self.font_small.render("กดปุ่มด้านล่างหรือกดปุ่ม R เพื่อเริ่มเกมใหม่", True, (180, 195, 210))
        self.screen.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, SCREEN_HEIGHT // 2 + 10))

        # ปุ่มเริ่มเกมใหม่
        mouse_pos = pygame.mouse.get_pos()
        hover = self.restart_btn_rect.collidepoint(mouse_pos)
        btn_color = (72, 195, 105) if hover else (52, 165, 82)
        pygame.draw.rect(self.screen, btn_color, self.restart_btn_rect, border_radius=12)
        pygame.draw.rect(self.screen, (235, 255, 240), self.restart_btn_rect, 2, border_radius=12)

        btn_text = self.font_med.render("เริ่มเกมใหม่", True, (255, 255, 255))
        self.screen.blit(
            btn_text,
            (
                self.restart_btn_rect.centerx - btn_text.get_width() // 2,
                self.restart_btn_rect.centery - btn_text.get_height() // 2,
            ),
        )

    def draw(self):
        """วาดทุกองค์ประกอบลงหน้าจอ"""
        current_time = pygame.time.get_ticks() / 1000.0
        self.draw_world()

        for food in self.foods:
            food.draw(self.screen, self.cam_x, self.cam_y, current_time)

        for ai in self.ai_dinos:
            ai.draw(self.screen, self.cam_x, self.cam_y, self.player.level, self.font_small)

        if not self.game_over:
            self.player.draw(self.screen, self.cam_x, self.cam_y)

        self.draw_rainforest_canopy()

        for p in self.particles:
            pygame.draw.circle(
                self.screen,
                p["color"],
                (int(p["x"] - self.cam_x), int(p["y"] - self.cam_y)),
                p["size"],
            )

        for ft in self.floating_texts:
            surf = self.font_small.render(ft["text"], True, ft["color"])
            self.screen.blit(surf, (int(ft["x"] - self.cam_x - surf.get_width() // 2), int(ft["y"] - self.cam_y)))

        self.draw_hud()

        if self.game_over:
            self.draw_game_over()

        pygame.display.flip()

    def run(self):
        """ลูปหลักของเกม"""
        while True:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if self.game_over:
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if self.restart_btn_rect.collidepoint(event.pos):
                            self.reset_game()
                    elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                        self.reset_game()

            self.update(dt)
            self.draw()


if __name__ == "__main__":
    game = Game()
    game.run()