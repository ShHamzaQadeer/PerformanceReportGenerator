import wx


class StartupWindow(wx.Frame):
    def __init__(self):
        super().__init__(None, style=0)

        self.startup_bitmap = wx.Bitmap('assets/img/startup.png')
        wx.StaticBitmap(self, bitmap=self.startup_bitmap, pos=wx.Point(0, 0))

        self.SetClientSize(wx.Size(400, 250))
        self.Center()
        self.Show()
