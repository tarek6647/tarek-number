import os, random, math, wave, struct
from kivy.app import App
from kivy.core.window import Window
from kivy.core.image import Image as CoreImage
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.graphics import Color, Rectangle

Window.softinput_mode='below_target'
SOUNDS={}; MUSIC_ON=True
def make_wav(p,notes,dur=14000):
    if os.path.exists(p): return p
    w=wave.open(p,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
    for n in notes:
        for i in range(dur):
            v=int(6000*math.sin(2*math.pi*n*i/44100)*(1-i/dur))
            w.writeframes(struct.pack('<h',v))
    w.close(); return p
def play(p,notes,loop=False,dur=14000):
    try:
        if p not in SOUNDS:
            SOUNDS[p]=SoundLoader.load(make_wav(p,notes,dur))
        s=SOUNDS[p]
        if s:
            s.loop=loop; s.volume=1; s.seek(0); s.play(); return s
    except: pass
def stop(p):
    try:
        if p in SOUNDS and SOUNDS[p]: SOUNDS[p].stop()
    except: pass
def click(*a): play('click3.wav',[1100,1500],dur=6000)
def game_music():
    if MUSIC_ON:
        play('music.wav',[523,659,784,1047,784,659,587,784],loop=True)
    else:
        stop('music.wav')

def btn(text,color):
    b=Button(text=text,background_normal='',background_color=color,bold=True,font_size='24sp',color=(1,1,1,1))
    b.bind(on_press=click)
    return b

def best_score(new=None):
    b=0
    if os.path.exists('best.txt'):
        try: b=int(open('best.txt').read())
        except: pass
    if new is not None and new>b:
        b=new; open('best.txt','w').write(str(b))
    return b

class Shade(Widget):
    def __init__(self,alpha=0.35,**k):
        super().__init__(**k)
        with self.canvas:
            Color(0.05,0,0.25,alpha); self.r=Rectangle(pos=self.pos,size=self.size)
        self.bind(pos=self.upd,size=self.upd)
    def upd(self,*a): self.r.pos=self.pos; self.r.size=self.size

class TarekImg(Widget):
    def __init__(self,**k):
        super().__init__(**k)
        tex=None
        if os.path.exists('bg.png.jpeg'):
            t=CoreImage('bg.png.jpeg').texture
            tex=t.get_region(int(t.width*0.37),int(t.height*0.65),int(t.width*0.26),int(t.height*0.14))
        with self.canvas:
            Color(1,1,1,1); self.r=Rectangle(pos=self.pos,size=self.size,texture=tex)
        self.bind(pos=self.upd,size=self.upd)
    def upd(self,*a): self.r.pos=self.pos; self.r.size=self.size

def bg_layout(src='background.jpeg',shade=True):
    f=FloatLayout()
    if os.path.exists(src):
        f.add_widget(Image(source=src,allow_stretch=True,keep_ratio=False,size_hint=(1,1)))
    if shade: f.add_widget(Shade(size_hint=(1,1)))
    return f

class Splash(Screen):
    def on_enter(self):
        self.clear_widgets(); self.add_widget(bg_layout('splash.jpeg',shade=False))
        play('intro3.wav',[523,659,784,1047,1319,1047,784,880,1047,1175,1319,1568,1319,1047,880,784,659,784,1047,1319],dur=14000)
        Clock.schedule_once(lambda dt:setattr(self.manager,'current','menu'),6)
    def on_leave(self):
        stop('intro3.wav')

class Menu(Screen):
    def on_enter(self):
        stop('music.wav')
        self.clear_widgets(); f=bg_layout()
        f.add_widget(Label(text='GUESS THE NUMBER',font_size='32sp',bold=True,color=(1,0.85,0,1),size_hint=(1,0.08),pos_hint={'center_x':0.5,'center_y':0.93}))
        f.add_widget(TarekImg(size_hint=(0.55,0.11),pos_hint={'center_x':0.5,'center_y':0.82}))
        box=BoxLayout(orientation='vertical',spacing=12,padding=35,size_hint=(1,0.62),pos_hint={'center_x':0.5,'y':0.02})
        box.add_widget(Label(text=f'BEST SCORE: {best_score()}',font_size='24sp',bold=True))
        for t,m,c in [('EASY  1-10',10,(0,0.75,0.25,1)),('MEDIUM  1-50',50,(1,0.55,0,1)),('HARD  1-100',100,(0.9,0.1,0.1,1))]:
            b=btn(t,c); b.bind(on_press=lambda x,m=m:self.start(m)); box.add_widget(b)
        s=btn('SETTINGS',(0.5,0,0.8,1)); s.bind(on_press=lambda x:setattr(self.manager,'current','settings')); box.add_widget(s)
        e=btn('EXIT',(0.3,0.3,0.3,1)); e.bind(on_press=lambda x:App.get_running_app().stop()); box.add_widget(e)
        f.add_widget(box); self.add_widget(f)
    def start(self,m):
        g=self.manager.get_screen('game'); g.setup(m); self.manager.current='game'

class Settings(Screen):
    def on_enter(self):
        self.clear_widgets(); f=bg_layout()
        f.add_widget(Label(text='SETTINGS',font_size='38sp',bold=True,color=(1,0.85,0,1),size_hint=(1,0.1),pos_hint={'center_x':0.5,'center_y':0.88}))
        f.add_widget(TarekImg(size_hint=(0.55,0.11),pos_hint={'center_x':0.5,'center_y':0.76}))
        box=BoxLayout(orientation='vertical',spacing=16,padding=35,size_hint=(1,0.42),pos_hint={'center_x':0.5,'y':0.08})
        self.music_btn=btn('',(0,0.75,0.25,1)); self.music_btn.bind(on_press=self.toggle); box.add_widget(self.music_btn)
        b=btn('BACK',(0.1,0.35,1,1)); b.bind(on_press=lambda x:setattr(self.manager,'current','menu')); box.add_widget(b)
        f.add_widget(box); self.add_widget(f); self.refresh()
    def refresh(self):
        self.music_btn.text='MUSIC: ON' if MUSIC_ON else 'MUSIC: OFF'
        self.music_btn.background_color=(0,0.75,0.25,1) if MUSIC_ON else (0.9,0.1,0.1,1)
    def toggle(self,*a):
        global MUSIC_ON
        MUSIC_ON=not MUSIC_ON
        if not MUSIC_ON: stop('music.wav')
        self.refresh()

class Game(Screen):
    def setup(self,m):
        self.maxn=m; self.secret=random.randint(1,m); self.tries=0; self.score=100
        game_music()
        self.clear_widgets(); f=bg_layout()
        f.add_widget(TarekImg(size_hint=(0.5,0.10),pos_hint={'center_x':0.5,'center_y':0.90}))
        self.msg=Label(text=f'Guess 1 - {m}',font_size='30sp',bold=True,size_hint=(1,0.08),pos_hint={'center_x':0.5,'center_y':0.78})
        self.info=Label(text='Score: 100',font_size='22sp',bold=True,size_hint=(1,0.06),pos_hint={'center_x':0.5,'center_y':0.71})
        self.inp=TextInput(hint_text='Number',input_filter='int',multiline=False,font_size='30sp',halign='center',size_hint=(0.86,0.09),pos_hint={'center_x':0.5,'center_y':0.62})
        self.inp.bind(text=lambda i,v:click('click'));b=btn('CHECK',(0,0.6,1,1)); b.size_hint=(0.86,0.09); b.pos_hint={'center_x':0.5,'center_y':0.51}; b.bind(on_press=self.check)
        back=btn('BACK',(0.5,0,0.8,1)); back.size_hint=(0.86,0.09); back.pos_hint={'center_x':0.5,'center_y':0.40}
        back.bind(on_press=lambda x:setattr(self.manager,'current','menu'))
        for w in [self.msg,self.info,self.inp,b,back]: f.add_widget(w)
        self.add_widget(f)
    def check(self,*a):
        if not self.inp.text: return
        n=int(self.inp.text); self.inp.text=''; self.tries+=1
        if n==self.secret:
            stop('music.wav'); play('win2.wav',[523,659,784,1047,784,1319])
            r=self.manager.get_screen('result'); r.setup(True,self.secret,self.score,self.maxn); self.manager.current='result'; return
        self.score=max(0,self.score-10)
        if self.score==0 or self.tries>={10:3,50:5,100:7}[self.maxn]:
            stop('music.wav'); play('lose2.wav',[392,330,262,196])
            r=self.manager.get_screen('result'); r.setup(False,self.secret,self.score,self.maxn); self.manager.current='result'; return
        self.msg.text='Too Low - Go Higher' if n<self.secret else 'Too High - Go Lower'
        self.info.text=f'Tries: {self.tries}   Score: {self.score}'

class Result(Screen):
    def setup(self,win,secret,score,maxn):
        self.maxn=maxn
        self.clear_widgets()
        f=bg_layout('win_logo.jpeg' if win else 'lose_logo.jpeg',shade=False)
        f.add_widget(Shade(alpha=0.45,size_hint=(1,0.48),pos_hint={'x':0,'y':0}))
        box=BoxLayout(orientation='vertical',spacing=14,padding=35,size_hint=(1,0.46),pos_hint={'center_x':0.5,'y':0.02})
        box.add_widget(Label(text='YOU WIN!' if win else 'YOU LOSE',font_size='42sp',bold=True,color=(1,0.9,0,1)))
        box.add_widget(Label(text=f'The number was {secret}   Score: {score}   Best: {best_score(score)}',font_size='21sp',bold=True))
        p=btn('PLAY AGAIN',(0,0.75,0.25,1)); p.bind(on_press=self.again); box.add_widget(p)
        b=btn('BACK TO MENU',(0.1,0.35,1,1)); b.bind(on_press=lambda x:setattr(self.manager,'current','menu')); box.add_widget(b)
        f.add_widget(box); self.add_widget(f)
    def again(self,*a):
        g=self.manager.get_screen('game'); g.setup(self.maxn); self.manager.current='game'

class TarekApp(App):
    def build(self):
        sm=ScreenManager()
        for s in [Splash(name='splash'),Menu(name='menu'),Settings(name='settings'),Game(name='game'),Result(name='result')]: sm.add_widget(s)
        return sm
if __name__=='__main__': TarekApp().run()
