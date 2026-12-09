# -*- coding: utf-8 -*-
"""Tracked-changes manuscript via LibreOffice document comparison (run with LibreOffice's bundled python):
    "C:\\Program Files\\LibreOffice\\program\\python.exe" make_tracked_lo.py <old.docx> <new.docx> <out.docx>
Opens the NEW document, compares it with the OLD one (.uno:CompareDocuments) and saves the result, with the differences as tracked changes, as Word 2007-365."""
import os
import subprocess
import sys
import time

import uno
from com.sun.star.beans import PropertyValue


def pv(name, value):
    p = PropertyValue(); p.Name = name; p.Value = value
    return p


def url(path):
    return uno.systemPathToFileUrl(os.path.abspath(path))


old, new, out = sys.argv[1:4]
soffice = r"C:\Program Files\LibreOffice\program\soffice.exe"
proc = subprocess.Popen([soffice, "--headless", "--invisible", "--norestore", "--nologo", "--accept=socket,host=127.0.0.1,port=2083;urp;"])
ctx = None
local = uno.getComponentContext()
resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
for _ in range(60):
    try:
        ctx = resolver.resolve("uno:socket,host=127.0.0.1,port=2083;urp;StarOffice.ComponentContext")
        break
    except Exception:
        time.sleep(1)
smgr = ctx.ServiceManager
desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
doc = desktop.loadComponentFromURL(url(new), "_blank", 0, (pv("Hidden", True),))
disp = smgr.createInstanceWithContext("com.sun.star.frame.DispatchHelper", ctx)
disp.executeDispatch(doc.getCurrentController().getFrame(), ".uno:CompareDocuments", "", 0, (pv("URL", url(old)), pv("NoAcceptDialog", True)))
n = doc.getRedlines().getCount() if hasattr(doc, "getRedlines") else -1
doc.storeToURL(url(out), (pv("FilterName", "MS Word 2007 XML"),))
doc.close(True)
try:
    desktop.terminate()
except Exception:
    pass
proc.wait(timeout=60)
print("tracked changes:", n, "->", out)
