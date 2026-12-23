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
        g = int(self.inp.text); self.tries += 1;
