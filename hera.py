import os, random, sys, time
from math import sin, pi
from collections import deque
from PySide6.QtCore import Qt, QTimer, QSettings, QPoint
from PySide6.QtGui import QIcon,QPixmap,QRegion,QBitmap,QPainter,QColor,QCursor
from PySide6.QtWidgets import QApplication,QLabel,QMenu
from pixel import sprite,INK

if sys.platform=='win32':
    import ctypes
    from ctypes import wintypes
    user32=ctypes.WinDLL('user32')
    user32.GetForegroundWindow.restype=wintypes.HWND
    user32.GetShellWindow.restype=wintypes.HWND
    user32.GetClassNameW.argtypes=(wintypes.HWND,wintypes.LPWSTR,ctypes.c_int)
    user32.GetWindowThreadProcessId.argtypes=(wintypes.HWND,ctypes.POINTER(wintypes.DWORD))
    user32.WindowFromPoint.argtypes=(wintypes.POINT,)
    user32.WindowFromPoint.restype=wintypes.HWND
    user32.GetAncestor.argtypes=(wintypes.HWND,wintypes.UINT)
    user32.GetAncestor.restype=wintypes.HWND
    user32.IsIconic.argtypes=(wintypes.HWND,)

def window_kind(hwnd):
    if not hwnd:
        return 'transition'
    pid=wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
    if pid.value==os.getpid():
        return 'pet'
    if hwnd==user32.GetShellWindow():
        return 'desktop'
    name=ctypes.create_unicode_buffer(128)
    user32.GetClassNameW(hwnd,name,len(name))
    if name.value in ('Progman','WorkerW','SHELLDLL_DefView'):
        return 'desktop'
    if name.value in ('Shell_TrayWnd','Shell_SecondaryTrayWnd'):
        return 'taskbar'
    return 'app'

