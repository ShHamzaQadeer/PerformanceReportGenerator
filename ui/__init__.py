from .startup_window import StartupWindow
from .main_window import MainWindow
from wx import CallLater


class UI:
    def __init__(self, app):
        self.app = app
        self.startup_window = StartupWindow()
        self.main_window = None

        # initialize main_window after some time
        CallLater(600, self.init_main_window)


    def init_main_window(self):
        self.main_window = MainWindow(self.app)


    def show_main_window(self):
        self.startup_window.Close()
        self.main_window.Show()
