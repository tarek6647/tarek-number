from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.core.image import Image as CoreImage
from kivy.graphics.texture import Texture
from kivy.graphics import Color, Rectangle, Ellipse, Triangle
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
import random, math, wave, struct, os

def make_tone(name, notes, dur=0.22):
    if os.path.exists(name):
        return SoundLoader.load(name)
    sr = 22050
    frames = b""
    for f in notes:
        n = int(sr * dur)
        for i in range(n):
            v = int(12000 * math.sin(2 * math.pi * f * i / sr) * (1 - i / n))
            frames += struct.pack("<h", v)
    w = wave.open(name, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(frames); w.close()
    return SoundLoader.load(name)

def clean_texture(path):
    tex = CoreImage(path).texture
    w, h = tex.size
    data = bytearray(tex.pixels)
    for i in range(0, len(data), 4):
        if data[i] > 232 and data[i+1] > 232 and data[i+2] > 232:
            data[i+3] = 0
    t = Texture.create(size=(w, h))
    t.blit_buffer(bytes(data), colorfmt="rgba", bufferfmt="ubyte")
    t.flip_vertical()
    return t

class Menu(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = BoxLayout(orientation="vertical", padding=20, spacing=15)
        if os.path.exists("icon2.jpeg"):
            lay.add_widget(Image(source="icon2.jpeg"))
        lay.add_widget(Label(text="MARO GAMES", font_size=42, bold=True))
        b1 = Button(text="Number Game", font_size=30)
        b1.bind(on_press=lambda x: setattr(self.manager, "current", "guess"))
        b2 = Button(text="Rabbit Run", font_size=30)
        b2.bind(on_press=lambda x: setattr(self.manager, "current", "rabbit"))
        lay.add_widget(b1); lay.add_widget(b2)
        self.add_widget(lay)

class Guess(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.music = make_tone("music.wav", [523, 659, 784, 659])
        lay = BoxLayout(orientation="vertical", padding=20, spacing=12)
        self.msg = Label(text="Guess a number from 1 to 100", font_size=28)
        self.inp = TextInput(multiline=False, input_filter="int", font_size=32, halign="center")
        b = Button(text="Guess", font_size=30); b.bind(on_press=self.check)
        back = Button(text="Back", font_size=24)
        back.bind(on_press=lambda x: setattr(self.manager, "current", "menu"))
        for w in [self.msg, self.inp, b, back]:
            lay.add_widget(w)
        self.add_widget(lay)
        self.reset()
    def reset(self):
        self.secret = random.randint(1, 100); self.tries = 0
    def on_enter(self):
        if self.music:
            self.music.loop = True; self.music.play()
    def on_leave(self):
        if self.music: self.music.stop()
    def check(self, x):
        if not self.inp.text: return
        g = int(self.inp.text); self.tries += 1; self.inp.text = ""
        if g < self.secret: self.msg.text = "Too small! Try bigger"
        elif g > self.secret: self.msg.text = "Too big! Try smaller"
        else:
            self.msg.text = f"YOU WIN in {self.tries} tries!"
            self.reset()

class RabbitGame(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.music = make_tone("rabbit_music.wav",
            [659,784,988,784,880,988,1175,988,659,784,988,1319,1175,988,880,784], 0.14)
        self.jump_s = make_tone("jump.wav", [500, 800, 1100], 0.07)
        self.hit_s = make_tone("hit.wav", [300, 200, 120], 0.15)
        self.rabbit = Image(source="rabbit3d.png", size_hint=(None, None))
        self.fox = Image(size_hint=(None, None))
        try:
            self.fox.texture = clean_texture("fox3d.jpeg")
        except Exception:
            self.fox.source = "fox3d.jpeg"
        self.label = Label(text="TAP TO START", font_size=40, bold=True, color=(1,0.2,0.2,1))
        self.score_l = Label(text="Score: 0  Carrots: 0", font_size=26, bold=True, color=(0,0,0,1))
        self.add_widget(self.rabbit); self.add_widget(self.fox)
        self.add_widget(self.label); self.add_widget(self.score_l)
        self.reset()
        Clock.schedule_interval(self.update, 1/60)
    def reset(self):
        self.state = "ready"; self.ry = 0; self.vy = 0; self.dead = False
        self.fox_gap = 260; self.score = 0; self.carrots = 0
        self.cars = []; self.carrots_list = []; self.timer = 0; self.speed = 6
        self.label.text = "TAP TO START"
    def on_touch_down(self, touch):
        if self.state == "ready":
            self.state = "play"; self.label.text = ""
            if self.music:
                self.music.loop = True; self.music.play()
        elif self.state == "play" and self.ry == 0:
            self.vy = 17
            if self.jump_s: self.jump_s.play()
        elif self.state == "over":
            self.reset()
        return True
    def update(self, dt):
        w, h = self.width, self.height
        ground = h * 0.22
        if self.state == "play":
            self.timer += 1; self.score += 1
            self.speed = 6 + self.score / 900
            self.ry += self.vy; self.vy -= 0.9
            if self.ry < 0: self.ry = 0; self.vy = 0
            self.fox_gap = min(260, self.fox_gap + 0.35)
            if self.timer % 110 == 0:
                self.cars.append([w + 50, random.choice([(1,0.2,0.2),(0.2,0.4,1),(1,0.7,0)])])
            if self.timer % 170 == 0:
                self.carrots_list.append([w + 50, ground + random.choice([90, 170, 250])])
            rx = w * 0.38
            for c in self.cars:
                c[0] -= self.speed
                if abs(c[0] - rx) < 75 and self.ry < 85:
                    self.dead = True; self.state = "over"; self.label.text = "CRASH!\nTAP TO PLAY AGAIN"; self.music.stop() if self.music else None                     
                    if self.fox_gap <= 55:
                        self.state = "over"; self.label.text = "FOX GOT YOU!\nTAP TO PLAY AGAIN"
                        if self.music: self.music.stop()
            for c in self.carrots_list:
                c[0] -= self.speed
                if abs(c[0] - rx) < 70 and abs((ground + self.ry + 70) - c[1]) < 90:
                    c[0] = -300; self.carrots += 1; self.score += 100
            self.cars = [c for c in self.cars if c[0] > -220]
            self.carrots_list = [c for c in self.carrots_list if c[0] > -100]
        self.draw(w, h, ground)
    def draw(self, w, h, ground):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(0.45, 0.8, 1); Rectangle(pos=(0,0), size=(w,h))
            Color(1, 0.9, 0.2); Ellipse(pos=(w-130, h-140), size=(90,90))
            Color(1,1,1)
            for i in range(3):
                x = (i*350 - (self.score*1.5) % 1050)
                Ellipse(pos=(x, h-150-i*35), size=(150,55))
            Color(0.25,0.75,0.3); Rectangle(pos=(0,ground-25), size=(w,25))
            Color(0.25,0.25,0.25); Rectangle(pos=(0,0), size=(w,ground-25))
            Color(1,1,1)
            for i in range(8):
                x = i*160 - (self.score*6) % 160
                Rectangle(pos=(x, ground-70), size=(80,10))
            for x, col in self.cars:
                Color(*col); Rectangle(pos=(x-75, ground), size=(150,55))
                Rectangle(pos=(x-45, ground+55), size=(90,42))
                Color(0.7,0.9,1); Rectangle(pos=(x-38, ground+62), size=(32,30))
                Rectangle(pos=(x+8, ground+62), size=(32,30))
                Color(0,0,0)
                Ellipse(pos=(x-58, ground-22), size=(42,42))
                Ellipse(pos=(x+18, ground-22), size=(42,42))
            for x, y in self.carrots_list:
                Color(1,0.5,0); Triangle(points=[x-18,y+25,x+18,y+25,x,y-45])
                Color(0,0.8,0); Triangle(points=[x-14,y+25,x,y+55,x+14,y+25])
        rx = w * 0.38
        self.rabbit.size = (220,80) if self.dead else ((190,150) if self.timer%12<6 else (150,190)); self.rabbit.pos = (rx-110, ground-5) if self.dead else (rx-85, ground + self.ry + (22 if self.timer%12<6 else 0))
        self.fox.size = (205,150) if (self.timer+6)%12<6 else (175,190); self.fox.pos = (rx - self.fox_gap - 95, ground + (18 if (self.timer+6)%12<6 else 0))
        self.label.size = (w, 160); self.label.pos = (0, h*0.62)
        self.score_l.size = (w, 50); self.score_l.pos = (0, h-60)
        self.score_l.text = f"Score: {self.score}   Carrots: {self.carrots}"

class Rabbit(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = BoxLayout(orientation="vertical")
        self.game = RabbitGame()
        back = Button(text="Back", size_hint_y=0.08, font_size=24)
        back.bind(on_press=self.go_back)
        lay.add_widget(self.game); lay.add_widget(back)
        self.add_widget(lay)
    def go_back(self, x):
        if self.game.music: self.game.music.stop()
        self.game.reset()
        self.manager.current = "menu"

class MaroApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(Menu(name="menu"))
        sm.add_widget(Guess(name="guess"))
        sm.add_widget(Rabbit(name="rabbit"))
        return RabbitGame()

MaroApp().run()
