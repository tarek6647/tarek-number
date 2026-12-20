import random
import os
import math
import wave
import struct

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.image import Image
from kivy.core.audio import SoundLoader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def btn(text, font_size, color, height):
    return Button(text=text, font_size=font_size, background_normal="", background_color=color, size_hint=(1, None), height=height)

def find_file(names):
    folders = [BASE_DIR, "/storage/emulated/0", "/sdcard"]
    for name in names:
        for folder in folders:
            path = os.path.join(folder, name)
            if os.path.exists(path):
                return path
    return None

def make_crowd_sound():
    path = os.path.join(BASE_DIR, "crowd_soft2.wav")
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return path
    random.seed(11)
    sample_rate = 44100
    seconds = 5.0
    total = int(sample_rate * seconds)
    left = [0.0] * total
    right = [0.0] * total
    low_l = 0.0
    low_r = 0.0
    for i in range(total):
        t = i / sample_rate
        envelope = min(1.0, t / 0.8) * min(1.0, (seconds - t) / 1.4)
        swell = 0.8 + 0.2 * math.sin(2 * math.pi * 0.35 * t)
        noise_l = random.uniform(-1, 1)
        noise_r = random.uniform(-1, 1)
        low_l = low_l * 0.92 + noise_l * 0.08 
        low_r = low_r * 0.92 + noise_r * 0.08
        left[i] += (low_l * 0.22 + noise_l * 0.03) * envelope * swell
        right[i] += (low_r * 0.22 + noise_r * 0.03) * envelope * swell
    for _ in range(60):
        start = random.randint(0, total - 9000)
        strength = random.uniform(0.08, 0.2)
        pan = random.uniform(0.25, 0.95)
        length = random.randint(1800, 3600)
        previous = 0.0
        for j in range(length):
            decay = math.exp(-j / 520)
            noise = random.uniform(-1, 1)
            clap = (noise - previous * 0.7) * strength * decay
            previous = noise
            left[start + j] += clap * pan
            right[start + j] += clap * (1.2 - pan)
    for start_time, frequency in [(0.1, 523), (0.4, 659), (0.7, 784)]:
        start = int(start_time * sample_rate)
        length = int(0.55 * sample_rate)
        for j in range(length):
            t = j / sample_rate
            envelope = math.sin(math.pi * j / length)
            whistle = 0.035 * envelope * math.sin(2 * math.pi * (frequency + 120 * math.sin(2 * math.pi * 10 * t)) * t)
            left[start + j] += whistle
            right[start + j] += whistle
    peak = max(max(abs(s) for s in left), max(abs(s) for s in right)) or 1
    try:
        with wave.open(path, "w") as f:
            f.setnchannels(2)
            f.setsampwidth(2)
            f.setframerate(sample_rate)
            frames = bytearray()
            for l_value, r_value in zip(left, right):
                frames += struct.pack("<hh", int(26000 * l_value / peak), int(26000 * r_value / peak))
            f.writeframes(bytes(frames))
        return path
    except Exception:
        return None

def make_lose_sound(notes=None, filename="lose_clear.wav"):
    path = os.path.join(BASE_DIR, filename)
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return path
    sample_rate = 44100
    notes = notes or [(392.00, 0.35), (369.99, 0.35), (349.23, 0.35), (311.13, 0.80)]
    try:
        with wave.open(path, "w") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(sample_rate)
            frames = bytearray()
            for frequency, duration in notes:
                count = int(sample_rate * duration)
                for i in range(count):
                    t = i / sample_rate
                    envelope = min(1.0, i / 2000) * min(1.0, (count - i) / 6000)
                    value = math.sin(2 * math.pi * frequency * t)
                    value += 0.4 * math.sin(2 * math.pi * frequency * 2 * t)
                    value += 0.15 * math.sin(2 * math.pi * frequency * 3 * t)
                    frames += struct.pack("<h", int(22000 * envelope * value / 1.55))
            f.writeframes(bytes(frames))
        return path
    except Exception:
        return None
        
