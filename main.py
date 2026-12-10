
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import random
import math

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    pygame = None
    PYGAME_AVAILABLE = False


BASE = Path(__file__).resolve().parent
GALLERY = BASE / "furry_gallery"
MUSIC_FILE = BASE / "virus_theme.mp3"

root = tk.Tk()
root.title("KILLER CHEESE SECURITY")
root.geometry("1100x750")
root.minsize(850, 600)
root.configure(bg="#101020")

sound_enabled = True
scanning = False
finished = False
effects_active = False
gallery_open = False
music_started = False
mixer_ready = False

alert_windows = []
gallery_photos = []


def later(ms, callback):
    if finished:
        return
    try:
        root.after(ms, callback)
    except tk.TclError:
        pass


def init_audio():
    global mixer_ready

    if not PYGAME_AVAILABLE:
        print("Pygame is not installed.")
        return False

    try:
        if pygame.mixer.get_init():
            mixer_ready = True
            return True

        pygame.mixer.init()
        mixer_ready = True
        print("Audio initialized:", pygame.mixer.get_init())
        return True

    except Exception as error:
        mixer_ready = False
        print("Audio initialization error:", error)
        return False


def beep(kind=0):
    if not sound_enabled:
        return

    try:
        import winsound
        sounds = [
            winsound.MB_ICONASTERISK,
            winsound.MB_ICONEXCLAMATION,
            winsound.MB_OK,
            winsound.MB_ICONHAND,
        ]
        winsound.MessageBeep(sounds[kind % len(sounds)])
    except Exception:
        pass


def start_music():
    global music_started

    if not sound_enabled:
        return

    if not init_audio():
        return

    if not MUSIC_FILE.is_file():
        print("Music file not found:", MUSIC_FILE)
        return

    try:
        pygame.mixer.music.load(str(MUSIC_FILE))
        pygame.mixer.music.set_volume(0.65)
        pygame.mixer.music.play(-1)
        music_started = True
        print("Music started:", MUSIC_FILE.name)

    except Exception as error:
        music_started = False
        print("Music playback error:", error)


def stop_music():
    global music_started

    if PYGAME_AVAILABLE and mixer_ready:
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass

    music_started = False


def clear_root():
    for widget in root.winfo_children():
        widget.destroy()


def warning_screen():
    clear_root()
    root.configure(bg="#080812")

    frame = tk.Frame(root, bg="#080812")
    frame.pack(fill="both", expand=True, padx=35, pady=35)

    tk.Label(
        frame,
        text="KILLER CHEESE",
        font=("Arial", 38, "bold"),
        fg="#ffe600",
        bg="#080812",
    ).pack(pady=(55, 15))

    tk.Label(
        frame,
        text="WARNING: LOUD SOUNDS AND ANIMATED COLORS",
        font=("Arial", 15, "bold"),
        fg="#ff5555",
        bg="#080812",
    ).pack(pady=12)

    tk.Label(
        frame,
        text="This is a harmless visual simulation. "
             "It does not modify, damage, or delete files.",
        font=("Arial", 12),
        fg="white",
        bg="#080812",
        wraplength=750,
    ).pack(pady=15)

    tk.Label(
        frame,
        text="Press ENTER to begin.",
        font=("Arial", 18, "bold"),
        fg="#00eaff",
        bg="#080812",
    ).pack(pady=35)

    tk.Button(
        frame,
        text="ENTER",
        font=("Arial", 20, "bold"),
        bg="#e4c400",
        fg="black",
        command=dashboard,
        padx=35,
        pady=12,
    ).pack()

    root.bind("<Return>", lambda event: dashboard())


