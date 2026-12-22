from pathlib import Path
import sys, random, time
from PySide6.QtCore import Qt, QTimer, QSettings, QPoint
from PySide6.QtGui import QIcon, QPixmap, QRegion, QBitmap, QTransform
from PySide6.QtWidgets import QApplication, QLabel, QMenu

class Hera(QLabel):
    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle("HeraTheCat")
        folder = Path(__file__).with_name("frames")
        self.frames = [QPixmap(str(p)) for p in sorted(folder.glob("0*.png"))]
        self.walk = [QPixmap(str(p)) for p in sorted(folder.glob("walk*.png"))]
        if len(self.frames)!=48 or len(self.walk)!=24 or any(p.isNull() for p in self.frames+self.walk):
            raise RuntimeError("Eksik Blender kareleri")
        self.right = [p.transformed(QTransform().scale(-1,1)) for p in self.walk]
        self.walking = False
        self.direction = -1
        self.enabled = True
        self.stride = QTimer(self,interval=16)
        self.stride.setTimerType(Qt.PreciseTimer)
        self.stride.timeout.connect(self.advance)
        self.setWindowIcon(QIcon(self.frames[0]))
        self.settings = QSettings("HeraTheCat","Hera")
        self.angle = 0
        self.step = 0
        self.drag = None
        self.resize_pet(int(self.settings.value("smallSize",56)))
        screen = QApplication.primaryScreen().availableGeometry()
        pos = self.settings.value("position", screen.bottomRight()-QPoint(self.width()+16,self.height()))
        self.move(pos)
        if not any(sc.availableGeometry().contains(self.geometry().center()) for sc in QApplication.screens()):
            self.move(screen.center()-self.rect().center())
        self.motion = QTimer(self,interval=56)
        self.motion.timeout.connect(self.tick)
        self.idle = QTimer(self,singleShot=True)
        self.idle.timeout.connect(self.stroll)
        self.idle.start(500)
        self.setCursor(Qt.OpenHandCursor)

    def resize_pet(self,size):
        self.setFixedSize(round(size*1.8),size)
        self.setAlignment(Qt.AlignCenter)
        self.settings.setValue("smallSize",size)
        self.draw()

    def draw(self):
        index = 12+self.angle if self.angle else min(self.step,12,34-self.step)
        src = (self.right if self.direction>0 else self.walk)[self.phase] if self.walking else self.frames[index]
        pic = src.scaledToHeight(self.height(),Qt.SmoothTransformation)
        self.setPixmap(pic)
        if sys.platform=="win32":
            mask=QRegion(QBitmap.fromImage(pic.toImage().createAlphaMask(Qt.ThresholdDither)))
            self.setMask(mask.translated((self.width()-pic.width())//2,0))

    def bounds(self):
        screen=QApplication.screenAt(self.geometry().center()) or QApplication.primaryScreen()
        area=screen.availableGeometry()
        return area.left(),area.right()+1-self.width(),area.top(),area.bottom()+1-self.height()

    def constrain(self):
        left,right,top,bottom=self.bounds()
        self.move(max(left,min(right,self.x())),max(top,min(bottom,self.y())))

    def stroll(self):
        if not self.enabled or self.drag is not None:
            return
        self.motion.stop()
        self.constrain()
        left,right,_,_=self.bounds()
        if self.x()-left<self.width(): self.direction=1
        elif right-self.x()<self.width(): self.direction=-1
        elif random.random()<.2: self.direction*=-1
        self.walking=True
        self.step=self.angle=self.phase=0
        self.start_x=self.x()
        self.duration=random.randint(7,16)
        self.start_time=time.monotonic()
        self.stride.start()
        self.draw()

    def advance(self):
        elapsed=time.monotonic()-self.start_time
        left,right,_,_=self.bounds()
        x=self.start_x+round(self.direction*elapsed*self.width()*2.42/8.68)
        if x<left or x>right or elapsed>=self.duration:
            if x<left or x>right: self.direction*=-1
            self.turn(0)
            self.react()
            return
        self.move(x,self.y())
        phase=int(elapsed*24)%24
        if phase!=self.phase:
            self.phase=phase
            self.draw()

    def tick(self):
        self.step += 1
        if self.step>=34:
            self.motion.stop()
            self.step=0
        self.draw()

    def react(self):
        if not self.angle and not self.drag and not self.motion.isActive():
            self.motion.start()

    def turn(self,angle):
        self.stride.stop()
        self.walking=False
        self.idle.stop()
        if self.enabled: self.idle.start(random.randint(3500,6500))
        self.motion.stop()
        self.angle=angle%36
        self.step=0
        self.draw()

    def wheelEvent(self,e):
        self.turn(self.angle+(1 if e.angleDelta().y>0 else -1))

    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton:
            self.turn(0)
            self.drag=e.globalPosition().toPoint()-self.pos()
            self.origin=self.pos()
            self.setCursor(Qt.ClosedHandCursor)
        elif e.button()==Qt.RightButton:
            self.turn(0)
            self.idle.stop()
            menu=QMenu(self)
            menu.addAction("Bana bak",lambda: self.turn(0))
            auto=menu.addAction("Masaüstünde yürü")
            auto.setCheckable(True)
            auto.setChecked(self.enabled)
            sizes=menu.addMenu("Boyut")
            for label,size in zip(("Minik","Orta","Büyük"),(38,56,85)):
                sizes.addAction(label,lambda checked=False,n=size:self.change_size(n))
            menu.addSeparator()
            menu.addAction("HeraTheCat’i kapat",QApplication.quit)
            menu.exec(e.globalPosition().toPoint())
            self.enabled=auto.isChecked()
            self.idle.stop()
            if self.enabled: self.idle.start(1000)
            menu.deleteLater()

    def change_size(self,n):
        center=self.geometry().center()
        self.resize_pet(n)
        self.move(center-self.rect().center())
        self.constrain()
        self.settings.setValue("position",self.pos())

    def mouseMoveEvent(self,e):
        if self.drag is not None:
            self.move(e.globalPosition().toPoint()-self.drag)

    def mouseReleaseEvent(self,e):
        if self.drag is not None:
            self.drag=None
            self.constrain()
            if self.enabled: self.idle.start(3000)
            self.setCursor(Qt.OpenHandCursor)
            self.settings.setValue("position",self.pos())
            if (self.origin-self.pos()).manhattanLength()<5:
                self.turn(0)
                self.react()

if __name__=="__main__":
    app=QApplication(sys.argv)
    pet=Hera()
    app.setWindowIcon(pet.windowIcon())
    pet.show()
    if "--test" in sys.argv:
        for i in range(36): pet.turn(i)
        pet.turn(0)
        pet.react()
        pet.stroll()
        QTimer.singleShot(2300,app.quit)
    sys.exit(app.exec())

