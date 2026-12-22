import os, random, math, wave, struct
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.graphics import Color, RoundedRectangle
from kivy.animation import Animation

BG='bg.png.jpeg'
def make_music():
    p='music.wav'
    if os.path.exists(p): return p
    notes=[523,659,784,1047,784,659,587,784]
    w=wave.open(p,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
    for n in notes:
        for i in range(11025):
            v=int(9000*math.sin(2*math.pi*n*i/44100)*(1-i/11025))
            w.writeframes(struct.pack('<h',v))
    w.close(); return p

class RButton(Button):
    def __init__(self,color,**k):
        super().__init__(**k); self.background_normal=''; self.background_color=(0,0,0,0)
        self.bold=True; self.font_size='24sp'; self.col=color
        with self.canvas.before:
            Color(*color); self.rect=RoundedRectangle(pos=self.pos,size=self.size,radius=[35])
            Color(1,1,1,0.25); self.shine=RoundedRectangle(pos=self.pos,size=self.size,radius=[35])
        self.bind(pos=self.upd,size=self.upd)
    def upd(self,*a):
        self.rect.pos=self.pos; self.rect.size=self.size
        self.shine.pos=(self.x+10,self.top-self.height*0.45); self.shine.size=(self.width-20,self.height*0.35)

def bg_layout():
    f=FloatLayout()
    if os.path.exists(BG):
        f.add_widget(Image(source=BG,allow_stretch=True,keep_ratio=False,size_hint=(1,1)))
    return f

class Splash(Screen):
    def on_enter(self):
        self.clear_widgets(); f=bg_layout()
        l=Label(text='Tarek',font_size='70sp',bold=True,color=(1,1,0,1),size_hint=(1,0.3),pos_hint={'center_x':0.5,'center_y':0.72})
        f.add_widget(l); self.add_widget(f)
        a=Animation(font_size=90,duration=0.6)+Animation(font_size=70,duration=0.6); a.repeat=True; a.start(l)
        Clock.schedule_once(lambda dt:setattr(self.manager,'current','menu'),3)

class Menu(Screen):
    def on_enter(self):
        self.clear_widgets(); f=bg_layout()
        box=BoxLayout(orientation='vertical',spacing=18,padding=35,size_hint=(1,0.52),pos_hint={'center_x':0.5,'y':0.03})
        best=0
        if os.path.exists('best.txt'):
            try: best=int(open('best.txt').read())
            except: pass
        box.add_widget(Label(text=f'BEST SCORE: {best}',font_size='26sp',bold=True))
        for t,m,c in [('EASY  1-10',10,(0,0.8,0,1)),('MEDIUM  1-50',50,(1,0.55,0,1)),('HARD  1-100',100,(0.9,0,0,1))]:
            b=RButton(c,text=t); b.bind(on_press=lambda x,m=m:self.start(m)); box.add_widget(b)
        f.add_widget(box); self.add_widget(f)
    def start(self,m):
        g=self.manager.get_screen('game'); g.setup(m); self.manager.current='game'

class Game(Screen):
    def setup(self,m):
        self.maxn=m; self.secret=random.randint(1,m); self.tries=0; self.score=100
        self.clear_widgets(); f=bg_layout()
        box=BoxLayout(orientation='vertical',spacing=15,padding=35,size_hint=(1,0.62),pos_hint={'center_x':0.5,'y':0.03})
        self.msg=Label(text=f'Guess 1 - {m}',font_size='30sp',bold=True)
        self.info=Label(text='Score: 100',font_size='22sp',bold=True)
        self.inp=TextInput(hint_text='Number',input_filter='int',multiline=False,font_size='30sp',halign='center',size_hint=(1,0.55))
        b=RButton((0,0.6,1,1),text='CHECK'); b.bind(on_press=self.check)
        back=RButton((0.5,0,0.8,1),text='BACK'); back.bind(on_press=lambda x:setattr(self.manager,'current','menu'))
        for w in [self.msg,self.info,self.inp,b,back]: box.add_widget(w)
        f.add_widget(box); self.add_widget(f)
    def check(self,*a):
        if not self.inp.text: return
        n=int(self.inp.text); self.inp.text=''; self.tries+=1
        if n==self.secret:
            self.msg.text=f'WINNER! {self.secret}'
            best=0
            if os.path.exists('best.txt'):
                try: best=int(open('best.txt').read())
                except: pass
            if self.score>best: open('best.txt','w').write(str(self.score))
        elif n<self.secret:
            self.msg.text='Too Low - Go Higher'; self.score=max(0,self.score-10)
        else:
            self.msg.text='Too High - Go Lower'; self.score=max(0,self.score-10)
        self.info.text=f'Tries: {self.tries}   Score: {self.score}'

class TarekApp(App):
    def build(self):
        try:
            s=SoundLoader.load(make_music())
            if s: s.loop=True; s.play()
        except: pass
        sm=ScreenManager(); sm.add_widget(Splash(name='splash')); sm.add_widget(Menu(name='menu')); sm.add_widget(Game(name='game'))
        return sm
if __name__=='__main__': TarekApp().run()
