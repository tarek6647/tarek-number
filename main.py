import math,random,wave,struct,os
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.graphics import Color,Rectangle,Ellipse,Line,Triangle
from kivy.clock import Clock
from kivy.core.audio import SoundLoader

STAGES=[('Forest Day',(0.45,0.8,1),(0.25,0.65,0.3)),('Forest Night',(0.05,0.08,0.25),(0.1,0.3,0.18)),('Desert Day',(0.65,0.85,1),(0.95,0.8,0.45)),('Desert Night',(0.08,0.1,0.3),(0.55,0.42,0.25)),('Rainy Day',(0.45,0.55,0.7),(0.3,0.45,0.35)),('City Night',(0.07,0.09,0.22),(0.25,0.25,0.3))]

def make_wav(name,samples):
    p=os.path.join(os.getcwd(),name)
    with wave.open(p,'w') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(22050)
        w.writeframes(b''.join(struct.pack('<h',max(-32767,min(32767,int(x)))) for x in samples))
    return SoundLoader.load(p)

def tones(name,notes,dur=0.14,vol=9000):
    out=[]
    for f in notes:
        for i in range(int(22050*dur)):
            out.append(math.sin(2*math.pi*f*i/22050)*vol*(1-i/(22050*dur)*0.5))
    return make_wav(name,out)

def sweep(name,a,b,dur=0.22,vol=8000):
    out=[];ph=0
    for i in range(int(22050*dur)):
        f=a+(b-a)*i/(22050*dur);ph+=2*math.pi*f/22050
        out.append(math.sin(ph)*vol*math.sin(math.pi*i/(22050*dur)))
    return make_wav(name,out)

def voice(name,parts):
    out=[]
    for dur,f0a,f0b,fa,fb in parts:
        n=int(22050*dur)
        for i in range(n):
            env=min(1,i/900,(n-i)/900)
            if fa<0:out.append(0);continue
            if fa==0:out.append(random.uniform(-1,1)*9000*env);continue
            f0=f0a+(f0b-f0a)*i/n;val=0
            for h in range(1,16):
                fr=h*f0
                amp=math.exp(-((fr-fa)/175)**2)+0.8*math.exp(-((fr-fb)/270)**2)
                val+=amp/h*math.sin(2*math.pi*fr*i/22050)
            out.append(val*9000*env)
    return make_wav(name,out)

def crunch_sound():
    out=[];prev=0;imp=0
    for i in range(3000):
        if random.random()<0.055:imp=random.uniform(0.7,1.3)
        imp*=0.82
        n=random.uniform(-1,1)*imp
        out.append((n-prev)*19000*(1-i/3000)**0.6)
        prev=n
    return make_wav('crunch.wav',out)

