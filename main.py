import random, os, math, wave, struct, tempfile
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle
from kivy.core.audio import SoundLoader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TMP = tempfile.gettempdir()

def make_wav(name, notes, vol=0.35):
    path = os.path.join(TMP, name)
    rate = 22050
    frames = b""
    for freq, dur in notes:
        n = int(rate * dur)
        for i in range(n):
            env = min(1, i / 500) * min(1, (n - i) / 1500)
            v = int(32767 * vol * env * math.sin(2 * math.pi * freq * i / rate))
            frames += struct.pack("<h", v)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(frames)
    return SoundLoader.load(path)

def dark_overlay(alpha=0.62):
    w = Widget(size_hint=(1, 1))
    with w.canvas:
        Color(0, 0, 0.08, alpha)
        rect = Rectangle(pos=w.pos, size=w.size)
    w.bind(pos=lambda x, v: setattr(rect, "pos", v), size=lambda x, v: setattr(rect, "size", v))
    return w

def bg_screen(name):
    s = Screen(name=name)
    root = FloatLayout()
    p = os.path.join(BASE_DIR, "background.jpeg")
    if os.path.exists(p):
        root.add_widget(Image(source=p, allow_stretch=True, keep_ratio=False, size_hint=(1, 1)))
    root.add_widget(dark_overlay())
    lay = BoxLayout(orientation="vertical", padding=25, spacing=14, size_hint=(0.92, 0.96), pos_hint={"center_x": 0.5, "center_y": 0.5})
    root.add_widget(lay)
    s.add_widget(root)
    return s, lay

def btn(text, color=(0.1, 0.5, 0.9, 1), size="28sp", height="72dp"):
    return Button(text=text, font_size=size, bold=True, background_color=color[:3] + (1,), background_normal="", size_hint_y=None, height=height)

def lbl(text, size="28sp", color=(1, 1, 1, 1), height="52dp"):
    return Label(text=text, font_size=size, bold=True, color=color, halign="center", valign="middle", size_hint_y=None, height=height)

