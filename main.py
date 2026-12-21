import os, random, math, wave, struct
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle
from kivy.core.audio import SoundLoader
from kivy.utils import get_color_from_hex

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def make_wav(path, notes, vol=0.35):
    rate = 22050
    frames = b""
    for freq, dur in notes:
        n = int(rate * dur)
        for i in range(n):
            fade = min(1.0, i / 800, (n - i) / 800)
            val = 0 if freq == 0 else int(32767 * vol * fade * math.sin(2 * math.pi * freq * i / rate))
            frames += struct.pack("<h", val)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(frames)
    return SoundLoader.load(path)

def lbl(text, size="24sp", color=(1,1,1,1), height="50dp"):
    return Label(text=text, font_size=size, color=color, bold=True,
                 size_hint_y=None, height=height, halign="center", valign="middle")

def btn(text, color, size="24sp", height="65dp"):
    return Button(text=text, font_size=size, bold=True, size_hint_y=None,
                  height=height, background_normal="", background_color=color)

class Game(App):
    def build(self):
        self.title = "TAREK NUMBER"
        self.best = self.load_best()
        self.number = 1; self.attempts = 0; self.max_num = 10; self.max_att = 5; self.entry = ""

        d = self.user_data_dir
        melody = [(523,.35),(587,.35),(659,.35),(784,.5),(659,.35),(587,.35),(523,.5),(440,.35),
                  (523,.35),(587,.35),(659,.35),(587,.5),(523,.35),(494,.35),(440,.7),(0,.2),
                  (440,.35),(523,.35),(587,.35),(659,.5),(784,.35),(659,.35),(587,.5),(523,.35),
                  (587,.35),(494,.35),(440,.7),(0,.3)]
        self.music = make_wav(os.path.join(d, "music.wav"), melody, 0.25)
        if self.music:
            self.music.loop = True; self.music.play()
        self.click = make_wav(os.path.join(d, "click.wav"), [(900,.06)], 0.3)
        self.win_snd = make_wav(os.path.join(d, "win.wav"),
            [(523,.15),(659,.15),(784,.15),(1047,.4)], 0.4)
        self.lose_snd = make_wav(os.path.join(d, "lose.wav"),
            [(392,.25),(330,.25),(262,.5)], 0.35)

        self.manager = ScreenManager()

        # Menu
        menu = Screen(name="menu")
        mroot = FloatLayout()
        bg = Image(source=os.path.join(BASE_DIR, "background.jpeg"),
                   allow_stretch=True, keep_ratio=False, size_hint=(1,1))
        mroot.add_widget(bg)
        ml = BoxLayout(orientation="vertical", padding=25, spacing=12,
                       size_hint=(0.92, 0.96), pos_hint={"center_x":0.5, "center_y":0.5})
        logo = Image(source=os.path.join(BASE_DIR, "logo.jpeg"),
                     allow_stretch=True, keep_ratio=True, size_hint_y=None, height="220dp")
        ml.add_widget(logo)
        ml.add_widget(lbl("TAREK NUMBER", "40sp", (1,.9,.2,1), "60dp"))
        self.best_lbl = lbl(f"BEST SCORE: {self.best}", "24sp", (1,1,1,1), "45dp")
        ml.add_widget(self.best_lbl)
        for text, mx, att, col in [("EASY  1-10",10,5,(.05,.65,.25,1)),
                                   ("MEDIUM  1-50",50,7,(.95,.55,.05,1)),
                                   ("HARD  1-100",100,10,(.85,.15,.15,1))]:
            b = btn(text, col, "26sp", "70dp")
            b.bind(on_press=lambda x, m=mx, a=att: self.start(m, a))
            ml.add_widget(b)
        mroot.add_widget(ml); menu.add_widget(mroot)
        self.manager.add_widget(menu)

        # Game
        game = Screen(name="game")
        groot = FloatLayout()
        groot.add_widget(Image(source=os.path.join(BASE_DIR, "background.jpeg"),
                               allow_stretch=True, keep_ratio=False, size_hint=(1,1)))
        gl = BoxLayout(orientation="vertical", padding=20, spacing=8,
                       size_hint=(0.94, 0.97), pos_hint={"center_x":0.5, "center_y":0.5})
        self.hint = lbl("", "26sp", (1,1,1,1), "45dp"); gl.add_widget(self.hint)
        self.att_lbl = lbl("", "22sp", (1,.9,.2,1), "40dp"); gl.add_widget(self.att_lbl)
        self.display = lbl("?", "54sp", (1,1,1,1), "80dp"); gl.add_widget(self.display)
        self.msg = lbl("", "30sp", (1,.6,.1,1), "50dp"); gl.add_widget(self.msg)
        grid = GridLayout(cols=3, spacing=8, size_hint_y=None, height="280dp")
        for ch in ["1","2","3","4","5","6","7","8","9","C","0","<"]:
            b = btn(ch, (.12,.35,.75,1), "30sp", "65dp")
            b.bind(on_press=lambda x, c=ch: self.key(c))
            grid.add_widget(b)
        gl.add_widget(grid)
        enter = btn("ENTER", (.05,.65,.25,1), "32sp", "80dp")
        enter.bind(on_press=lambda x: self.check()); gl.add_widget(enter)
        back = btn("BACK TO MENU", (.25,.25,.25,1), "22sp", "60dp")
        back.bind(on_press=lambda x: self.to_menu()); gl.add_widget(back)
        groot.add_widget(gl); game.add_widget(groot)
        self.manager.add_widget(game)

        # End
        end = Screen(name="end")
        eroot = FloatLayout()
        self.end_img = Image(source="", allow_stretch=True, keep_ratio=False, size_hint=(1,1))
        eroot.add_widget(self.end_img)
        panel = Widget(size_hint=(1, 0.48), pos_hint={"x":0, "y":0})
        with panel.canvas:
            Color(0,0,0,0.72)
            prect = Rectangle(pos=panel.pos, size=panel.size)
        panel.bind(pos=lambda x,v: setattr(prect,"pos",v),
                   size=lambda x,v: setattr(prect,"size",v))
        eroot.add_widget(panel)
        el = BoxLayout(orientation="vertical", padding=25, spacing=12,
                       size_hint=(0.92,0.48), pos_hint={"center_x":0.5,"y":0})
        self.end_title = lbl("", "42sp", (1,.9,.2,1), "62dp"); el.add_widget(self.end_title)
        self.end_msg = lbl("", "24sp", (1,1,1,1), "95dp"); el.add_widget(self.end_msg)
        again = btn("PLAY AGAIN", (.05,.65,.25,1))
        again.bind(on_press=lambda x: self.start(self.max_num, self.max_att)); el.add_widget(again)
        menu_b = btn("BACK TO MENU", (.1,.3,.85,1))
        menu_b.bind(on_press=lambda x: self.to_menu()); el.add_widget(menu_b)
        eroot.add_widget(el); end.add_widget(eroot)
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
            self.show_end("YOU WIN!", "win_logo.jpeg",
                          f"The number was {self.number}\nScore: {score}   Best: {self.best}")
            return
        self.attempts -= 1
        self.att_lbl.text = f"Attempts left: {self.attempts}"
        if self.attempts <= 0:
            if self.lose_snd: self.lose_snd.play()
            self.show_end("YOU LOSE", "lose_logo.jpeg",
                          f"The number was {self.number}\nBest: {self.best}")
            return
        self.msg.text = "Too high!" if guess > self.number else "Too low!"
        self.msg.color = (1,.6,.1,1) if guess > self.number else (.35,.85,1,1)

if __name__ == "__main__":
    Game().run()