def desktop_active():
    if sys.platform!='win32':
        return True
    foreground=user32.GetForegroundWindow()
    kind=window_kind(foreground)
    if foreground and user32.IsIconic(foreground):
        kind='transition'
    if kind in ('desktop','pet'):
        return True
    if kind in ('taskbar','transition'):
        # Show Desktop may leave focus on the taskbar, or nowhere.
        center=wintypes.POINT(user32.GetSystemMetrics(0)//2,user32.GetSystemMetrics(1)//2)
        root=user32.GetAncestor(user32.WindowFromPoint(center),2)
        return window_kind(root) in ('desktop','pet')
    return False

def clamp(x,lo,hi):
    return min(hi,max(lo,x))

class Overlay(QLabel):
    def __init__(self,passive=False):
        flags=Qt.FramelessWindowHint|Qt.Tool|Qt.WindowDoesNotAcceptFocus
        if sys.platform!='win32':flags|=Qt.WindowStaysOnTopHint
        if passive: flags|=Qt.WindowTransparentForInput
        super().__init__(None,flags)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setWindowTitle('HeraTheCat')
    def nativeEvent(self,event_type,message):
        if sys.platform=='win32' and bytes(event_type)==b'windows_generic_MSG':
            msg=wintypes.MSG.from_address(int(message))
            if msg.message==0x0021:  # WM_MOUSEACTIVATE: deliver click without taking focus
                return True,3  # MA_NOACTIVATE
        return super().nativeEvent(event_type,message)
    def display(self,pic,k):
        img=pic.scaledToWidth(pic.width()*k,Qt.FastTransformation)
        self.setFixedSize(img.size())
        self.setPixmap(img)
        if sys.platform=='win32':
            self.setMask(QRegion(QBitmap.fromImage(img.toImage().createAlphaMask(Qt.ThresholdDither))))

class Hera(Overlay):
    def __init__(self):
        super().__init__()
        self.setWindowIcon(QIcon(sprite('sit',0)))
        self.cfg=QSettings('HeraTheCat','Hera')
        self.k=clamp(int(self.cfg.value('pixelSize',2)),1,4)
        self.auto=self.cfg.value('roam',True,type=bool)
        self.area=QApplication.primaryScreen().availableGeometry()
        self.x=self.area.right()-100*self.k
        self.y=self.floor()
        self.sign=-1
        self.ball=Overlay(True)
        self.samples=deque(maxlen=32)
        self.pressed=None
        self.last=time.monotonic()
        self.setCursor(Qt.OpenHandCursor)
        self.timer=QTimer(self,interval=16)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self.update_pet)
        self.enter('sit',2)
        self.paint()
        self.watch=QTimer(self,interval=100)
        self.watch.timeout.connect(self.sync_desktop)
        self.inactive_since=None

    def sync_desktop(self):
        if not desktop_active():
            if self.isVisible() and self.inactive_since is None:
                self.inactive_since=time.monotonic()
                return
            if self.inactive_since is not None and time.monotonic()-self.inactive_since<.085:
                return
            self.timer.stop()
            if self.pressed is not None:
                self.pressed=None
                self.setCursor(Qt.OpenHandCursor)
                self.y=self.floor()
                self.enter('sit')
            self.ball.hide()
            self.hide()
            return
        self.inactive_since=None
        if not self.isVisible() or self.isMinimized():
            self.showNormal()
            self.raise_()
        if not self.timer.isActive():
            self.last=time.monotonic()
            self.timer.start()

    def floor(self):
        return self.area.bottom()+1-2*self.k

    def limits(self):
        return self.area.left()+30*self.k,self.area.right()-30*self.k

    def enter(self,state,limit=0):
        self.state=state
        self.age=0
        self.limit=limit
        self.draw_at=0
        if state!='chase':self.ball.hide()
        if state=='sit':
            self.limit=limit or random.uniform(3,6)
        if state=='chase':
            L,R=self.limits()
            self.sign=1 if self.x<(L+R)/2 else -1
            self.bx=self.x+self.sign*46*self.k
            self.bv=self.sign*44*self.k
            self.hits=0
        if state=='follow':self.jump=0

    def paint(self):
        self.move(round(self.x-32*self.k),round(self.y-42*self.k))
        if self.age>=self.draw_at:
            pose='air' if self.state=='follow' and self.jump>.30 else self.state
            self.display(sprite(pose,self.age,self.sign),self.k)
            self.draw_at=self.age+(.12 if self.state in ('sit','sleep','love','happy') else .055)

    def draw_ball(self):
        img=QPixmap(14,14)
        img.fill(Qt.transparent)
        p=QPainter(img)
        p.setPen(Qt.NoPen)
        for i,col in enumerate([INK,'#dd4568','#ff8480']):
            p.setBrush(QColor(col))
            p.drawEllipse(1+i,1+i,12-i*2,12-i*2)
        p.setPen(QColor('#ad375c'))
        p.translate(7,7)
        p.rotate(int(self.bx/self.k*8/22)*22)
        for j in (-2,1):p.drawLine(-4,j,4,j+2)
        p.end()
        self.ball.display(img,self.k)
        self.ball.move(round(self.bx-7*self.k),round(self.floor()-13*self.k-abs(sin(self.age*7))*5*self.k))
        if not self.ball.isVisible():self.ball.show()

    def update_pet(self):
        now=time.monotonic()
        dt=min(.045,now-self.last)
        self.last=now
        if self.pressed is not None and self.state!='held':
            if now-self.down_time>.18:self.hold(QCursor.pos())
            return
        self.age+=dt
        s=self.state
        L,R=self.limits()
        k=self.k
        done=self.limit and self.age>=self.limit
        if s=='air':
            self.vy+=1700*dt
            self.x+=self.vx*dt
            self.y+=self.vy*dt
            if self.x<L or self.x>R:
                self.x=clamp(self.x,L,R)
                self.vx*=-.48
                self.sign=1 if self.vx>0 else -1
            ceiling=self.area.top()+42*k
            if self.y<ceiling:
                self.y=ceiling
                self.vy=abs(self.vy)*.35
            if self.y>=self.floor() and self.vy>=0:
                self.y=self.floor()
                self.enter('land',.25)
        elif s=='walk':
            self.x+=self.sign*25*k*dt
            if self.x<=L or self.x>=R:
                self.x=clamp(self.x,L,R)
                self.sign*=-1
                self.enter('sit',1.4)
            elif done:self.enter('sit')
        elif s=='sit' and done and self.auto:
            if self.x<=L+3:self.sign=1
            elif self.x>=R-3:self.sign=-1
            if random.random()<.14:self.enter('sleep',6)
            else:self.enter('walk',random.uniform(5,11))
        elif s=='chase':
            self.bx+=self.bv*dt
            self.bv*=.6**dt
            if self.bx<L-15*k or self.bx>R+15*k:
                self.bx=clamp(self.bx,L-15*k,R+15*k)
                self.bv*=-.8
            self.sign=1 if self.bx>self.x else -1
            self.x=clamp(self.x+self.sign*48*k*dt,L,R)
            if abs(self.bx-self.x)<21*k:
                self.hits+=1
                self.bv=(1 if self.x<(L+R)/2 else -1)*86*k
                self.bx=self.x+(24*k if self.bv>0 else -24*k)
            self.draw_ball()
            if self.hits>=4 or done:self.enter('happy',1.5)
        elif s=='follow':
            cursor=QCursor.pos()
            target=clamp(cursor.x(),L,R)
            dx=target-self.x
            if abs(dx)>4:self.sign=1 if dx>0 else -1
            self.x+=clamp(dx,-65*k*dt,65*k*dt)
            if self.jump<=0 and abs(dx)<26*k and cursor.y()<self.floor()-28*k:
                self.jump=.85
                self.height_goal=clamp(self.floor()-cursor.y()-18*k,0,min(110*k,self.area.height()-44*k))
            if self.jump>0:
                self.jump=max(0,self.jump-dt)
                self.y=self.floor()-self.height_goal*sin(pi*min(1,(.85-self.jump)/.55))
            if done:
                self.y=self.floor()
                self.enter('love',1.1)
        elif s=='eat' and done:self.enter('happy',1.8)
        elif s in ('sleep','land','happy','love') and done:self.enter('sit')
        self.paint()

    def hold(self,pos):
        if self.state!='held':
            self.enter('held')
            self.setCursor(Qt.ClosedHandCursor)
        self.area=(QApplication.screenAt(pos) or self.screen()).availableGeometry()
        self.x=clamp(pos.x(),*self.limits())
        self.y=clamp(pos.y()+31*self.k,self.area.top()+42*self.k,self.floor())
        self.paint()

    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton:
            self.pressed=e.globalPosition().toPoint()
            self.down_time=time.monotonic()
            self.samples.clear()
            self.samples.append((self.down_time,self.pressed))
        elif e.button()==Qt.RightButton and self.pressed is None:self.menu(e.globalPosition().toPoint())

    def mouseMoveEvent(self,e):
        if self.pressed is not None:
            point=e.globalPosition().toPoint()
            self.samples.append((time.monotonic(),point))
            if self.state=='held' or (point-self.pressed).manhattanLength()>4:self.hold(point)

    def mouseReleaseEvent(self,e):
        if self.pressed is None or e.button()!=Qt.LeftButton:return
        pos=e.globalPosition().toPoint()
        if (pos-self.pressed).manhattanLength()>4:self.hold(pos)
        self.pressed=None
        self.setCursor(Qt.OpenHandCursor)
        if self.state!='held':
            if self.y<self.floor():
                self.vx=self.vy=0
                self.enter('air')
            else:self.enter('love',1.5)
            return
        self.launch(pos,time.monotonic())

    def launch(self,pos,now):
        start,point=next(((a,b) for a,b in self.samples if now-a<.13),(now,pos))
        dt=max(.025,now-start)
        self.vx=clamp((pos.x()-point.x())/dt,-1800,1800)
        self.vy=clamp((pos.y()-point.y())/dt,-1250,1150)
        if abs(self.vx)>250:
            self.sign=1 if self.vx>0 else -1
            self.vy=min(self.vy,-min(575,abs(self.vx)*.42))
        self.enter('air')

    def menu(self,pos):
        self.watch.stop()
        self.timer.stop()
        m=QMenu(self)
        actions={}
        for label,state,seconds in [('Mama ver','eat',3.1),('Yumakla oyna','chase',14),('İmleci yakala','follow',20),('Sev','love',1.8),('Uyut','sleep',30),('Uyandır ve yürü','walk',8)]:
            actions[m.addAction(label)]=(state,seconds)
        m.addSeparator()
        roam=m.addAction('Kendi kendine dolaş')
        roam.setCheckable(True)
        roam.setChecked(self.auto)
        sub=m.addMenu('Boyut')
        sizes={}
        for k,label in enumerate(('Minik','Küçük','Orta','Büyük'),1):
            a=sub.addAction(label)
            a.setCheckable(True)
            a.setChecked(k==self.k)
            sizes[a]=k
        m.addSeparator()
        quit_action=m.addAction('HeraTheCat’i kapat')
        choice=m.exec(pos)
        if choice==quit_action:
            self.ball.close()
            QApplication.quit()
            return
        if choice:
            if choice in sizes:
                self.k=sizes[choice]
                self.cfg.setValue('pixelSize',self.k)
            if choice==roam:
                self.auto=roam.isChecked()
                self.cfg.setValue('roam',self.auto)
            self.y=self.floor()
            self.x=clamp(self.x,*self.limits())
            self.enter(*actions.get(choice,('sit',1)))
            self.paint()
        m.deleteLater()
        self.last=time.monotonic()
        self.sync_desktop()
        if sys.platform=='win32':self.watch.start()

if __name__=='__main__':
    app=QApplication(sys.argv)
    if sys.platform=='win32':app.setQuitOnLastWindowClosed(False)
    pet=Hera()
    app.setWindowIcon(pet.windowIcon())
    pet.sync_desktop()
    if sys.platform=='win32':pet.watch.start()
    if '--test' in sys.argv:
        pet.enter('chase',2)
        QTimer.singleShot(2300,app.quit)
    sys.exit(app.exec())

