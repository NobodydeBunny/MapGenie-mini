from PySide6.QtWebEngineCore import QWebEngineUrlRequestInterceptor
from .logic import is_blocked, resource_path

def load_domains():
    try:
        with open(resource_path("resources/blocklist.txt"), encoding="utf-8") as f:
            return {l.strip().lower() for l in f if l.strip() and not l.startswith("#")}
    except OSError:
        return set()

class AdBlocker(QWebEngineUrlRequestInterceptor):
    """Blocks requests to listed ad domains. A set lookup per request, no polling."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.enabled = True
        self.domains = load_domains()

    def interceptRequest(self, info):
        if self.enabled and is_blocked(info.requestUrl().host(), self.domains):
            info.block(True)
