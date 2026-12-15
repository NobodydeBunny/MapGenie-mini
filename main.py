import sys, traceback
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtGui import QIcon
from app.browser import make_profile
from app.logic import resource_path
from app.viewer import Viewer

def main():
    app = QApplication(sys.argv)
    app.setOrganizationName("MapGenieMini")
    app.setApplicationName("MapGenieMini")
    app.setWindowIcon(QIcon(resource_path("resources/icons/app.png")))
    if sys.platform == "win32":  # lets the taskbar show our icon, not Python's
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("MapGenieMini.Viewer")

    def on_error(kind, value, tb):
        QMessageBox.critical(None, "MapGenie Mini", "".join(traceback.format_exception(kind, value, tb)))
    sys.excepthook = on_error

    profile, blocker = make_profile(app)
    window = Viewer(profile, blocker)
    window.show()
    code = app.exec()
    del window  # pages must be destroyed before their profile
    return code

if __name__ == "__main__":
    sys.exit(main())
