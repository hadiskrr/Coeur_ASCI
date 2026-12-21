import math
import random
import time

# Un coeur 3D qui bat, ecrit avec "je t'aime" dans toutes les langues.
# Les mots arrivent en tourbillon, puis le coeur bat, brille et lance des etincelles.
# python coeur_ASCI.py

PHRASES = [
    "Je t'aime", "I love you", "Te quiero", "Ti amo", "Ich liebe dich", "Eu te amo", "Amo-te",
    "Ik hou van je", "Jag älskar dig", "Jeg elsker deg", "Jeg elsker dig", "Minä rakastan sinua",
    "Kocham cię", "Miluji tě", "Ľúbim ťa", "Szeretlek", "Te iubesc", "Обичам те", "Я тебя люблю",
    "Я тебе кохаю", "Я цябе кахаю", "Те сакам", "Волим те", "Σ' αγαπώ", "Seni seviyorum", "Volim te",
    "Ljubim te", "Aš tave myliu", "Es tevi mīlu", "Ma armastan sind", "Të dua", "T'estimo",
    "Maite zaitut", "Quérote", "T'aimi", "Ti tengu caru", "Da garout a ran", "Ech hunn dech gäre",
    "Ik hâld fan dy", "Tha gaol agam ort", "Tá grá agam duit", "Dwi'n dy garu di", "Ég elska þig",
    "Inħobbok", "Te amo", "Mi amas vin", "أحبك", "אני אוהב אותך", "איך האב דיך ליב", "دوستت دارم",
    "میں تم سے محبت کرتا ہوں", "زه تا سره مینه کوم", "Ez te hez dikim", "मैं तुमसे प्यार करता हूँ",
    "मी तुझ्यावर प्रेम करतो", "म तिमीलाई माया गर्छु", "अहं त्वां प्रेम करोमि", "আমি তোমাকে ভালোবাসি",
    "હું તને પ્રેમ કરું છું", "ਮੈਂ ਤੈਨੂੰ ਪਿਆਰ ਕਰਦਾ ਹਾਂ", "நான் உன்னை காதலிக்கிறேன்",
    "నేను నిన్ను ప్రేమిస్తున్నాను", "ನಾನು ನಿನ್ನನ್ನು ಪ್ರೀತಿಸುತ್ತೇನೆ", "ഞാൻ നിന്നെ സ്നേഹിക്കുന്നു",
    "මම ඔබට ආදරෙයි", "我爱你", "我愛你", "愛してる", "사랑해", "ฉันรักคุณ", "ຂ້ອຍຮັກເຈົ້າ",
    "ខ្ញុំស្រលាញ់អ្នក", "ကျွန်တော် မင်းကို ချစ်တယ်", "Anh yêu em", "Aku cinta kamu",
    "Saya cintakan awak", "Aku tresno karo kowe", "Abdi bogoh ka anjeun", "Mahal kita",
    "Gihigugma tika", "Nakupenda", "Ngiyakuthanda", "Ndiyakuthanda", "Ke a u rata", "Ke a go rata",
    "Ndinokuda", "Ndagukunda", "Ek is lief vir jou", "Mo nifẹ rẹ", "Ahụrụ m gị n'anya", "Ina son ka",
    "Waan ku jecelahay", "Tiako ianao", "Nalingi yo", "Dama la bëgg", "እወድሻለሁ", "მიყვარხარ",
    "Ես քեզ սիրում եմ", "Би чамд хайртай", "Мен сені сүйемін", "Мен сени сүйөм", "Мин сине яратам",
    "Ман туро дӯст медорам", "Mən səni sevirəm", "Men seni sevaman", "Men seni söýýärin",
    "Aloha au iā 'oe", "Aroha ahau ki a koe", "Ou te alofa ia te oe", "Mwen renmen w", "Munakuyki",
    "Rohayhu", "mi olin e sina",
]

TICK = 1                         # ms entre deux images (le plus vite possible)
INTRO = 4.0                      # secondes pendant lesquelles les mots arrivent
FLIGHT = 0.25                    # duree du vol d'un mot (part de l'introduction)
THICK = 0.45                     # epaisseur du coeur (relief)
LIGHT = (-0.45, 0.55, 0.70)      # lumiere : en haut a gauche, devant


# ---------- la forme du coeur ----------
def make_outline(count=480):
    pts = []
    for i in range(count):
        t = math.tau * i / count
        pts.append((math.sin(t) ** 3, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16))
    middle = (max(y for _, y in pts) + min(y for _, y in pts)) / 2
    return [(x, y - middle) for x, y in pts]


OUTLINE = make_outline()
TOP = max(y for _, y in OUTLINE)
BOTTOM = min(y for _, y in OUTLINE)