class NumberGame(App):
    def build(self):
        self.manager = ScreenManager()
        self.max_num = 10
        self.max_attempts = 5
        self.attempts_left = 5
        self.secret = random.randint(1, 10)
        self.current_sound = None
        self.win_logo = find_file(["win_logo.jpeg", "win_logo.jpg", "win_logo.png"])
        self.lose_logo = find_file(["lose_logo.jpeg", "lose_logo.jpg", "lose_logo.png"])
        self.win_file = make_crowd_sound()
        self.lose_file = make_lose_sound()
        self.start_file = make_lose_sound([(523.25, 0.18), (659.25, 0.18), (783.99, 0.18), (1046.50, 0.40)], "start_music.wav")
        self.manager.add_widget(self.make_menu())
        self.manager.add_widget(self.make_game())
        self.play(self.start_file)
        return self.manager

    def play(self, filename):
        if not filename:
            return
        if not os.path.isabs(filename):
            filename = os.path.join(BASE_DIR, filename)
        if os.path.exists(filename):
            sound = SoundLoader.load(filename)
            if sound:
                self.current_sound = sound
                sound.volume = 1
                sound.play()

    def show_logo(self, path):
        if path:
            self.result_image.source = path
            self.result_image.reload()
            self.result_image.height = "220dp"
            self.result_image.opacity = 1

    def hide_logo(self):
        self.result_image.height = "1dp"
        self.result_image.opacity = 0

    def start_level(self, max_num, max_attempts):
        self.play("wrong.wav")
        self.max_num = max_num
        self.max_attempts = max_attempts
        self.attempts_left = max_attempts
        self.secret = random.randint(1, max_num)
        self.title_label.text = f"Guess a number from 1 to {max_num}"
        self.info_label.text = f"Attempts left: {self.attempts_left}"
        self.guess_input.text = ""
        self.guess_input.disabled = False
        self.check_b.disabled = False
        self.hide_logo()
        self.manager.current = "game"

    def make_menu(self):
        screen = Screen(name="menu")
        layout = BoxLayout(orientation="vertical", padding=25, spacing=15)
        play_b = btn("PLAY", "28sp", (0.15, 0.75, 0.35, 1), "70dp")
        play_b.bind(on_press=lambda x: self.start_level(10, 5))
        easy_b = btn("EASY 1-10", "24sp", (0.15, 0.75, 0.35, 1), "55dp")
        easy_b.bind(on_press=lambda x: self.start_level(10, 5))
        med_b = btn("MEDIUM 1-50", "24sp", (0.95, 0.65, 0.1, 1), "55dp")
        med_b.bind(on_press=lambda x: self.start_level(50, 7))
        hard_b = btn("HARD 1-100", "24sp", (0.85, 0.25, 0.25, 1), "55dp")
        hard_b.bind(on_press=lambda x: self.start_level(100, 10))
        test_b = btn("TEST CROWD", "22sp", (0.2, 0.5, 0.9, 1), "55dp")
        test_b.bind(on_press=lambda x: self.play(self.win_file))
        test_lose_b = btn("TEST LOSE", "22sp", (0.55, 0.3, 0.75, 1), "55dp")
        test_lose_b.bind(on_press=lambda x: self.play(self.lose_file))
        exit_b = btn("EXIT", "24sp", (0.85, 0.25, 0.25, 1), "60dp")
        exit_b.bind(on_press=lambda x: self.stop())
        logo = find_file(["logo.jpeg", "logo.jpg", "logo.png"])
        if logo:
            layout.add_widget(Image(source=logo, size_hint=(1, None), height="300dp", allow_stretch=True, keep_ratio=True))
        layout.add_widget(play_b)
        layout.add_widget(easy_b)
        layout.add_widget(med_b)
        layout.add_widget(hard_b)
        layout.add_widget(test_b)
        layout.add_widget(test_lose_b)
        layout.add_widget(exit_b)
        screen.add_widget(layout)
        return screen

    def make_game(self):
        screen = Screen(name="game")
        layout = BoxLayout(orientation="vertical", padding=25, spacing=15)
        self.result_image = Image(size_hint=(1, None), height="1dp", opacity=0, allow_stretch=True, keep_ratio=True)
        self.title_label = Label(text="Guess a number", font_size="28sp", size_hint=(1, None), height="45dp")
        self.info_label = Label(text="", font_size="22sp", size_hint=(1, None), height="40dp")
        self.guess_input = TextInput(hint_text="Write your guess", multiline=False, input_filter="int", font_size="28sp", size_hint=(1, None), height="70dp")
        self.check_b = btn("CHECK", "26sp", (0.15, 0.75, 0.35, 1), "65dp")
        self.check_b.bind(on_press=lambda x: self.check_guess())
        again_b = btn("PLAY AGAIN", "22sp", (0.95, 0.65, 0.1, 1), "55dp")
        again_b.bind(on_press=lambda x: self.start_level(self.max_num, self.max_attempts))
        back_b = btn("BACK TO MENU", "22sp", (0.3, 0.3, 0.3, 1), "55dp")
        back_b.bind(on_press=lambda x: setattr(self.manager, "current", "menu"))
        layout.add_widget(Label(text=""))
        layout.add_widget(self.result_image)
        layout.add_widget(self.title_label)
        layout.add_widget(self.info_label)
        layout.add_widget(self.guess_input)
        layout.add_widget(self.check_b)
        layout.add_widget(again_b)
        layout.add_widget(back_b)
        layout.add_widget(Label(text=""))
        screen.add_widget(layout)
        return screen

    def check_guess(self):
        text = self.guess_input.text.strip()
        if not text:
            self.info_label.text = "Write a number first"
            return
        guess = int(text)
        if guess < 1 or guess > self.max_num:
            self.info_label.text = f"Write a number from 1 to {self.max_num}"
            return
        self.attempts_left -= 1
        if guess == self.secret:
            self.play(self.win_file)
            self.show_logo(self.win_logo)
            self.info_label.text = "Correct! You win!"
            self.guess_input.disabled = True
            self.check_b.disabled = True
        elif self.attempts_left <= 0:
            self.play(self.lose_file)
            self.show_logo(self.lose_logo)
            self.info_label.text = f"Game over! The number was {self.secret}"
            self.guess_input.disabled = True
            self.check_b.disabled = True
        elif guess < self.secret:
            self.play("wrong.wav")
            self.info_label.text = f"Too low! Attempts left: {self.attempts_left}"
        else:
            self.play("wrong.wav")
            self.info_label.text = f"Too high! Attempts left: {self.attempts_left}"
        self.guess_input.text = ""

if __name__ == "__main__":
    NumberGame().run()
