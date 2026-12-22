import os
os.environ['QT_QPA_PLATFORM']='offscreen'
from hera import QApplication,Hera,QPoint,time
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
app=QApplication([])
h=Hera()
h.show()
h.timer.stop()
def frames(n):
    for _ in range(n):
        h.last=time.monotonic()-.033
        h.update_pet()
        assert h.limits()[0]<=h.x<=h.limits()[1]
        assert h.y<=h.floor()+.01
QTest.mouseClick(h,Qt.LeftButton)
assert h.state=='love'
QTest.mousePress(h,Qt.LeftButton)
h.hold(QPoint(200,150))
assert h.state=='held'
h.samples.clear()
h.samples.append((time.monotonic()-.08,QPoint(100,150)))
QTest.mouseRelease(h,Qt.LeftButton,pos=QPoint(32*h.k,11*h.k))
assert h.state=='air' and h.vx>500
for _ in range(120):
    if h.state=='land':break
    frames(1)
assert h.state=='land' and h.y==h.floor()
h.x=h.limits()[1]-1
h.y-=120
h.vx,h.vy=1100,0
h.enter('air')
frames(1)
assert h.vx<0
frames(30)
assert h.state=='sit'
h.enter('eat',3.1)
frames(96)
assert h.state=='happy'
h.enter('chase',14)
frames(380)
assert h.hits>=4
h.enter('follow',2)
frames(65)
assert h.state=='love'
print('click, drag, throw, landing, edge, meal, yarn and follow passed')
import hera
hera.desktop_active=lambda:False
h.enter('chase',10)
h.draw_ball()
h.sync_desktop()
assert h.isVisible()
h.inactive_since-=.2
h.sync_desktop()
assert not h.isVisible() and not h.ball.isVisible() and not h.timer.isActive()
hera.desktop_active=lambda:True
h.sync_desktop()
h.update_pet()
assert h.isVisible() and h.ball.isVisible() and h.timer.isActive()
h.pressed=QPoint(50,50)
h.hold(h.pressed)
hera.desktop_active=lambda:False
h.sync_desktop()
h.inactive_since-=.2
h.sync_desktop()
assert h.pressed is None and h.state=='sit' and not h.isVisible()
print('desktop visibility, toy pause/resume and drag cancellation passed')