def dashboard():
    global scanning, finished, effects_active
    global music_started, gallery_open

    finished = False
    scanning = False
    effects_active = False
    music_started = False
    gallery_open = False

    stop_music()
    clear_root()
    root.unbind("<Return>")
    root.configure(bg="#101020")

    workspace = tk.Frame(root, bg="#101020")
    workspace.pack(fill="both", expand=True)

    effect_canvas = tk.Canvas(
        workspace,
        bg="#101020",
        highlightthickness=0,
    )
    effect_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
    effect_canvas.tk.call("lower", effect_canvas._w)

    foreground = tk.Frame(
        workspace,
        bg="#101020",
        padx=24,
        pady=18,
    )
    foreground.place(relx=0.5, rely=0.5, anchor="center")

    header = tk.Frame(foreground, bg="#20203c", pady=13)
    header.pack(fill="x")

    tk.Label(
        header,
        text="KILLER CHEESE SECURITY",
        font=("Arial", 25, "bold"),
        fg="#ffe600",
        bg="#20203c",
    ).pack()

    tk.Label(
        foreground,
        text="SYSTEM SCANNER  |  THREAT DETECTION CENTER",
        font=("Arial", 12, "bold"),
        fg="#00eaff",
        bg="#101020",
    ).pack(pady=12)

    tk.Label(
        foreground,
        text=(
            "FILE SCANNER     THREAT DETECTOR\n"
            "QUARANTINE MANAGER     CHEESE REMOVAL ENGINE"
        ),
        font=("Consolas", 10),
        fg="#aaaaee",
        bg="#101020",
        justify="center",
    ).pack(pady=8)

    status = tk.Label(
        foreground,
        text="STATUS: WAITING",
        font=("Consolas", 15, "bold"),
        fg="#6aff8c",
        bg="#101020",
    )
    status.pack(pady=8)

    progress = ttk.Progressbar(
        foreground,
        length=550,
        maximum=100,
        mode="determinate",
    )
    progress.pack(pady=14)

    percent = tk.Label(
        foreground,
        text="0%",
        font=("Consolas", 18, "bold"),
        fg="white",
        bg="#101020",
    )
    percent.pack()

    buttons = tk.Frame(foreground, bg="#101020")
    buttons.pack(pady=22)

    def toggle_sound():
        global sound_enabled

        sound_enabled = not sound_enabled

        sound_button.config(
            text="SOUND: ON" if sound_enabled else "SOUND: OFF"
        )

        if sound_enabled:
            if effects_active:
                start_music()
        else:
            stop_music()

    sound_button = tk.Button(
        buttons,
        text="SOUND: ON",
        command=toggle_sound,
        font=("Arial", 12, "bold"),
        bg="#333355",
        fg="white",
        padx=16,
        pady=10,
    )
    sound_button.grid(row=0, column=0, padx=7)

    scan_button = tk.Button(
        buttons,
        text="START SCAN",
        command=lambda: start_scan(),
        font=("Arial", 12, "bold"),
        bg="#e4c400",
        fg="black",
        padx=16,
        pady=10,
    )
    scan_button.grid(row=0, column=1, padx=7)

    tk.Button(
        buttons,
        text="EXIT",
        command=root.destroy,
        font=("Arial", 12, "bold"),
        bg="#992222",
        fg="white",
        padx=16,
        pady=10,
    ).grid(row=0, column=2, padx=7)

    tk.Label(
        foreground,
        text="SECRET GALLERY: CTRL + SHIFT + F",
        font=("Consolas", 11),
        fg="#9999bb",
        bg="#101020",
    ).pack(pady=12)

    background_colors = [
        "#101020", "#211044", "#103044",
        "#35102d", "#292010", "#103020",
        "#182448", "#302044",
    ]

    scribble_colors = [
        "#00eaff", "#ff55cc", "#ffe600",
        "#8cff00", "#bb88ff", "#ff8844",
    ]

    def color_motion():
        if finished or not effects_active:
            return
        effect_canvas.configure(bg=random.choice(background_colors))
        later(850, color_motion)

    vortex_phase = 0.0
    vortex_ids = []

    def draw_vortex():
        nonlocal vortex_phase, vortex_ids

        if finished or not effects_active:
            return

        try:
            for item in vortex_ids:
                effect_canvas.delete(item)
            vortex_ids.clear()

            width = max(effect_canvas.winfo_width(), 500)
            height = max(effect_canvas.winfo_height(), 400)
            cx, cy = width / 2, height / 2
            colors = ["#00eaff", "#ff55cc", "#ffe600", "#8cff00"]

            for ring in range(7):
                radius = 35 + ring * 28
                wobble = 9 * math.sin(vortex_phase + ring * 0.55)

                item = effect_canvas.create_oval(
                    cx - radius - wobble,
                    cy - radius * 0.55 - wobble,
                    cx + radius + wobble,
                    cy + radius * 0.55 + wobble,
                    outline=colors[
                        (ring + int(vortex_phase * 2)) % len(colors)
                    ],
                    width=2,
                )
                vortex_ids.append(item)

            vortex_phase += 0.10
            later(110, draw_vortex)

        except tk.TclError:
            pass

    def neon_scribbles():
        if finished or not effects_active:
            return

        try:
            width = max(effect_canvas.winfo_width(), 500)
            height = max(effect_canvas.winfo_height(), 400)

            points = []
            x = random.randint(0, width)
            y = random.randint(0, height)
            points.extend([x, y])

            for _ in range(5):
                x = max(0, min(width, x + random.randint(-150, 150)))
                y = max(0, min(height, y + random.randint(-100, 100)))
                points.extend([x, y])

            effect_canvas.create_line(
                *points,
                fill=random.choice(scribble_colors),
                width=random.choice([2, 3, 4]),
                smooth=True,
                splinesteps=18,
                tags="scribble",
            )

            lines = effect_canvas.find_withtag("scribble")
            if len(lines) > 35:
                effect_canvas.delete(lines[0])

            later(170, neon_scribbles)

        except tk.TclError:
            pass

    def pixel_glitches():
        if finished or not effects_active:
            return

        try:
            width = max(effect_canvas.winfo_width(), 500)
            height = max(effect_canvas.winfo_height(), 400)

            for _ in range(10):
                x = random.randint(0, width)
                y = random.randint(0, height)

                effect_canvas.create_rectangle(
                    x, y,
                    x + random.randint(8, 55),
                    y + random.randint(3, 18),
                    fill=random.choice(scribble_colors),
                    outline="",
                    stipple="gray50",
                    tags="glitch",
                )

            glitches = effect_canvas.find_withtag("glitch")
            if len(glitches) > 100:
                for item in glitches[:30]:
                    effect_canvas.delete(item)

            later(650, pixel_glitches)

        except tk.TclError:
            pass

    floating_items = []

    def floating_text():
        if finished or not effects_active:
            return

        try:
            width = max(effect_canvas.winfo_width(), 500)
            height = max(effect_canvas.winfo_height(), 400)

            words = [
                "KILLER CHEESE",
                "GG, COMPUTER",
                "CHEESE.EXE",
                "010101",
                "CHEESE OVERLOAD",
                "GG!",
                "THE CHEESE IS HERE",
                "SYSTEM SNACK ATTACK",
            ]

            item = effect_canvas.create_text(
                random.randint(100, max(101, width - 100)),
                random.randint(90, max(91, height - 60)),
                text=random.choice(words),
                fill=random.choice(scribble_colors),
                font=(
                    "Arial",
                    random.choice([15, 20, 26, 31, 36]),
                    "bold",
                ),
            )

            floating_items.append(item)

            if len(floating_items) > 65:
                effect_canvas.delete(floating_items.pop(0))

            later(320, floating_text)

        except tk.TclError:
            pass

    def sound_loop():
        if finished or not effects_active:
            return

        if sound_enabled:
            beep(random.randint(0, 3))

        later(random.randint(1800, 2800), sound_loop)

    def safe_destroy(window):
        try:
            if window.winfo_exists():
                window.destroy()
        except tk.TclError:
            pass

    def spawn_alert():
        if finished or not effects_active:
            return

        try:
            popup = tk.Toplevel(root)
            popup.title(random.choice([
                "CHEESE ALERT",
                "SYSTEM NOTICE",
                "KILLER CHEESE",
                "GG, COMPUTER",
            ]))

            popup.geometry(
                f"{random.randint(230, 340)}x{random.randint(120, 180)}"
                f"+{random.randint(0, max(1, root.winfo_width() - 350))}"
                f"+{random.randint(40, max(41, root.winfo_height() - 200))}"
            )

            popup.configure(
                bg=random.choice([
                    "#202044", "#402044", "#204044", "#444020",
                ])
            )

            messages = [
                "CHEESE DETECTED!",
                "GG, COMPUTER.",
                "TOO MUCH CHEESE!",
                "SYSTEM IS VERY CHEESY",
                "CHEESE OVERLOAD!",
                "ARE YOU READY?",
                "KILLER CHEESE.EXE",
                "PLEASE INSERT MORE CHEESE",
            ]

            tk.Label(
                popup,
                text=random.choice(messages),
                font=("Arial", 14, "bold"),
                fg=random.choice([
                    "#ffe600", "#00eaff", "#ff66cc", "white",
                ]),
                bg=popup.cget("bg"),
                wraplength=280,
            ).pack(expand=True, padx=10, pady=10)

            tk.Button(
                popup,
                text="OK",
                command=lambda: safe_destroy(popup),
                bg="#333355",
                fg="white",
            ).pack(pady=8)

            alert_windows.append(popup)

            while len(alert_windows) > 4:
                old = alert_windows.pop(0)
                safe_destroy(old)

            later(
                random.randint(4500, 6500),
                lambda: safe_destroy(popup),
            )

        except tk.TclError:
            pass

        later(random.randint(3000, 4300), spawn_alert)

    def blue_screen():
        global finished, effects_active

        effects_active = False
        finished = True
        stop_music()

        for window in alert_windows:
            safe_destroy(window)

        clear_root()
        root.configure(bg="#0000aa")

        screen = tk.Frame(root, bg="#0000aa")
        screen.pack(fill="both", expand=True, padx=65, pady=55)

        tk.Label(
            screen,
            text="KILLER CHEESE",
            font=("Consolas", 27, "bold"),
            fg="white",
            bg="#0000aa",
        ).pack(anchor="w", pady=25)

        tk.Label(
            screen,
            text=(
                "Now that was stupid. Now this is just an expensive "
                "paperweight. You know you're a dumbass, but byeeee!"
            ),
            font=("Consolas", 21, "bold"),
            fg="white",
            bg="#0000aa",
            wraplength=850,
            justify="left",
        ).pack(anchor="w", pady=30)

        tk.Label(
            screen,
            text="Press ESC or EXIT to close this scene.",
            font=("Consolas", 14),
            fg="white",
            bg="#0000aa",
        ).pack(anchor="w", pady=25)

        tk.Button(
            screen,
            text="EXIT",
            command=root.destroy,
            bg="white",
            fg="#0000aa",
            font=("Arial", 13, "bold"),
        ).pack(anchor="w", pady=20)

        root.bind("<Escape>", lambda event: root.destroy())
        beep(3)

    def start_effects():
        global effects_active

        if finished or effects_active:
            return

        effects_active = True

        status.config(
            text="STATUS: FINAL SEQUENCE",
            fg="#ff55cc",
        )

        start_music()

        color_motion()
        draw_vortex()
        neon_scribbles()
        pixel_glitches()
        floating_text()
        floating_text()
        sound_loop()
        spawn_alert()

        later(30000, blue_screen)

    def completion():
        if finished:
            return

        popup = tk.Toplevel(root)
        popup.title("KILLER CHEESE SECURITY")
        popup.geometry("440x260")
        popup.configure(bg="#20203c")
        popup.transient(root)
        popup.resizable(False, False)

        tk.Label(
            popup,
            text="SCAN COMPLETE",
            font=("Arial", 23, "bold"),
            fg="#6aff8c",
            bg="#20203c",
        ).pack(pady=(20, 8))

        tk.Label(
            popup,
            text="GG, COMPUTER.",
            font=("Arial", 19, "bold"),
            fg="#ffe600",
            bg="#20203c",
        ).pack(pady=5)

        countdown = tk.Label(
            popup,
            text="60",
            font=("Consolas", 38, "bold"),
            fg="#00eaff",
            bg="#20203c",
        )
        countdown.pack()

        tk.Label(
            popup,
            text="FINAL CHEESE SEQUENCE",
            font=("Consolas", 11, "bold"),
            fg="white",
            bg="#20203c",
        ).pack(pady=8)

        remaining = 60

        def tick():
            nonlocal remaining

            if finished:
                return

            try:
                if not popup.winfo_exists():
                    return
            except tk.TclError:
                return

            remaining -= 1

            if remaining > 0:
                countdown.config(text=str(remaining))

                if remaining <= 10:
                    countdown.config(fg="#ff5555")
                else:
                    countdown.config(fg="#00eaff")

                if remaining % 5 == 0:
                    beep(remaining % 4)

                later(1000, tick)

            else:
                safe_destroy(popup)
                start_effects()

        later(1000, tick)

    def start_scan():
        global scanning

        if scanning or finished:
            return

        scanning = True
        scan_button.config(state="disabled")
        status.config(text="STATUS: SCANNING...", fg="#ffe600")
        beep(0)

        value = 0

        def step():
            nonlocal value

            if finished:
                return

            value = min(100, value + random.randint(1, 2))
            progress["value"] = value
            percent.config(text=f"{value}%")

            if value % 10 in (0, 1):
                beep(random.randint(0, 3))

            if value < 100:
                later(350, step)
            else:
                status.config(
                    text="STATUS: SCAN COMPLETE",
                    fg="#6aff8c",
                )
                beep(2)
                later(1200, completion)

        step()

    def open_gallery(event=None):
        global gallery_open

        if gallery_open or finished:
            return

        gallery_open = True

        gallery = tk.Toplevel(root)
        gallery.title("SECRET GALLERY")
        gallery.configure(bg="#111122")
        gallery.attributes("-fullscreen", True)

        top = tk.Frame(gallery, bg="#222244")
        top.pack(fill="x")

        tk.Label(
            top,
            text="SECRET GALLERY",
            font=("Arial", 23, "bold"),
            fg="#ffe600",
            bg="#222244",
        ).pack(side="left", padx=20, pady=12)

        def close_gallery():
            global gallery_open
            gallery_open = False
            safe_destroy(gallery)

        gallery.protocol("WM_DELETE_WINDOW", close_gallery)

        tk.Button(
            top,
            text="BACK",
            command=close_gallery,
            bg="#992222",
            fg="white",
            font=("Arial", 12, "bold"),
        ).pack(side="right", padx=20, pady=12)

        GALLERY.mkdir(parents=True, exist_ok=True)

        if not PIL_AVAILABLE:
            tk.Label(
                gallery,
                text="Install Pillow: py -3.13 -m pip install pillow",
                fg="white",
                bg="#111122",
            ).pack(pady=30)
            gallery.bind("<Escape>", lambda event: close_gallery())
            return

        outer = tk.Frame(gallery, bg="#111122")
        outer.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            outer,
            bg="#111122",
            highlightthickness=0,
        )

        scrollbar = ttk.Scrollbar(
            outer,
            orient="vertical",
            command=canvas.yview,
        )

        image_frame = tk.Frame(canvas, bg="#111122")

        window_id = canvas.create_window(
            (0, 0),
            window=image_frame,
            anchor="nw",
        )

        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                window_id,
                width=event.width,
            ),
        )

        image_frame.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            ),
        )

        canvas.bind(
            "<MouseWheel>",
            lambda event: canvas.yview_scroll(
                int(-event.delta / 120), "units"
            ),
        )

        files = [
            path for path in GALLERY.iterdir()
            if path.suffix.lower() in (
                ".png", ".jpg", ".jpeg", ".gif"
            )
        ]

        gallery_photos.clear()

        if not files:
            tk.Label(
                image_frame,
                text="Put your pictures inside furry_gallery!",
                font=("Arial", 17),
                fg="white",
                bg="#111122",
            ).grid(row=0, column=0, padx=30, pady=30)
            gallery.bind("<Escape>", lambda event: close_gallery())
            return

        def preview(path):
            try:
                image = Image.open(path)
                image.thumbnail((950, 750))
                photo = ImageTk.PhotoImage(image)

                win = tk.Toplevel(gallery)
                win.title(path.name)

                label = tk.Label(win, image=photo, bg="#111122")
                label.image = photo
                label.pack()

            except Exception as error:
                print("Preview error:", error)

        for index, path in enumerate(files):
            try:
                image = Image.open(path).convert("RGB")
                image.thumbnail((210, 160))

                photo = ImageTk.PhotoImage(image)
                gallery_photos.append(photo)

                card = tk.Frame(
                    image_frame,
                    bg="#252545",
                    padx=8,
                    pady=8,
                )

                card.grid(
                    row=index // 4,
                    column=index % 4,
                    padx=12,
                    pady=12,
                )

                label = tk.Label(card, image=photo, bg="#252545")
                label.pack()
                label.bind(
                    "<Button-1>",
                    lambda event, p=path: preview(p),
                )

                tk.Label(
                    card,
                    text=path.name,
                    fg="white",
                    bg="#252545",
                    wraplength=200,
                ).pack(pady=5)

            except Exception as error:
                print("Gallery error:", error)

        gallery.bind("<Escape>", lambda event: close_gallery())

    root.bind("<Control-Shift-F>", open_gallery)
    root.bind("<Escape>", lambda event: None)


def close_app():
    global finished, effects_active

    finished = True
    effects_active = False
    stop_music()

    try:
        root.destroy()
    except tk.TclError:
        pass


root.protocol("WM_DELETE_WINDOW", close_app)
warning_screen()
root.mainloop()
