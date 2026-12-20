# Run via kritarunner -s build_kra (PYTHONPATH=this dir, CAPE_WORK=work dir)
import os, traceback
WORK = os.environ["CAPE_WORK"]
LOG = os.path.join(WORK, "krita", "plugin.log")
def log(*a):
    with open(LOG, "a") as f: f.write(" ".join(str(x) for x in a) + "\n")
log("module imported")
def __main__(*args):
    try:
        from krita import Krita
        app = Krita.instance()
        log("kritarunner start, app=", app)
        doc = app.createDocument(550, 750, "Cape Jones movement test", "RGBA", "U8", "", 72.0)
        doc.setBatchmode(True)
        try:
            app.activeWindow().addView(doc)
        except Exception as e:
            log("addView skipped:", e)
        doc.setFramesPerSecond(12)
        node = doc.createNode("Cape Jones", "paintLayer")
        doc.rootNode().addChildNode(node, None)
        node.enableAnimation()
        doc.setActiveNode(node)
        log("node", node, "animated", node.animated())
        # importAnimation segfaults headless (no view); paint keyframes manually.
        try:
            from PyQt6.QtGui import QImage
            from PyQt6.QtCore import QByteArray
        except Exception:
            from PyQt5.QtGui import QImage
            from PyQt5.QtCore import QByteArray
        for i in range(12):
            doc.setCurrentTime(i)
            img = QImage(os.path.join(WORK, "frames", f"cape_{i:02d}.png")).convertToFormat(QImage.Format.Format_ARGB32)
            ptr = img.bits(); ptr.setsize(img.sizeInBytes())
            node.setPixelData(QByteArray(bytes(ptr)), 0, 0, 550, 750)
            log("frame", i, "keyframe", node.hasKeyframeAtTime(i))
        doc.refreshProjection()
        log("animationLength=", doc.animationLength())
        doc.setPlaybackRange(0, 11)
        doc.setFullClipRangeStartTime(0)
        doc.setFullClipRangeEndTime(11)
        out = os.path.join(WORK, "krita", "cape-jones.kra")
        doc.setFileName(out)
        saved = doc.save()
        log("saved", out, saved, os.path.getsize(out) if os.path.exists(out) else -1)
        doc.close()
    except Exception:
        log(traceback.format_exc())
        raise
