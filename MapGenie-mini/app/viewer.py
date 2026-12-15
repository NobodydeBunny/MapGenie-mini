from PySide6.QtCore import Qt, QRect, QSettings, QTimer, QUrl
from PySide6.QtGui import QAction, QGuiApplication, QIcon, QKeySequence, QPixmap
from PySide6.QtNetwork import QNetworkInformation
from PySide6.QtWebEngineCore import QWebEnginePage
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QSizeGrip, QVBoxLayout, QWidget)
from .adblock import AdBlocker
from .browser import Page
from .logic import DEFAULT_URL, clamp, clean_url, resource_path

STYLE = """
QWidget { background:#15171c; color:#ddd; }
QPushButton, QComboBox, QLineEdit { background:#23262e; border:0; padding:4px 8px; border-radius:3px; }
QPushButton:hover, QPushButton:checked { background:#3a4050; }
QLabel#brand { color:#f5a623; font-weight:bold; letter-spacing:1px; padding:0 6px; }
QLabel#offline { background:#8a5a00; color:white; padding:4px; }
"""

class Bar(QWidget):
    """Toolbar that drags the window when borderless."""
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton and self.window().windowHandle():
            self.window().windowHandle().startSystemMove()

class Viewer(QWidget):
    def __init__(self, profile):
        super().__init__()
        self.profile = profile
        self.cfg = QSettings(QSettings.Format.IniFormat, QSettings.Scope.UserScope,
                             "MapGenieMini", "settings")
        self.zoom = self.cfg.value("zoom", 1.0, float)
        self.setWindowTitle("MapGenie Mini")
        self.setWindowIcon(QIcon(resource_path("resources/icons/app.png")))
        self.setStyleSheet(STYLE)
        self.last_good = None  # (screen name, QRect) of the last settled position
        self.settle = QTimer(self, singleShot=True)
        self.settle.timeout.connect(self.recover)
        self.remember = QTimer(self, singleShot=True, interval=1000)
        self.remember.timeout.connect(self.note_position)

        self.view = QWebEngineView(self)
        self.view.setPage(Page(profile, self.view))
        self.view.loadFinished.connect(self.loaded)
        self.view.page().renderProcessTerminated.connect(
            lambda *_: self.warn("The page renderer stopped. Press F5."))

        self.bar = Bar(self)
        row = QHBoxLayout(self.bar)
        row.setContentsMargins(4, 3, 4, 3)
        def button(text, tip, fn, checkable=False):
            b = QPushButton(text)
            b.setToolTip(tip)
            b.setCheckable(checkable)
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            b.clicked.connect(lambda *_: fn())
            row.addWidget(b)
            return b
        logo = QLabel()
        logo.setPixmap(QPixmap(resource_path("resources/icons/app.png")).scaledToHeight(
            22, Qt.TransformationMode.SmoothTransformation))
        row.addWidget(logo)
        row.addWidget(QLabel("MAPGENIE MINI", objectName="brand"))
        button("◀", "Back", lambda: self.view.back())
        button("▶", "Forward", lambda: self.view.forward())
        button("⟳", "Refresh (F5)", self.view.reload)
        button("⌂", "Home map", lambda: self.view.load(QUrl(DEFAULT_URL)))
        self.address = QLineEdit()
        self.address.returnPressed.connect(self.go)
        row.addWidget(self.address, 1)
        button("−", "Zoom out", lambda: self.set_zoom(self.zoom - 0.1))
        button("+", "Zoom in", lambda: self.set_zoom(self.zoom + 0.1))
        self.screens = QComboBox()
        self.screens.activated.connect(self.move_to_screen)
        row.addWidget(self.screens)
        self.top_btn = button("Top", "Always on top (F8)", self.toggle_top, True)
        self.frame_btn = button("Borderless", "Borderless", self.toggle_frame, True)
        button("⛶", "Fullscreen (F11)", self.toggle_full)
        self.ads_btn = button("Block ads", "Block known ad domains", self.toggle_ads, True)
        button("Clear cache", "Keeps cookies and saved storage", profile.clearHttpCache)
        button("✕", "Close", self.close)

        self.blocker = profile.findChild(AdBlocker)
        on = self.cfg.value("adblock", True, bool)
        self.blocker.enabled = on
        self.ads_btn.setChecked(on)

        self.offline = QLabel(objectName="offline")
        self.offline.hide()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.bar)
        layout.addWidget(self.offline)
        layout.addWidget(self.view, 1)
        layout.addWidget(QSizeGrip(self), 0, Qt.AlignmentFlag.AlignRight)

        def shortcut(keys, fn):
            a = QAction(self)
            a.setShortcuts([QKeySequence(k) for k in keys])
            a.triggered.connect(lambda *_: fn())
            self.addAction(a)
            return a
        shortcut(["F5"], self.view.reload)
        shortcut(["F11"], self.toggle_full)
        shortcut(["F8"], self.toggle_top)
        shortcut(["F9"], self.bring_to_primary)  # panic key: pull window to main monitor
        shortcut(["Ctrl++", "Ctrl+="], lambda: self.set_zoom(self.zoom + 0.1))
        shortcut(["Ctrl+-"], lambda: self.set_zoom(self.zoom - 0.1))
        shortcut(["Ctrl+0"], lambda: self.set_zoom(1.0))
        self.esc = shortcut(["Escape"], self.toggle_full)
        self.esc.setEnabled(False)  # the website keeps Escape when not fullscreen

        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, self.cfg.value("top", False, bool))
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, self.cfg.value("frameless", False, bool))
        self.top_btn.setChecked(self.cfg.value("top", False, bool))
        self.frame_btn.setChecked(self.cfg.value("frameless", False, bool))
        self.restore()

        app = QGuiApplication.instance()
        app.screenAdded.connect(self.screens_event)
        app.screenRemoved.connect(self.screens_event)
        self.fill_screens()

        if QNetworkInformation.loadDefaultBackend():  # event-driven, no polling
            QNetworkInformation.instance().reachabilityChanged.connect(self.network)

        url = clean_url(self.cfg.value("url", DEFAULT_URL)) or DEFAULT_URL
        self.address.setText(url)
        self.view.load(QUrl(url))

    # --- page ---
    def toggle_ads(self):
        self.blocker.enabled = self.ads_btn.isChecked()
        self.cfg.setValue("adblock", self.blocker.enabled)
        self.view.reload()

    def go(self):
        url = clean_url(self.address.text())
        if url:
            self.view.load(QUrl(url))
        else:
            self.warn("Enter an https://mapgenie.io address.")

    def warn(self, text):
        self.offline.setText(text)
        self.offline.show()

    def loaded(self, ok):
        self.view.setZoomFactor(self.zoom)
        url = self.view.url().toString()
        if ok:
            self.offline.hide()
            if clean_url(url):
                self.cfg.setValue("url", url)
                self.address.setText(url)
        else:
            self.warn("Page failed to load. Check your connection, then press F5.")

    def network(self, state):
        R = QNetworkInformation.Reachability
        if state in (R.Disconnected, R.Local):
            self.warn("Offline: only cached content may appear.")
        elif state == R.Online and not self.offline.isHidden():
            self.warn("Back online. Press F5 to reload.")

    def set_zoom(self, z):
        self.zoom = round(max(0.25, min(z, 5.0)), 2)
        self.view.setZoomFactor(self.zoom)
        self.cfg.setValue("zoom", self.zoom)

    # --- window and monitors ---
    def fit(self, rect):
        screen = QGuiApplication.screenAt(rect.center()) or QGuiApplication.primaryScreen()
        a = screen.availableGeometry()
        # leave room for the native title bar
        top = 0 if self.windowFlags() & Qt.WindowType.FramelessWindowHint else 32
        self.setGeometry(*clamp(rect.getRect(), (a.x(), a.y() + top, a.width(), a.height() - top)))

    def restore(self):
        saved = self.cfg.value("geometry")
        if isinstance(saved, QRect):
            self.fit(saved)
        else:
            a = QGuiApplication.screens()[-1].availableGeometry()
            self.fit(a.adjusted(40, 40, -40, -40))

    def fill_screens(self):
        self.screens.clear()
        for i, sc in enumerate(QGuiApplication.screens(), 1):
            self.screens.addItem(f"Display {i} ({sc.size().width()}×{sc.size().height()})")
        cur = self.screen()
        if cur in QGuiApplication.screens():
            self.screens.setCurrentIndex(QGuiApplication.screens().index(cur))

    def screens_event(self, *_):
        self.remember.stop()   # don't record the position Windows auto-moved us to
        self.settle.start(700)  # wait for Windows to finish rearranging

    def recover(self):
        """Monitor lost or returned: never stay stranded, go back home when it returns."""
        self.fill_screens()
        screens = QGuiApplication.screens()
        home = None
        if self.last_good:
            home = next((sc for sc in screens if sc.name() == self.last_good[0]), None)
        if home and self.screen().name() != home.name() and not self.isFullScreen():
            self.fit(self.last_good[1])
        elif QGuiApplication.screenAt(self.frameGeometry().center()) is None:
            self.bring_to_primary()
        elif not self.isFullScreen():
            self.fit(self.geometry())
        self.remember.start()

    def bring_to_primary(self):
        if self.isFullScreen():
            self.toggle_full()
        self.showNormal()
        a = QGuiApplication.primaryScreen().availableGeometry()
        self.fit(a.adjusted(40, 40, -40, -40))

    def note_position(self):
        if not self.isFullScreen() and not self.isMaximized():
            self.last_good = (self.screen().name(), self.geometry())

    def moveEvent(self, e):
        super().moveEvent(e)
        self.remember.start()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.remember.start()

    def move_to_screen(self, i):
        if self.isFullScreen():
            self.toggle_full()
        self.showNormal()
        a = QGuiApplication.screens()[i].availableGeometry()
        self.fit(a.adjusted(40, 40, -40, -40))

    def toggle_flag(self, flag, button, key):
        on = not bool(self.windowFlags() & flag)
        self.setWindowFlag(flag, on)
        button.setChecked(on)
        self.cfg.setValue(key, on)
        self.show()

    def toggle_top(self):
        self.toggle_flag(Qt.WindowType.WindowStaysOnTopHint, self.top_btn, "top")

    def toggle_frame(self):
        self.toggle_flag(Qt.WindowType.FramelessWindowHint, self.frame_btn, "frameless")

    def toggle_full(self):
        full = not self.isFullScreen()
        self.showFullScreen() if full else self.showNormal()
        self.bar.setVisible(not full)
        self.esc.setEnabled(full)

    def closeEvent(self, e):
        if not self.settle.isActive():
            self.note_position()
        rect = self.last_good[1] if self.last_good else self.normalGeometry()
        self.cfg.setValue("geometry", rect)
        super().closeEvent(e)