class Game(Widget):
    def __init__(self,**kw):
        super().__init__(**kw)
        self.label=Label(font_size=36,bold=True,color=(1,0.85,0,1),halign='left',valign='middle',outline_width=2,outline_color=(0,0,0,1))
        self.counter=Label(font_size=40,bold=True,color=(1,0.55,0.1,1),halign='left',valign='middle',outline_width=2,outline_color=(0,0,0,1))
        self.add_widget(self.label);self.add_widget(self.counter)
        self.music=tones('music.wav',[392,523,659,784,659,523,440,587,740,880,740,587],0.22,4200)
        if self.music:self.music.loop=True;self.music.volume=0.35;self.music.play()
        self.crunch=crunch_sound()
        if self.crunch:self.crunch.volume=0.8
        self.point=tones('point.wav',[880,1318],0.11,12000)
        self.jump=sweep('jump.wav',320,760,0.2,7500)
        self.oops=voice('oops.wav',[(0.42,380,310,430,880),(0.07,0,0,-1,-1),(0.16,0,0,0,0)])
        self.ohno=voice('ohno.wav',[(0.45,430,330,540,950),(0.14,0,0,-1,-1),(0.18,300,280,300,650),(0.55,360,220,540,950)])
        self.reset();self.state='menu'
        Clock.schedule_interval(self.update,1/60)

    def reset(self):
        self.y=0;self.vy=0;self.dist=0;self.phase=0;self.obs=[];self.food=[]
        self.spawn=1;self.fspawn=0.7;self.carrots=0;self.score=0;self.gap=170
        self.stumble=0;self.reward=0;self.level=1;self.escape=0;self.duck=0;self.banner=0

    def on_touch_down(self,t):
        self.ty=t.y;self.swiped=False
        if self.music and self.music.state!='play':self.music.play()
        return True

    def on_touch_move(self,t):
        if self.ty-t.y>55 and not self.swiped:
            self.swiped=True
            if self.state=='play' and self.y==0:self.duck=0.6
        return True

    def on_touch_up(self,t):
        if self.swiped:return True
        if self.state!='play':
            self.reset();self.state='play'
            if self.music and self.music.state!='play':self.music.play()
        elif self.y==0 and self.duck<=0:
            self.vy=980
            if self.jump:self.jump.stop();self.jump.play()
        return True

    def update(self,dt):
        if self.state!='play':self.draw();return
        speed=350+(self.level-1)*28
        self.dist+=speed*dt;self.phase+=dt*13
        self.stumble=max(0,self.stumble-dt);self.reward=max(0,self.reward-dt)
        self.duck=max(0,self.duck-dt);self.banner=max(0,self.banner-dt)
        if self.y>0 or self.vy>0:
            self.y+=self.vy*dt;self.vy-=2400*dt
            if self.y<=0:self.y=0;self.vy=0
        self.gap=min(245,self.gap+dt*7)
        if self.gap>=232:
            self.escape+=dt
            if self.escape>=5:
                self.level+=1;self.escape=0;self.gap=155;self.banner=2.2
                if self.point:self.point.play()
        else:self.escape=max(0,self.escape-dt)
        self.spawn-=dt;self.fspawn-=dt
        if self.spawn<=0:
            kinds=[0] if self.level<2 else [0,0,1,2]
            self.obs.append([self.width+70,random.choice([48,62,76]),random.choice(kinds),0])
            self.spawn=random.uniform(1.25,1.9)
        if self.fspawn<=0:
            self.food.append([self.width+60,random.choice([35,95,155])])
            self.fspawn=random.uniform(0.85,1.5)
        rx=self.width*0.36;s=1+min(4,self.carrots//10)*0.18
        for o in self.obs:o[0]-=(speed+150 if o[2]==2 else speed)*dt
        for f in self.food:f[0]-=speed*dt
        self.obs=[o for o in self.obs if o[0]>-90]
        self.food=[f for f in self.food if f[0]>-50]
        for o in list(self.obs):
            if o[2]==2 and not o[3] and o[0]<rx-55:
                o[3]=1;self.score+=2;self.reward=1.2
                if self.point:self.point.play()
            hit=False
            if abs(o[0]-rx)<42*s and self.stumble==0:
                if o[2]==1:hit=self.duck<=0 and self.y<55
                else:hit=self.y<o[1]-8
            if hit:
                self.obs.remove(o);self.stumble=0.9;self.gap-=82;self.escape=0
                if self.gap<=68:
                    self.gap=58;self.state='over'
                    if self.music:self.music.stop()
                    if self.ohno:self.ohno.play()
                elif self.oops:self.oops.stop();self.oops.play()
        for f in list(self.food):
            if abs(f[0]-rx)<48*s and abs(self.y+45*s-f[1])<58*s:
                self.food.remove(f);self.carrots+=1;self.score+=1
                self.gap=min(245,self.gap+18)
                if self.crunch:self.crunch.stop();self.crunch.play()
        self.draw()

    def carrot(self,x,y,s=1):
        Color(0.1,0.65,0.2)
        Line(points=[x,y+16*s,x-14*s,y+42*s],width=5*s)
        Line(points=[x,y+16*s,x,y+48*s],width=5*s)
        Line(points=[x,y+16*s,x+14*s,y+42*s],width=5*s)
        Color(1,0.5,0.05)
        Triangle(points=[x-15*s,y+18*s,x+15*s,y+18*s,x,y-30*s])
        Ellipse(pos=(x-15*s,y+8*s),size=(30*s,18*s))
        Color(1,0.75,0.35)
        Line(points=[x-8*s,y+2*s,x+3*s,y+2*s],width=3*s)
        Line(points=[x-5*s,y-12*s,x+4*s,y-12*s],width=3*s)

    def rabbit(self,x,gy,s):
        d=0.55 if self.duck>0 else 1
        sw=math.sin(self.phase)*16*s if self.y==0 else 10*s
        Color(0.72,0.72,0.76)
        Line(points=[x-26*s,gy+26*s*d,x-40*s,gy+4*s-sw],width=6*s)
        Line(points=[x+14*s,gy+26*s*d,x+28*s,gy+4*s+sw],width=6*s)
        Color(0.88,0.88,0.9)
        Line(points=[x-14*s,gy+28*s*d,x-28*s,gy+4*s+sw],width=6*s)
        Line(points=[x+26*s,gy+28*s*d,x+42*s,gy+4*s-sw],width=6*s)
        Color(1,1,1);Ellipse(pos=(x-42*s,gy+22*s*d),size=(84*s,52*s*d))
        Ellipse(pos=(x-58*s,gy+48*s*d),size=(28*s,28*s*d))
        Ellipse(pos=(x+24*s,gy+52*s*d),size=(52*s,48*s*d))
        if self.duck>0:
            Ellipse(pos=(x+5*s,gy+78*s),size=(58*s,15*s))
            Ellipse(pos=(x+8*s,gy+92*s),size=(52*s,14*s))
        else:
            Ellipse(pos=(x+28*s,gy+92*s),size=(16*s,58*s))
            Ellipse(pos=(x+48*s,gy+92*s),size=(16*s,58*s))
            Color(1,0.65,0.75)
            Ellipse(pos=(x+33*s,gy+100*s),size=(7*s,42*s))
            Ellipse(pos=(x+53*s,gy+100*s),size=(7*s,42*s))
        Color(0,0.45,0.95)
        Triangle(points=[x+18*s,gy+58*s*d,x+48*s,gy+72*s*d,x+30*s,gy+38*s*d])
        Color(0,0,0);Ellipse(pos=(x+58*s,gy+78*s*d),size=(8*s,10*s))
        Color(1,0.45,0.6);Ellipse(pos=(x+72*s,gy+68*s*d),size=(9*s,7*s))

    def fox(self,x,gy):
        sw=math.sin(self.phase+2)*17
        Color(0.75,0.32,0.05)
        Line(points=[x-28,gy+30,x-46,gy+4+sw],width=7)
        Line(points=[x+28,gy+30,x+46,gy+4-sw],width=7)
        Color(0.6,0.25,0.04)
        Line(points=[x-14,gy+30,x-30,gy+4-sw],width=7)
        Line(points=[x+14,gy+30,x+30,gy+4+sw],width=7)
        Color(0.95,0.48,0.08);Ellipse(pos=(x-52,gy+24),size=(104,56))
        Ellipse(pos=(x-105,gy+38),size=(66,34))
        Color(1,1,1);Ellipse(pos=(x-108,gy+42),size=(28,26))
        Color(0.95,0.48,0.08);Ellipse(pos=(x+34,gy+52),size=(56,50))
        Triangle(points=[x+42,gy+92,x+56,gy+128,x+66,gy+90])
        Triangle(points=[x+66,gy+92,x+84,gy+126,x+90,gy+88])
        Triangle(points=[x+78,gy+58,x+122,gy+70,x+80,gy+82])
        Color(1,0.35,0.65);Triangle(points=[x+30,gy+58,x+62,gy+72,x+44,gy+36])
        Color(0,0,0);Ellipse(pos=(x+72,gy+80),size=(8,10))
        Ellipse(pos=(x+114,gy+66),size=(10,8))

    def draw(self):
        W,H=self.width,self.height;gy=H*0.18
        self.label.size=(W-36,60);self.label.pos=(18,H-70);self.label.text_size=self.label.size
        self.counter.size=(W-90,55);self.counter.pos=(72,H-132);self.counter.text_size=self.counter.size
        self.counter.text=str(self.carrots)+'   Score '+str(self.score)
        stage=int(self.dist//6500)%6;name,sky,ground=STAGES[stage]
        with self.canvas.before:
            self.canvas.before.clear()
            if self.state=='menu':
                Color(1,1,1);Rectangle(source='rozy.jpeg',pos=(0,0),size=(W,H))
                self.label.text='Tap to Start';self.counter.text='';return
            Color(*sky);Rectangle(pos=(0,0),size=(W,H))
            if stage in(1,3,5):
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
                    Color(0.55,0.6,0.75);Rectangle(pos=(x,gy),size=(95,150+(i%3)*45))
                    Color(1,1,0.6)
                    for r in range(4):Rectangle(pos=(x+14,gy+25+r*32),size=(16,16))
            Color(*ground);Rectangle(pos=(0,0),size=(W,gy))
            Color(0,0,0,0.2)
            for i in range(10):
                x=((i*150-self.dist)%(W+150))-60
                Rectangle(pos=(x,gy-28),size=(70,8))
            if stage==4:
                Color(0.7,0.85,1)
                for i in range(45):
                    x=(i*83-self.dist*1.4)%W;y=H-((i*61+self.dist*2)%(H*0.75))
                    Line(points=[x,y,x-7,y-22],width=2)
            for f in self.food:
                self.carrot(f[0],gy+f[1])
            for o in self.obs:
                if o[2]==1:
                    Color(0.4,0.25,0.1);Rectangle(pos=(o[0]-55,gy+118),size=(110,24))
                    Color(0.1,0.55,0.2);Ellipse(pos=(o[0]-65,gy+105),size=(130,55))
                    Color(1,0.3,0.3)
                    for k in range(4):Ellipse(pos=(o[0]-45+k*28,gy+112),size=(12,12))
                elif o[2]==2:
                    Color(0.15,0.65,0.25)
                    Ellipse(pos=(o[0]-40,gy+5),size=(95,34))
                    Ellipse(pos=(o[0]-67,gy+28),size=(42,36))
                    Color(0.9,0.85,0.2);Ellipse(pos=(o[0]-20,gy+18),size=(18,12))
                    Ellipse(pos=(o[0]+10,gy+18),size=(18,12))
                    Color(1,0,0);Ellipse(pos=(o[0]-56,gy+48),size=(8,8))
                    Line(points=[o[0]-66,gy+40,o[0]-88,gy+40],width=3)
                else:
                    cols=[(0.45,0.28,0.14),(0.55,0.5,0.45),(0.8,0.55,0.25),(0.35,0.35,0.4)]
                    Color(*cols[(stage+self.level)%4])
                    if (stage+self.level)%2:
                        Ellipse(pos=(o[0]-28,gy),size=(56,o[1]))
                    else:
                        Rectangle(pos=(o[0]-24,gy),size=(48,o[1]))
                        Rectangle(pos=(o[0]-24,gy+o[1]-12),size=(48,12))
            rx=W*0.36;s=1+min(4,self.carrots//10)*0.18
            self.fox(rx-self.gap,gy);self.rabbit(rx,gy+self.y,s)
            self.carrot(42,H-112,0.85)
            if self.state=='over':
                Color(0,0,0,0.35);Rectangle(pos=(0,0),size=(W,H))
        if self.state=='over':
            self.label.text=f'Rozy caught Maro! Score:{self.score} Tap again'
        elif self.banner>0:
            self.label.text=f'Level {self.level}!'
        elif self.stumble>0:
            self.label.text='Oops! Rozy is close!'
        elif self.reward>0:
            self.label.text='+2 Great jump!'
        else:
            self.label.text=f'Level {self.level} - {name}'

class MaroRozy(App):
    def build(self):self.title='Maro VS Rozy';return Game()

if __name__=='__main__':MaroRozy().run()
