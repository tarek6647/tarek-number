import random,math,os,wave,struct
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.graphics import Color,Rectangle,Ellipse,Triangle,Line
from kivy.clock import Clock
from kivy.core.audio import SoundLoader

def make_music(p,notes=None,dur=5512):
    notes=notes or [523,659,784,1047,784,1047,880,784,659,784,523,659,784,659,587,523]
    data=b''
    for n in notes:
        for i in range(dur):
            data+=struct.pack('<h',int(24000*math.sin(2*math.pi*n*i/22050)))
    w=wave.open(p,'wb');w.setnchannels(1);w.setsampwidth(2)
    w.setframerate(22050);w.writeframes(data);w.close()

STAGES=[('Forest Day',(0.45,0.8,1),(0.25,0.65,0.3)),
('Forest Night',(0.05,0.08,0.25),(0.1,0.3,0.18)),
('Desert Day',(1,0.85,0.55),(0.95,0.75,0.4)),
('Desert Night',(0.12,0.1,0.3),(0.65,0.5,0.3)),
('Muddy Road',(0.55,0.62,0.68),(0.42,0.28,0.16)),
('City Road',(0.7,0.85,1),(0.35,0.35,0.4))]

class Game(Widget):
    def __init__(self,**kw):
        super().__init__(**kw)
        self.label=Label(text='',font_size=26,bold=True,color=(1,1,1,1))
        self.add_widget(self.label);self.state='menu';self.reset();self.counter=Label(text='$ 0',font_size=36,bold=True,color=(1,0.85,0,1),size_hint=(None,None),size=(220,50));self.add_widget(self.counter)
        try:
            p=os.path.join(App.get_running_app().user_data_dir,'music.wav')
            make_music(p);m=SoundLoader.load(p)
            if m:m.loop=True;m.play();make_music(p[:-9]+'jump.wav',[400,800]);self.jump_snd=SoundLoader.load(p[:-9]+'jump.wav');make_music(p[:-9]+'coin.wav',[660,880,1319]);self.coin_snd=SoundLoader.load(p[:-9]+'coin.wav');make_music(p[:-9]+'hit.wav',[300,180]);self.hit_snd=SoundLoader.load(p[:-9]+'hit.wav');make_music(p[:-9]+'catch.wav',[900,600,350]);self.catch_snd=SoundLoader.load(p[:-9]+'catch.wav')
        except Exception:pass
        Clock.schedule_interval(self.update,1/60)
    def reset(self):
        self.y=self.vy=self.jumps=self.phase=self.dist=0
        self.carrots=0;self.gap=235;self.reward=self.stumble=0
        self.obs=[];self.food=[];self.spawn=1.2;self.fspawn=0.7
    def on_touch_down(self,t):
        if self.state!='play':self.reset();self.state='play'
        elif self.jumps<2:
            self.vy=620 if self.jumps==0 else 560;self.jumps+=1;self.jump_snd and self.jump_snd.play()
        return True
    def update(self,dt):
        if self.state=='play':
            speed=(275+int(self.dist//2600)*22)*(0.45 if self.stumble>0 else 1)
            self.dist+=speed*dt;self.phase+=dt*14
            self.stumble=max(0,self.stumble-dt);self.reward=max(0,self.reward-dt)
            if self.stumble==0:self.gap=max(125,self.gap-dt*2.5)
            if self.y>0 or self.vy>0:
                self.vy-=1500*dt;self.y=max(0,self.y+self.vy*dt)
                if self.y==0:self.jumps=self.vy=0
            self.spawn-=dt;self.fspawn-=dt
            if self.spawn<=0:
                self.obs.append([self.width+60,random.choice([45,60,75])])
                self.spawn=random.uniform(1.2,1.85)
            if self.fspawn<=0:
                self.food.append([self.width+60,random.choice([35,95,155])])
                self.fspawn=random.uniform(0.8,1.5)
            rx=self.width*0.36;s=1+min(4,self.carrots//10)*0.18
            for o in self.obs:o[0]-=speed*dt
            for f in self.food:f[0]-=speed*dt
            self.obs=[o for o in self.obs if o[0]>-80]
            self.food=[f for f in self.food if f[0]>-50]
            for o in list(self.obs):
                if abs(o[0]-rx)<42*s and self.y<o[1]-8 and self.stumble==0:
                    self.obs.remove(o);self.stumble=0.9;self.gap-=82;getattr(self,'hit_snd',None) and self.hit_snd.play() 
                    if self.gap<=68:self.gap=58;self.state='over';getattr(self,'catch_snd',None) and self.catch_snd.play()
            for f in list(self.food):
                if abs(f[0]-rx)<48*s and abs(self.y+45*s-f[1])<58*s:
                    self.food.remove(f);self.carrots+=1;self.coin_snd and self.coin_snd.play();self.counter.text='$ '+str(self.carrots)
                    self.gap=min(245,self.gap+18)
                    if self.carrots%10==0:self.reward=2
        self.draw();self.counter.pos=(self.width/2-110,self.height-60)
    def rabbit(self,x,gy,s):
        sw=math.sin(self.phase)*16*s if self.y==0 else 10*s
        Color(0.85,0.85,0.88)
        Line(points=[x-18*s,gy+28*s,x-34*s,gy+4*s+sw],width=6*s)
        Line(points=[x+22*s,gy+28*s,x+38*s,gy+4*s-sw],width=6*s);Color(0.65,0.65,0.7);Line(points=[x+32*s,gy+26*s,x+46*s,gy+4*s+sw],width=6*s)
        Color(1,1,1);Ellipse(pos=(x-42*s,gy+22*s),size=(84*s,52*s));Color(0.65,0.65,0.7);Line(points=[x-8*s,gy+26*s,x-22*s,gy+4*s-sw],width=6*s)
        Ellipse(pos=(x-58*s,gy+48*s),size=(28*s,28*s))
        Ellipse(pos=(x+24*s,gy+52*s),size=(52*s,48*s))
        Ellipse(pos=(x+28*s,gy+92*s),size=(16*s,58*s))
        Ellipse(pos=(x+48*s,gy+92*s),size=(16*s,58*s))
        Color(1,0.65,0.75);Ellipse(pos=(x+33*s,gy+100*s),size=(7*s,42*s))
        Ellipse(pos=(x+53*s,gy+100*s),size=(7*s,42*s))
        Color(0,0.45,0.95)
        Triangle(points=[x+18*s,gy+58*s,x+48*s,gy+72*s,x+30*s,gy+38*s])
        Color(0,0,0);Ellipse(pos=(x+58*s,gy+78*s),size=(8*s,10*s))
        Color(1,0.45,0.6);Ellipse(pos=(x+72*s,gy+68*s),size=(9*s,7*s))
    def fox(self,x,gy):
        sw=math.sin(self.phase+2)*17
        Color(0.75,0.32,0.05)
        Line(points=[x-28,gy+30,x-46,gy+4+sw],width=7)
        Line(points=[x+28,gy+30,x+46,gy+4-sw],width=7)
        ;Color(0.6,0.25,0.04);Line(points=[x-14,gy+30,x-30,gy+4-sw],width=7);Line(points=[x+14,gy+30,x+30,gy+4+sw],width=7)

        Color(0.95,0.48,0.08);Ellipse(pos=(x-52,gy+24),size=(104,56))
        Ellipse(pos=(x-105,gy+38),size=(66,34))
        Color(1,1,1);Ellipse(pos=(x-108,gy+42),size=(28,26))
        Color(0.95,0.48,0.08);Ellipse(pos=(x+34,gy+52),size=(56,50))
        Triangle(points=[x+42,gy+92,x+56,gy+128,x+66,gy+90])
        Triangle(points=[x+66,gy+92,x+84,gy+126,x+90,gy+88])
        Triangle(points=[x+78,gy+58,x+122,gy+70,x+80,gy+82])
        Color(1,0.35,0.65)
        Triangle(points=[x+30,gy+58,x+62,gy+72,x+44,gy+36])
        Color(0,0,0);Ellipse(pos=(x+72,gy+80),size=(8,10))
        Ellipse(pos=(x+114,gy+66),size=(10,8))
    def draw(self):
        W,H=self.width,self.height;gy=H*0.18
        self.label.size=(W,60);self.label.pos=(0,H-70)
        self.counter.pos=(W/2-110,H-130);self.counter.text='$ '+str(self.carrots)
                            stage=int(self.dist//2600)%6;name,sky,ground=STAGES[stage]
        with self.canvas:
            self.canvas.clear()
            if self.state=='menu':
                Color(1,1,1);Rectangle(source='rozy.jpeg',pos=(0,0),size=(W,H))
                self.label.text='Tap to Start';return
            Color(*sky);Rectangle(pos=(0,0),size=(W,H))
            if stage in(1,3):
                Color(1,1,0.8);Ellipse(pos=(W*0.82,H*0.78),size=(55,55))
                for i in range(35):
                    Ellipse(pos=((i*137)%W,H*0.55+(i*53)%(H*0.4)),size=(4,4))
            else:
                Color(1,0.9,0.25);Ellipse(pos=(W*0.84,H*0.8),size=(62,62))
            for i in range(7):
                x=((i*230-self.dist*0.35)%(W+230))-100
                if stage in(0,1):
                    Color(0.45,0.28,0.12);Rectangle(pos=(x,gy),size=(16,75))
                    Color(0.1,0.5,0.2);Ellipse(pos=(x-38,gy+65),size=(92,92))
                elif stage in(2,3):
                    Color(0.15,0.6,0.3);Rectangle(pos=(x,gy),size=(18,85))
                    Rectangle(pos=(x-22,gy+38),size=(22,14))
                    Rectangle(pos=(x+18,gy+55),size=(22,14))
                elif stage==4:
                    Color(0.3,0.2,0.12);Rectangle(pos=(x,gy),size=(12,80))
                    Line(points=[x+6,gy+78,x-28,gy+112],width=5)
                    Line(points=[x+6,gy+78,x+40,gy+108],width=5)
                else:
                    Color(0.55,0.6,0.75)
                    Rectangle(pos=(x,gy),size=(95,150+(i%3)*45))
                    Color(1,1,0.6)
                    for r in range(4):Rectangle(pos=(x+14,gy+25+r*32),size=(16,16))
            Color(*ground);Rectangle(pos=(0,0),size=(W,gy))
            Color(0,0,0,0.2)
            for i in range(10):
                x=((i*150-self.dist)%(W+150))-60
                Ellipse(pos=(x,gy-34),size=(78,14)) if stage==4 else Rectangle(pos=(x,gy-28),size=(70,8))
            if stage==4:
                Color(0.7,0.85,1)
                for i in range(45):
                    x=(i*83-self.dist*1.4)%W;y=H-((i*61+self.dist*2)%(H*0.75))
                    Line(points=[x,y,x-7,y-22],width=2)
            for f in self.food:
                Color(0.15,0.7,0.2)
                Triangle(points=[f[0],gy+f[1]+18,f[0]-12,gy+f[1]+42,f[0]+12,gy+f[1]+42])
                Color(1,0.45,0.05)
                Triangle(points=[f[0]-13,gy+f[1]+20,f[0]+13,gy+f[1]+20,f[0],gy+f[1]-24])
            for o in self.obs:
                Color(0.45,0.28,0.14);Rectangle(pos=(o[0]-24,gy),size=(48,o[1]))
                Color(0.6,0.4,0.2);Rectangle(pos=(o[0]-24,gy+o[1]-12),size=(48,12))
            rx=W*0.36;s=1+min(4,self.carrots//10)*0.18
            self.fox(rx-self.gap,gy);self.rabbit(rx,gy+self.y,s)
            if self.state=='over':
                Color(0,0,0,0.35);Rectangle(pos=(0,0),size=(W,H))
        if self.state=='over':
            self.label.text=f'Rozy caught Maro! Carrots:{self.carrots} Tap again'
        elif self.stumble>0:self.label.text='Oops! Rozy is close!'
        elif self.reward>0:self.label.text='Catch!! Maro grew bigger!'
        else:self.label.text=f'{name}  Carrots:{self.carrots}'

class MaroRozy(App):
    def build(self):self.title='Maro VS Rozy';return Game()
if __name__=='__main__':MaroRozy().run()
