from pathlib import Path
import sys
from PySide6.QtCore import Qt, QTimer, QSettings, QPoint
from PySide6.QtGui import QIcon, QPixmap, QRegion, QBitmap
from PySide6.QtWidgets import QApplication, QLabel, QMenu

class Hera(QLabel):
    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle("HeraTheCat")
        self.frames = [QPixmap(str(p)) for p in sorted(Path(__file__).with_name("frames").glob("*.png"))]
        if len(self.frames)!=48 or any(p.isNull() for p in self.frames):
            raise RuntimeError("Eksik Blender kareleri")
        self.setWindowIcon(QIcon(self.frames[0]))
        self.settings = QSettings("HeraTheCat","Hera")
        self.angle = 0
        self.step = 0
        self.drag = None
        self.resize_pet(int(self.settings.value("size",224)))
        screen = QApplication.primaryScreen().availableGeometry()
        pos = self.settings.value("position", screen.bottomRight()-QPoint(self.width()+16,self.height()))
        self.move(pos)
        if not any(sc.availableGeometry().contains(self.geometry().center()) for sc in QApplication.screens()):
            self.move(screen.center()-self.rect().center())
        self.motion = QTimer(self,interval=56)
        self.motion.timeout.connect(self.tick)
        self.idle = QTimer(self,interval=12500)
        self.idle.timeout.connect(self.react)
        self.idle.start()
        self.setCursor(Qt.OpenHandCursor)

    def resize_pet(self,size):
        self.setFixedSize(size,size)
        self.settings.setValue("size",size)
        self.draw()

    def draw(self):
        index = 12+self.angle if self.angle else min(self.step,12,34-self.step)
        pic = self.frames[index].scaledToWidth(self.width(),Qt.SmoothTransformation)
        self.setPixmap(pic)
        if sys.platform=="win32":
            self.setMask(QRegion(QBitmap.fromImage(pic.toImage().createAlphaMask(Qt.ThresholdDither))))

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
        self.motion.stop()
        self.angle=angle%36
        self.step=0
        self.draw()

    def wheelEvent(self,e):
        self.turn(self.angle+(1 if e.angleDelta().y>0 else -1))

    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton:
            self.drag=e.globalPosition().toPoint()-self.pos()
            self.origin=self.pos()
            self.setCursor(Qt.ClosedHandCursor)
        elif e.button()==Qt.RightButton:
            menu=QMenu(self)
            menu.addAction("Bana bak",lambda: self.turn(0))
            auto=menu.addAction("Kendiliğinden hareket et")
            auto.setCheckable(True)
            auto.setChecked(self.idle.isActive())
            auto.toggled.connect(lambda on: self.idle.start() if on else self.idle.stop())
            sizes=menu.addMenu("Boyut")
            for label,size in zip(("Minik","Orta","Büyük"),(150,224,340)):
                sizes.addAction(label,lambda checked=False,n=size:self.change_size(n))
            menu.addSeparator()
            menu.addAction("HeraTheCat’i kapat",QApplication.quit)
            menu.exec(e.globalPosition().toPoint())
            menu.deleteLater()

    def change_size(self,n):
        center=self.geometry().center()
        self.resize_pet(n)
        self.move(center-self.rect().center())
        self.settings.setValue("position",self.pos())

    def mouseMoveEvent(self,e):
        if self.drag is not None:
            self.move(e.globalPosition().toPoint()-self.drag)

    def mouseReleaseEvent(self,e):
        if self.drag is not None:
            self.drag=None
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
        QTimer.singleShot(2300,app.quit)
    sys.exit(app.exec())

