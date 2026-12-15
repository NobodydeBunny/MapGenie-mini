from PySide6.QtCore import Qt
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from .adblock import AdBlocker

def make_profile(parent):
    p = QWebEngineProfile("mapgenie", parent)  # named = persisted on disk
    p.setHttpCacheType(QWebEngineProfile.HttpCacheType.DiskHttpCache)
    p.setHttpCacheMaximumSize(512 * 1024 * 1024)
    p.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)
    blocker = AdBlocker(p)
    p.setUrlRequestInterceptor(blocker)
    return p, blocker

class Page(QWebEnginePage):
    """Opens popups (e.g. social login) in a temporary window sharing the profile."""
    def createWindow(self, _type):
        popup = QWebEngineView(self.parent().window())
        popup.setWindowFlag(Qt.WindowType.Window)
        popup.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        page = Page(self.profile(), popup)
        popup.setPage(page)
        page.windowCloseRequested.connect(popup.close)
        popup.resize(600, 700)
        popup.show()
        return page
