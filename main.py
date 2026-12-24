import random, math
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.graphics import Color, Rectangle, Ellipse, Line, Triangle
from kivy.clock import Clock

class Game(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.label = Label(text='', font_size='30sp', bold=True)
        self.add_widget(self.label)
        self.state = 'menu'
        self.reset()
           Clock.schedule_interval(self.update, 1 / 60)

    def reset(self):
        self.lane = 0; self.x = 0.0; self.fox_x = 0.0
        self.jump = 0.0; self.vy = 0.0; self.t = 0.0
        self.speed = 0.55; self.score = 0; self.carrots = 0
        self.obstacles = []; self.items = []
        self.spawn = 1.0; self.touch = None; self.dead_t = 0.0

    def on_touch_down(self, touch):
        self.touch = (touch.x, touch.y)
        if self.state == 'menu':
            self.state = 'play'
        elif self.state == 'dead' and self.dead_t > 0.8:
            self.reset(); self.state = 'play'
        return True

    def on_touch_up(self, touch):
        if not self.touch or self.state != 'play': return True
        dx = touch.x - self.touch[0]; dy = touch.y - self.touch[1]
        if abs(dx) > 40 and abs(dx) > abs(dy):
            self.lane = max(-1, min(1, self.lane + (1 if dx > 0 else -1)))
        elif dy > 30 or (abs(dx) < 20 and abs(dy) < 20):
            if self.jump == 0: self.vy = 980
        self.touch = None
        return True

    def lane_x(self, lane, z):
        return self.width / 2 + lane * self.width * (0.05 + 0.27 * z)

    def update(self, dt):
        self.t += dt
        if self.state == 'dead':
            self.dead_t += dt
        if self.state == 'play':
            self.speed = min(1.2, self.speed + dt * 0.012)
            self.score += int(dt * 60)
            self.x += (self.lane - self.x) * min(1, dt * 10)
            self.fox_x += (self.x - self.fox_x) * min(1, dt * 4)
            if self.vy != 0 or self.jump > 0:
                self.jump += self.vy * dt; self.vy -= 2600 * dt
                if self.jump <= 0: self.jump = 0; self.vy = 0
            self.spawn -= dt
            if self.spawn <= 0:
                lane = random.choice([-1, 0, 1])
                if random.random() < 0.35:
                    for i in range(3):
                        self.items.append([lane, -i * 0.09])
                else:
                    self.obstacles.append([lane, 0.0])
                self.spawn = random.uniform(0.85, 1.3) / self.speed
            for ob in self.obstacles:
                ob[1] += dt * self.speed * 0.42
                if ob[1] > 0.93 and ob[0] == self.lane and self.jump < 90:
                    self.state = 'dead'; self.dead_t = 0.0
            for it in self.items:
                it[1] += dt * self.speed * 0.42
                if it[1] > 0.9 and it[0] == self.lane and self.jump < 160:
                    it[1] = 9; self.carrots += 1; self.score += 50
            self.obstacles = [o for o in self.obstacles if o[1] < 1.15]
            self.items = [i for i in self.items if i[1] < 1.1]
        self.draw()

    def draw_rabbit(self, x, y, s):
        y += abs(math.sin(self.t * 14)) * s * 0.07
        leg = math.sin(self.t * 14) * s * 0.13
        Color(0.62, 0.52, 0.44)
        Ellipse(pos=(x - s*0.34, y + leg), size=(s*0.26, s*0.34))
        Ellipse(pos=(x + s*0.08, y - leg), size=(s*0.26, s*0.34))
        Color(0.72, 0.62, 0.52)
        Ellipse(pos=(x - s/2, y + s*0.18), size=(s, s*0.92))
        Color(0.78, 0.68, 0.58)
        Ellipse(pos=(x - s*0.31, y + s*0.82), size=(s*0.62, s*0.55))
        sway = math.sin(self.t * 14) * s * 0.05
        Color(0.72, 0.62, 0.52)
        Ellipse(pos=(x - s*0.30 + sway, y + s*1.22), size=(s*0.2, s*0.62))
        Ellipse(pos=(x + s*0.10 - sway, y + s*1.22), size=(s*0.2, s*0.62))
        Color(0.95, 0.75, 0.78)
        Ellipse(pos=(x - s*0.24 + sway, y + s*1.3), size=(s*0.09, s*0.44))
        Ellipse(pos=(x + s*0.16 - sway, y + s*1.3), size=(s*0.09, s*0.44))
        Color(1, 1, 1)
        Ellipse(pos=(x - s*0.15, y + s*0.3), size=(s*0.3, s*0.3))

    def draw_fox(self, x, y, s):
        y += abs(math.sin(self.t * 13 + 1)) * s * 0.05
        leg = math.sin(self.t * 13) * s * 0.14
        Color(0.55, 0.25, 0.1)
        Ellipse(pos=(x - s*0.
