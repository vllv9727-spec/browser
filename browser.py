#!/usr/bin/env python3
import sys
from PyQt5.QtCore import QUrl, Qt
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QToolBar, QAction,
    QLineEdit, QTabWidget, QProgressBar, QShortcut
)
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEnginePage, QWebEngineProfile

HOME_HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>STOPlien Browser</title>
<style>
  body { background: #121216; color: #fff; font-family: sans-serif; display: flex; flex-direction: column; align-items: center; justify-content: center; height: 90vh; margin: 0; }
  .logo { background: #dc1414; border: 4px solid #fff; padding: 18px 34px; font-size: 38px; font-weight: bold; border-radius: 14px; margin-bottom: 20px; box-shadow: 0 0 25px rgba(220,20,20,0.6); }
  h1 { margin: 0 0 25px 0; font-size: 26px; color: #f5c211; }
  form { display: flex; width: 90%; max-width: 560px; }
  input { flex: 1; padding: 14px 18px; font-size: 16px; border: 2px solid #dc1414; border-radius: 10px 0 0 10px; background: #1e1e24; color: #fff; outline: none; }
  button { padding: 14px 24px; font-size: 16px; font-weight: bold; background: #dc1414; color: #fff; border: none; border-radius: 0 10px 10px 0; cursor: pointer; }
  button:hover { background: #b01010; }
</style></head><body>
  <div class="logo">STOP</div><h1>STOPlien Browser — Release 2.0</h1>
  <form action="https://duckduckgo.com" method="get">
    <input type="text" name="q" placeholder="Поиск в интернете или введите адрес..." autofocus>
    <button type="submit">Найти</button>
  </form></body></html>"""

DARK_STYLE = """
QMainWindow { background-color: #121216; }
QToolBar { background-color: #1e1e24; border-bottom: 1px solid #2d2d35; spacing: 6px; padding: 4px; }
QToolButton { color: #ffffff; background: transparent; border-radius: 4px; padding: 4px 8px; font-size: 15px; }
QToolButton:hover { background-color: #2d2d35; }
QLineEdit { background-color: #121216; color: #ffffff; border: 1px solid #3a3a45; border-radius: 6px; padding: 5px 10px; font-size: 14px; }
QLineEdit:focus { border: 1px solid #dc1414; }
QTabWidget::pane { border: none; }
QTabBar::tab { background: #1e1e24; color: #aaaaaa; padding: 8px 14px; border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 2px; }
QTabBar::tab:selected { background: #2d2d35; color: #ffffff; border-bottom: 2px solid #dc1414; }
QProgressBar { border: none; background: #121216; height: 2px; }
QProgressBar::chunk { background-color: #dc1414; }
"""

class CustomWebView(QWebEngineView):
    def __init__(self, browser_window):
        super().__init__()
        self.browser_window = browser_window

    def createWindow(self, _type):
        return self.browser_window.add_tab()

class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("STOPlien Browser 2.0")
        self.resize(1200, 760)
        self.setStyleSheet(DARK_STYLE)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.update_url)
        self.setCentralWidget(self.tabs)

        nav = QToolBar()
        nav.setMovable(False)
        self.addToolBar(nav)

        actions = [
            ("◀", "Назад", lambda: self.cur().back()),
            ("▶", "Вперёд", lambda: self.cur().forward()),
            ("↻", "Обновить", lambda: self.cur().reload()),
            ("🏠", "Домой", self.home),
            ("➕", "Новая вкладка", lambda: self.add_tab())
        ]
        for text, tip, fn in actions:
            act = QAction(text, self)
            act.setToolTip(tip)
            act.triggered.connect(fn)
            nav.addAction(act)

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Введите URL или поисковый запрос...")
        self.url_bar.returnPressed.connect(self.nav_to)
        nav.addWidget(self.url_bar)

        self.progress = QProgressBar()
        self.progress.setMaximum(100)
        self.progress.hide()
        self.statusBar().addPermanentWidget(self.progress, 1)
        self.statusBar().setMaximumHeight(4)

        self.setup_shortcuts()
        self.add_tab()

    def setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+T"), self, lambda: self.add_tab())
        QShortcut(QKeySequence("Ctrl+W"), self, lambda: self.close_tab(self.tabs.currentIndex()))
        QShortcut(QKeySequence("Ctrl+R"), self, lambda: self.cur().reload())
        QShortcut(QKeySequence("Ctrl+L"), self, lambda: (self.url_bar.setFocus(), self.url_bar.selectAll()))

    def cur(self):
        return self.tabs.currentWidget()

    def add_tab(self, url=None):
        b = CustomWebView(self)
        if url:
            b.setUrl(QUrl(url))
        else:
            b.setHtml(HOME_HTML, QUrl("stoplien://home"))

        b.urlChanged.connect(lambda q, x=b: self.url_bar.setText(q.toString()) if x == self.cur() else None)
        b.titleChanged.connect(lambda t, x=b: self.tabs.setTabText(self.tabs.indexOf(x), (t[:18] + "…") if len(t) > 18 else t))
        b.loadStarted.connect(self.progress.show)
        b.loadProgress.connect(self.progress.setValue)
        b.loadFinished.connect(self.progress.hide)

        idx = self.tabs.addTab(b, "Новая вкладка")
        self.tabs.setCurrentIndex(idx)
        return b

    def close_tab(self, i):
        if self.tabs.count() > 1:
            widget = self.tabs.widget(i)
            self.tabs.removeTab(i)
            widget.deleteLater()

    def home(self):
        self.cur().setHtml(HOME_HTML, QUrl("stoplien://home"))
        self.url_bar.setText("stoplien://home")

    def nav_to(self):
        t = self.url_bar.text().strip()
        if not t:
            return
        if "." in t and " " not in t:
            self.cur().setUrl(QUrl(t if t.startswith("http") else "https://" + t))
        else:
            self.cur().setUrl(QUrl("https://duckduckgo.com" + t))

    def update_url(self, i):
        if self.cur():
            self.url_bar.setText(self.cur().url().toString())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = Browser()
    win.show()
    sys.exit(app.exec_())