def cross(level, axis):
    # ou la ligne (y = level si axis = 1, x = level si axis = 0) coupe le contour
    found = []
    for k in range(len(OUTLINE)):
        a, b = OUTLINE[k], OUTLINE[(k + 1) % len(OUTLINE)]
        if (a[axis] - level) * (b[axis] - level) < 0:
            share = (level - a[axis]) / (b[axis] - a[axis])
            found.append(a[1 - axis] + share * (b[1 - axis] - a[1 - axis]))
    return sorted(found)


def edge_distance(x, y):
    near = [abs(x - v) for v in cross(y, 1)] + [abs(y - v) for v in cross(x, 0)]
    return min(near) if near else 0.0


def depth(x, y):
    return THICK * math.sqrt(min(1.0, edge_distance(x, y) / 0.55))     # bombe au milieu, plat sur les bords


def shade(x, y):
    # lumiere sur la surface du coeur au point (x, y) : (eclairage, reflet, face a la camera)
    step = 0.03
    dx = (depth(x + step, y) - depth(x - step, y)) / (2 * step)
    dy = (depth(x, y + step) - depth(x, y - step)) / (2 * step)
    size = math.sqrt(dx * dx + dy * dy + 1)
    nx, ny, nz = -dx / size, -dy / size, 1 / size
    length = math.sqrt(sum(c * c for c in LIGHT))
    lx, ly, lz = (c / length for c in LIGHT)
    lit = max(0.0, nx * lx + ny * ly + nz * lz)
    shine = max(0.0, 2 * lit * nz - lz) ** 12
    return lit, shine, nz


# ---------- couleurs et battement ----------
def bump(p, centre, rise, fall):
    # une bosse douce : monte vite, redescend plus lentement
    return math.exp(-((p - centre) / (rise if p < centre else fall)) ** 2)


def beat(t):
    # un "poum" puis un plus petit, avec un rythme qui varie un peu comme un vrai coeur
    if t <= INTRO:
        return 0.0
    clock = t - INTRO
    clock += 0.07 * math.sin(0.7 * clock) + 0.04 * math.sin(1.9 * clock)
    n = int(clock / 1.15)
    p = clock % 1.15
    strength = 0.85 + 0.15 * math.sin(n * 2.3)
    return strength * (bump(p, 0.12, 0.07, 0.16) + 0.45 * bump(p, 0.36, 0.07, 0.14))


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def color(lit, shine, facing, pulse, glow):
    # rose neon : du rose sombre au rose clair, plus un reflet blanc
    k = 0.05 + 1.0 * lit + 0.10 * pulse - (1 - facing) * 0.10
    if k < 0.55:
        rgb = mix((80, 0, 40), (255, 70, 150), max(k, 0) / 0.55)
    else:
        rgb = mix((255, 70, 150), (255, 175, 225), min(1.0, (k - 0.55) / 0.45))
    white = (shine + glow) * 255
    return "#%02x%02x%02x" % tuple(min(255, int(v + white)) for v in rgb)


# ---------- les mots sur le coeur ----------
def make_layout(width, height, measure, size):
    """Place des phrases entieres sur chaque ligne du coeur (une seule fois par taille de fenetre)."""
    rnd = random.Random(14)
    scale = min(0.44 * width, 0.88 * height / (TOP - BOTTOM))
    cx0, cy0 = width / 2, height / 2
    pitch = size * 1.25
    widths = [measure(p) for p in PHRASES]
    heart_width = measure("♥")
    deck, words = [], []
    py = cy0 - TOP * scale + pitch * 0.9
    while py < cy0 - BOTTOM * scale - pitch * 0.4:
        y = (cy0 - py) / scale
        xs = cross(y, 1)
        for k in range(0, len(xs) - 1, 2):
            lo, hi = cx0 + xs[k] * scale + size * 0.7, cx0 + xs[k + 1] * scale - size * 0.7
            room, chosen, used = hi - lo, [], 0.0
            while True:
                if not deck:
                    deck = list(range(len(PHRASES)))
                    rnd.shuffle(deck)
                fit = [i for i in deck if used + widths[i] + size * len(chosen) <= room]
                if not fit:
                    fit = [i for i in range(len(PHRASES)) if used + widths[i] + size * len(chosen) <= room]
                    if not fit:
                        break
                    pick = rnd.choice(fit)
                else:
                    pick = fit[0]
                    deck.remove(pick)
                chosen.append(pick)
                used += widths[pick]
            if not chosen:
                if room >= heart_width and room > 0:
                    words.append(("♥", (lo + hi) / 2, py))
                continue
            spare = (room - used) / (len(chosen) + 1)
            x = lo + spare
            for i in chosen:
                words.append((PHRASES[i], x + widths[i] / 2, py))
                x += widths[i] + spare
        py += pitch
    items = []
    for text, px, py in words:
        lit, shine, facing = shade((px - cx0) / scale, (cy0 - py) / scale)
        start, angle, radius = rnd.uniform(0, 0.75), math.atan2(py - cy0, px - cx0) + 1.7 + rnd.uniform(-0.6, 0.6), rnd.uniform(0.6, 0.9) * height
        items.append({"text": text, "x": px, "y": py, "shade": (lit, shine, facing), "start": start,
                      "angle": angle, "radius": radius})
    glitter = [(i, rnd.randint(2, 6), rnd.random()) for i in rnd.sample(range(len(items)), min(40, len(items)))]
    edge = []                                                 # points du bord, d'ou partent les etincelles
    for k in range(0, len(OUTLINE), 6):
        x, y = OUTLINE[k]
        edge.append((cx0 + x * scale, cy0 - y * scale, x, -y))
    stars = []
    for _ in range(14):
        x, y = OUTLINE[rnd.randrange(len(OUTLINE))]
        grow = rnd.uniform(1.12, 1.45)
        stars.append((cx0 + x * scale * grow, cy0 - y * scale * grow, rnd.choice("·+*·"), rnd.randint(1, 4), rnd.random()))
    return {"items": items, "glitter": glitter, "edge": edge, "stars": stars, "center": (cx0, cy0)}


