import wx
from ui import UI


class App:
    def __init__(self):
        self.wx_app = wx.App()
        self.ui = UI(self)
        self.core = None


    def set_core(self):
        from core import Core
        self.core = Core(self)


app = App()
app.wx_app.MainLoop()
