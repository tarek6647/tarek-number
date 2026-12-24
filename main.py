import random
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.graphics import Color, Rectangle, Ellipse, Line, Triangle
from kivy.clock import Clock
from kivy.core.window import Window

class Game(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.label = Label(text='', font_size='30sp', bold=True)
        self.add_widget(self.label)
        self.state = 'menu'
        self.reset()
        Clock.schedule_interval(self.update, 1 / 60)

    def reset(self):
        self.lane = 1
        self.rabbit_x = 0.5
        self.jump = 0.0
        self.vy = 0.0
        self.jumps = 0
        self.t = 0.0
        self.speed = 0.45
        self.score = 0
        self.carrots = 0
        self.obstacles = []
        self.items = []
        self.spawn = 1.0
        self.dead_t = 0.0

    def on_touch_down(self, touch):
        if self.state == 'menu':
            self.reset()
            self.state = 'play'
            return True
        if self.state == 'dead':
            if self.dead_t > 0.5:
                self.state = 'menu'
            return True
        if touch.x < self.width * 0.33:
            self.lane = max(0, self.lane - 1)
        elif touch.x > self.width * 0.66:
            self.lane = min(2, self.lane + 1)
        else:
            if self.jumps < 2:
                self.vy = 2.6
                self.jumps += 1
        return True

    def update(self, dt):
        if self.state == 'play':
            self.t += dt
            self.speed = 0.45 + self.t * 0.008
            target = [0.25, 0.5, 0.75][self.lane]
            self.rabbit_x += (target - self.rabbit_x) * min(1, dt * 12)
            if self.jumps > 0:
                self.jump += self.vy * dt
                self.vy -= 7.5 * dt
                if self.jump <= 0:
                    self.jump = 0.0
                    self.vy = 0.0
                    self.jumps = 0
            self.spawn -= dt
            if self.spawn <= 0:
                self.spawn = random.uniform(0.8, 1.4)
                lane = random.randint(0, 2)
                if random.random() < 0.3:
                    self.items.append([lane, 1.05])
                else:
                    self.obstacles.append([lane, 1.05])
            for ob in self.obstacles:
                ob[1] -= self.speed * dt
            for it in self.items:
                it[1] -= self.speed * dt
            self.obstacles = [o for o in self.obstacles if o[1] > -0.1]
            self.items = [i for i in self.items if i[1] > -0.1]
            for ob in self.obstacles:
                if ob[0] == self.lane and 0.12 < ob[1] < 0.22 and self.jump < 0.25:
                    self.state = 'dead'
                    self.dead_t = 0.0
            for it in list(self.items):
                if it[0] == self.lane and 0.12 < it[1] < 0.24:
                    self.items.remove(it)
                    self.carrots += 1
                    self.score += 10
            self.score = int(self.t * 10) + self.carrots * 10
        elif self.state == 'dead':
            self.dead_t += dt
        self.draw()

    def draw(self):
        w, h = self.width, self.height
        self.canvas.clear()
        with self.canvas:
            Color(0.45, 0.75, 0.95)
            Rectangle(pos=(0, 0), size=(w, h))
            Color(0.35, 0.75, 0.35)
            Rectangle(pos=(0, 0), size=(w, h * 0.85))
            Color(1, 1, 1, 0.7)
            for x in (0.375, 0.625):
                Line(points=[w * x, 0, w * x, h * 0.85], width=2)
            for lane, y in self.items:
                cx = w * [0.25, 0.5, 0.75][lane]
                cy = h * y
                Color(1, 0.5, 0)
                Triangle(points=[cx - 12, cy + 18, cx + 12, cy + 18, cx, cy - 24])
                Color(0.1, 0.7, 0.1)
                Ellipse(pos=(cx - 14, cy + 14), size=(28, 16))
            for lane, y in self.obstacles:
                cx = w * [0.25, 0.5, 0.75][lane]
                cy = h * y
                Color(0.45, 0.3, 0.15)
                Rectangle(pos=(cx - 35, cy - 25), size=(70, 50))
                Color(0.6, 0.4, 0.2)
                Line(rectangle=(cx - 35, cy - 25, 70, 50), width=3)
            rx = w * self.rabbit_x
            ry = h * 0.16 + self.jump * h * 0.22
            scale = 1 + self.jump * 0.25
            Color(0, 0, 0, 0.25)
            Ellipse(pos=(rx - 35, h * 0.13), size=(70, 18))
            Color(1, 1, 1)
            Ellipse(pos=(rx - 30 * scale, ry), size=(60 * scale, 55 * scale))
            Ellipse(pos=(rx - 24 * scale, ry + 42 * scale), size=(48 * scale, 45 * scale))
            Ellipse(pos=(rx - 22 * scale, ry + 78 * scale), size=(16 * scale, 55 * scale))
            Ellipse(pos=(rx + 6 * scale, ry + 78 * scale), size=(16 * scale, 55 * scale))
            Color(1, 0.65, 0.75)
            Ellipse(pos=(rx - 18 * scale, ry + 86 * scale), size=(8 * scale, 38 * scale))
            Ellipse(pos=(rx + 10 * scale, ry + 86 * scale), size=(8 * scale, 38 * scale))
            Color(0, 0, 0)
            Ellipse(pos=(rx - 14 * scale, ry + 62 * scale), size=(8 * scale, 10 * scale))
            Ellipse(pos=(rx + 7 * scale, ry + 62 * scale), size=(8 * scale, 10 * scale))
            Color(1, 0.45, 0.6)
            Ellipse(pos=(rx - 5 * scale, ry + 52 * scale), size=(10 * scale, 8 * scale))
        self.label.size = (w, h)
        self.label.pos = (0, 0)
        if self.state == 'menu':
            self.label.text = 'RABBIT RUN\n\nTap to start\nLeft / Right: move\nMiddle: jump x2'
        elif self.state == 'dead':
            self.label.text = 'GAME OVER\nScore: %d\nCarrots: %d\n\nTap' % (self.score, self.carrots)
        else:
            self.label.text = 'Score: %d   Carrots: %d' % (self.score, self.carrots)
            self.label.valign = 'top'
            self.label.halign = 'center'
        if self.state != 'play':
            self.label.valign = 'middle'
            self.label.halign = 'center'

class RabbitApp(App):
    def build(self):
        return Game()

if __name__ == '__main__':
    RabbitApp().run()