def fly_position(item, center, t):
    # position d'un mot qui tourne vers sa place ; None s'il n'est pas encore parti
    progress = (t / INTRO - item["start"]) / FLIGHT
    if progress <= 0:
        return None
    grow = 1 - (1 - min(progress, 1.0)) ** 3
    x, y = item["x"] - center[0], item["y"] - center[1]
    r = item["radius"] + (math.hypot(x, y) - item["radius"]) * grow
    a = item["angle"] + (math.atan2(y, x) - item["angle"]) * grow
    return center[0] + math.cos(a) * r, center[1] + math.sin(a) * r, progress < 1


# ---------- la fenetre ----------
def hexa(r, g, b):
    return "#%02x%02x%02x" % (int(r), int(g), int(b))


def play():
    import tkinter as tk
    from tkinter import font as tkfont

    root = tk.Tk()
    root.title("Je t'aime")
    root.geometry("1000x960")
    root.configure(bg="black")
    canvas = tk.Canvas(root, bg="black", highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    start = time.perf_counter()
    state = {"size": None}

    def build(w, h):
        # une seule fois par taille de fenetre : un texte par mot, des couleurs par groupe
        size = max(9, int(h / 62))
        name = "Segoe UI" if "Segoe UI" in tkfont.families() else "DejaVu Sans"
        font = tkfont.Font(family=name, size=-size, weight="bold")
        lay = make_layout(w, h, font.measure, size)
        canvas.delete("all")
        groups, items = {}, []
        for item in lay["items"]:
            lit, shine, facing = item["shade"]
            key = (round(lit * 12), round(shine * 3), round(facing * 4))
            groups[key] = item["shade"]
            tag = "g%d_%d_%d" % key
            items.append(canvas.create_text(item["x"], item["y"], text=item["text"], font=font,
                                            state="hidden", fill="black", tags=("words", tag)))
        stars = [canvas.create_text(x, y, text=letter, font=font, fill="black") for x, y, letter, rate, phase in lay["stars"]]
        sparks = []
        for _ in range(16):
            spark = canvas.create_text(-50, -50, text=random.choice("*+·✦"), font=font, fill="black")
            sparks.append({"item": spark, "born": 99999.0, "life": 1.0, "x": 0.0, "y": 0.0, "vx": 0.0, "vy": 0.0})
        state.update(size=(w, h), lay=lay, items=items, groups=groups, stars=stars, sparks=sparks,
                     star_tones=[None] * len(stars), scale=1.0, pulse=-1.0, glow={}, landed=set(), flying=set(),
                     started=False, last=0.0, high=False, count=0)

    def move_word(i, x, y):
        canvas.coords(state["items"][i], x, y)

    def fly_words(t):
        # les mots arrivent en tourbillon
        lay = state["lay"]
        for i, item in enumerate(lay["items"]):
            if i in state["landed"]:
                continue
            where = fly_position(item, lay["center"], t)
            if where is None:
                continue
            if i not in state["flying"]:
                state["flying"].add(i)
                canvas.itemconfigure(state["items"][i], state="normal")
            if where[2]:
                move_word(i, where[0], where[1])
            else:
                move_word(i, item["x"], item["y"])
                state["landed"].add(i)

    def put_words_in_place(t):
        # fin de l'arrivee : chaque mot a sa place, et les etincelles se preparent
        for i, item in enumerate(state["lay"]["items"]):
            move_word(i, item["x"], item["y"])
            canvas.itemconfigure(state["items"][i], state="normal")
        for spark in state["sparks"]:
            start_spark(spark, t, random.uniform(0, 6.0))

    def paint_words(pulse):
        # une seule commande par groupe de couleur
        for key, (lit, shine, facing) in state["groups"].items():
            canvas.itemconfigure("g%d_%d_%d" % key, fill=color(lit, shine, facing, pulse, 0.0))

    def grow_heart(pulse):
        # le coeur grossit un peu a chaque battement
        scale = 1 + 0.025 * pulse
        if abs(scale - state["scale"]) > 0.002:
            cx, cy = state["lay"]["center"]
            canvas.scale("words", cx, cy, scale / state["scale"], scale / state["scale"])
            state["scale"] = scale

    def shine_words(t, pulse, w, h):
        # des mots qui scintillent, et un reflet qui traverse le coeur toutes les 9 secondes
        lay = state["lay"]
        glow = {}
        for i, rate, phase in lay["glitter"]:
            flash = (0.5 + 0.5 * math.sin(math.tau * (rate * t + phase))) ** 10
            if flash > 0.05:
                glow[i] = 0.55 * flash
        band = ((t - INTRO) % 9.0) / 1.4
        if band < 1:
            centre = band * (w + 0.9 * h) - 0.1 * w
            for i, item in enumerate(lay["items"]):
                d = (item["x"] + item["y"] * 0.9 - centre) / (0.09 * w)
                if abs(d) < 2.2:
                    glow[i] = glow.get(i, 0.0) + 0.5 * math.exp(-d * d)
        old = state["glow"]
        for i in set(old) | set(glow):
            if i in glow or old.get(i) != glow.get(i, 0.0):
                lit, shine, facing = lay["items"][i]["shade"]
                canvas.itemconfigure(state["items"][i], fill=color(lit, shine, facing, pulse, glow.get(i, 0.0)))
        state["glow"] = glow

    def twinkle_stars(t):
        for k, (x, y, letter, rate, phase) in enumerate(state["lay"]["stars"]):
            light = (0.5 + 0.5 * math.sin(math.tau * (rate * t * 0.5 + phase))) ** 4
            tone = min(255, int(255 * light)) // 32 * 32
            if tone != state["star_tones"][k]:
                state["star_tones"][k] = tone
                canvas.itemconfigure(state["stars"][k], fill=hexa(tone, tone * 0.75, tone * 0.9))

    def start_spark(spark, t, delay=0.0):
        # une etincelle part d'un point du bord du coeur
        x, y, nx, ny = random.choice(state["lay"]["edge"])
        push = random.uniform(15, 70)
        spark.update(born=t + delay, life=random.uniform(1.2, 2.8), x=x, y=y,
                     vx=nx * push + random.uniform(-15, 15), vy=ny * push - random.uniform(25, 80))

    def move_sparks(t, dt, pulse):
        # a chaque battement, une gerbe ; ensuite les etincelles montent et s'eteignent
        if pulse > 0.5 and not state["high"]:
            state["high"] = True
            for spark in random.sample(state["sparks"], 4):
                start_spark(spark, t)
        elif pulse < 0.2:
            state["high"] = False
        for spark in state["sparks"]:
            age = t - spark["born"]
            if age < 0:
                continue
            if age > spark["life"]:
                canvas.coords(spark["item"], -50, -50)
                start_spark(spark, t, random.uniform(1.0, 4.0))
                continue
            spark["x"] += spark["vx"] * dt
            spark["y"] += spark["vy"] * dt
            spark["vy"] += 18 * dt                            # elles ralentissent en montant
            canvas.coords(spark["item"], spark["x"], spark["y"])
            if state["count"] % 3 == 0:
                fade = 1 - age / spark["life"]
                r, g, b = mix((120, 20, 70), (255, 235, 250), fade)
                bright = min(1.0, fade * 2)
                canvas.itemconfigure(spark["item"], fill=hexa(r * bright, g * bright, b * bright))

    def tick():
        w, h = canvas.winfo_width(), canvas.winfo_height()
        if w > 50 and h > 50:
            if state["size"] != (w, h):
                build(w, h)
            t = time.perf_counter() - start
            dt, state["last"] = t - state["last"], t
            state["count"] += 1
            pulse = beat(t)
            if t < INTRO:
                fly_words(t)
            elif not state["started"]:
                state["started"] = True
                put_words_in_place(t)
            if abs(pulse - state["pulse"]) > 0.02:
                state["pulse"] = pulse
                paint_words(pulse)
            if t >= INTRO:
                grow_heart(pulse)
                shine_words(t, pulse, w, h)
                twinkle_stars(t)
                move_sparks(t, dt, pulse)
        root.after(TICK, tick)

    root.after(50, tick)
    root.mainloop()


if __name__ == "__main__":
    play()
