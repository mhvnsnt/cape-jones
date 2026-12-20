import os, traceback
from krita import Krita, Extension
try:
    from PyQt6.QtCore import QTimer
    from PyQt6.QtWidgets import QApplication
except Exception:
    from PyQt5.QtCore import QTimer
    from PyQt5.QtWidgets import QApplication
WORK = os.environ.get("CAPE_WORK", "")
LOG = os.environ.get("CAPE_LOG", "/opt/tools-industry-wire/krita-out/plugin.log")
def log(*a):
    with open(LOG, "a") as f: f.write(" ".join(str(x) for x in a) + "\n")
log("capewire plugin imported")
class CapeWire(Extension):
    def __init__(self, parent): super().__init__(parent)
    def setup(self):
        log("capewire setup")
        QTimer.singleShot(2000, self.build)
    def createActions(self, window):
        log("capewire createActions")
    def build(self):
        try:
            app = Krita.instance()
            log("build start window=", app.activeWindow())
            doc = app.createDocument(550, 750, "Cape Jones movement test", "RGBA", "U8", "", 72.0)
            doc.setBatchmode(True)
            app.activeWindow().addView(doc)
            doc.setFramesPerSecond(12)
            node = doc.createNode("Cape Jones", "paintLayer")
            doc.rootNode().addChildNode(node, None)
            node.enableAnimation()
            doc.setActiveNode(node)
            files = [os.path.join(WORK, "frames", f"cape_{i:02d}.png") for i in range(12)]
            ok = doc.importAnimation(files, 0, 1)
            log("importAnimation ok=", ok, "len=", doc.animationLength(),
                "keyframes=", [node.hasKeyframeAtTime(i) for i in range(12)])
            doc.setPlayBackRange(0, 11)
            doc.setFullClipRangeStartTime(0); doc.setFullClipRangeEndTime(11)
            out = os.environ.get("CAPE_OUT", "/opt/tools-industry-wire/krita-out/cape-jones.kra")
            doc.setFileName(out); saved = doc.save()
            log("saved", out, saved, os.path.getsize(out) if os.path.exists(out) else -1)
            doc.close()
        except Exception:
            log(traceback.format_exc())
        finally:
            QApplication.quit()
Scripter.addExtension(CapeWire(Application))