class Game(App):
    def build(self):
        melody = [(523,.35),(659,.35),(784,.35),(659,.35),(880,.5),(784,.5),(659,.35),(587,.35),(523,.7),(587,.35),(659,.35),(784,.35),(1047,.6),(784,.4),(659,.4),(587,.8),
                  (523,.35),(659,.35),(784,.35),(659,.35),(880,.5),(784,.5),(1047,.5),(880,.5),(784,.35),(659,.35),(587,.35),(659,.35),(523,1.0),(0,.4)]
        self.music = make_wav("music.wav", melody, 0.22)
        self.click = make_wav("click.wav", [(900,.06)], 0.3)
        self.win_snd = make_wav("win.wav", [(523,.18),(659,.18),(784,.18),(1047,.55),(784,.15),(1047,.8)], 0.4)
        self.lose_snd = make_wav("lose.wav", [(392,.3),(330,.3),(262,.7)], 0.35)
        if self.music:
            self.music.loop = True; self.music.play()
        self.best = self.load_best()
        self.manager = ScreenManager()
        menu, ml = bg_screen("menu")
        ml.add_widget(Widget())
        ml.add_widget(lbl("GUESS THE NUMBER", "40sp", (1, .9, .2, 1), "70dp"))
        self.best_lbl = lbl(f"BEST SCORE: {self.best}", "26sp")
        ml.add_widget(self.best_lbl)
        for text, mx, att, col in [("EASY  1-10",10,5,(.05,.65,.25,1)),("MEDIUM  1-50",50,7,(.95,.55,.05,1)),("HARD  1-100",100,10,(.85,.15,.15,1))]:
            b = btn(text, col); b.bind(on_press=lambda x, m=mx, a=att: self.start(m, a)); ml.add_widget(b)
        e = btn("EXIT", (.25,.25,.25,1)); e.bind(on_press=lambda x: self.stop()); ml.add_widget(e)
        ml.add_widget(Widget())
        self.manager.add_widget(menu)
        game, gl = bg_screen("game")
        self.hint = lbl("", "26sp"); gl.add_widget(self.hint)
        self.display = lbl("", "56sp", (1,.95,.3,1), "84dp"); gl.add_widget(self.display)
        self.msg = lbl("", "30sp"); gl.add_widget(self.msg)
        self.att_lbl = lbl("", "24sp", (1,1,1,1), "44dp"); gl.add_widget(self.att_lbl)
        for row in ["123","456","789","C0<"]:
            r = BoxLayout(spacing=10, size_hint_y=None, height="76dp")
            for ch in row:
                b = btn(ch, (.1,.3,.85,1), "32sp", "76dp")
                b.bind(on_press=lambda x, c=ch: self.key(c)); r.add_widget(b)
            gl.add_widget(r)
        enter = btn("ENTER", (.05,.65,.25,1), "32sp", "80dp"); enter.bind(on_press=lambda x: self.check()); gl.add_widget(enter)
        back = btn("BACK TO MENU", (.25,.25,.25,1), "22sp", "60dp"); back.bind(on_press=lambda x: self.to_menu()); gl.add_widget(back)
        self.manager.add_widget(game)
        end = Screen(name="end")
        eroot = FloatLayout()
        self.end_img = Image(source="", allow_stretch=True, keep_ratio=False, size_hint=(1, 1))
        eroot.add_widget(self.end_img)
        panel = Widget(size_hint=(1, 0.42), pos_hint={"x": 0, "y": 0})
        with panel.canvas:
            Color(0, 0, 0, 0.72)
            prect = Rectangle(pos=panel.pos, size=panel.size)
        panel.bind(pos=lambda x, v: setattr(prect, "pos", v), size=lambda x, v: setattr(prect, "size", v))
        eroot.add_widget(panel)
        el = BoxLayout(orientation="vertical", padding=25, spacing=12, size_hint=(0.92, 0.42), pos_hint={"center_x": 0.5, "y": 0})
        self.end_title = lbl("", "42sp", (1,.9,.2,1), "62dp"); el.add_widget(self.end_title)
        self.end_msg = lbl("", "26sp", (1,1,1,1), "86dp"); el.add_widget(self.end_msg)
        again = btn("PLAY AGAIN", (.05,.65,.25,1)); again.bind(on_press=lambda x: self.start(self.max_num, self.max_att)); el.add_widget(again)
        menu_b = btn("BACK TO MENU", (.1,.3,.85,1)); menu_b.bind(on_press=lambda x: self.to_menu()); el.add_widget(menu_b)
        eroot.add_widget(el)
        end.add_widget(eroot)
        self.manager.add_widget(end)
        return self.manager
    def best_path(self):
        return os.path.join(self.user_data_dir, "best.txt")
    def load_best(self):
        try:
            with open(self.best_path()) as f: return int(f.read())
        except Exception: return 0
    def save_best(self, score):
        if score > self.best:
            self.best = score
            try:
                with open(self.best_path(), "w") as f: f.write(str(score))
            except Exception: pass
        self.best_lbl.text = f"BEST SCORE: {self.best}"
    def play_click(self):
        if self.click: self.click.stop(); self.click.play()
    def start(self, max_num, max_att):
        self.play_click()
        if self.music: self.music.stop()
        self.max_num = max_num; self.max_att = max_att
        self.number = random.randint(1, max_num); self.attempts = max_att; self.entry = ""
        self.hint.text = f"Guess a number from 1 to {max_num}"
        self.display.text = "?"; self.msg.text = ""
        self.att_lbl.text = f"Attempts left: {self.attempts}"
        self.manager.current = "game"
    def to_menu(self):
        self.play_click(); self.manager.current = "menu"
        if self.music: self.music.stop(); self.music.play()
    def key(self, ch):
        self.play_click()
        if ch == "C": self.entry = ""
        elif ch == "<": self.entry = self.entry[:-1]
        elif len(self.entry) < 3: self.entry += ch
        self.display.text = self.entry or "?"
    def show_end(self, title, img_name, msg):
        self.end_title.text = title
        p = os.path.join(BASE_DIR, img_name)
        self.end_img.source = p if os.path.exists(p) else ""
        self.end_img.reload()
        self.end_msg.text = msg
        self.manager.current = "end"
    def check(self):
        self.play_click()
        if not self.entry:
            self.msg.text = "Enter a number first"; return
        guess = int(self.entry); self.entry = ""; self.display.text = "?"
        if guess == self.number:
            score = self.attempts * 10 + self.max_num
            self.save_best(score)
            if self.win_snd: self.win_snd.play()
            self.show_end("YOU WIN!", "win_logo.jpeg", f"The number was {self.number}   \nScore: {score}   Best: {self.best}")
            return
        self.attempts -= 1
        self.att_lbl.text = f"Attempts left: {self.attempts}"
        if self.attempts <= 0:
            if self.lose_snd: self.lose_snd.play()
            self.show_end("YOU LOSE", "lose_logo.jpeg", f"The number was {self.number}   Best: {self.best}")
            return
        self.msg.text = "Too high!" if guess > self.number else "Too low!"
        self.msg.color = (1,.6,.1,1) if guess > self.number else (.35,.85,1,1)

if __name__ == "__main__":
    Game().run()
