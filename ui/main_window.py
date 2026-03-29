import wx
from typing import Union

class MainWindow(wx.Frame):
    def __init__(self, app):
        super().__init__(None, title='Performance Report Generator')

        self.app = app
        # Create all UI
        self.init_ui()

        # initialize the core module after some time
        wx.CallLater(600, self.app.set_core)

        # close the startup_window and show the main_window after some time
        wx.CallLater(3000, self.app.ui.show_main_window)



    def init_ui(self):
        self.panel = wx.Panel(self)
        self.font = wx.Font(8, wx.FONTFAMILY_SWISS, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL, faceName='Tahoma')

        # Sizer Stuff
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        upper_sizer = wx.FlexGridSizer(rows=3, cols=2, vgap=10, hgap=10)
        buttons_sizer = wx.BoxSizer()

        # Widgets for upper sizer
        self.action_text = wx.StaticText(self.panel, label='No action yet')
        self.action_progress_gauge = wx.Gauge(self.panel)
        self.file_info_textctrl = wx.TextCtrl(self.panel, style=wx.TE_MULTILINE|wx.TE_READONLY)

        # Radio buttons for main_sizer
        self.generate_options_radiobox = wx.RadioBox(self.panel, label='Generate report for', choices=[
            'Monthly performance', 'Repeated tickets'], majorDimension=1)

        # Widgets (buttons) for buttons_sizer
        self.open_button = wx.Button(self.panel, label='Open')
        self.generate_button = wx.Button(self.panel, label='Generate')
        self.visualize_button = wx.Button(self.panel, label='Visualize')
        self.save_button = wx.Button(self.panel, label='Save')

        # Binding the buttons
        self.open_button.Bind(wx.EVT_BUTTON, self.on_open)
        self.generate_button.Bind(wx.EVT_BUTTON, self.on_generate)
        self.visualize_button.Bind(wx.EVT_BUTTON, self.on_visualize)
        self.save_button.Bind(wx.EVT_BUTTON, self.on_save)

        # Adding widgets in upper_sizer
        upper_sizer.Add(wx.StaticText(self.panel, label='Action'))
        upper_sizer.Add(self.action_text)
        upper_sizer.Add(wx.StaticText(self.panel, label='Progress'))
        upper_sizer.Add(self.action_progress_gauge, flag=wx.EXPAND)
        upper_sizer.Add(wx.StaticText(self.panel, label='Quick Stats'))
        upper_sizer.Add(self.file_info_textctrl, 1, wx.EXPAND)
        main_sizer.Add(upper_sizer, 1, wx.EXPAND | wx.ALL, border=10)

        upper_sizer.AddGrowableCol(1, 1)
        upper_sizer.AddGrowableRow(2, 1)

        # Adding separator and radiobox
        main_sizer.Add(wx.StaticLine(self.panel), flag=wx.EXPAND | wx.ALL, border=10)
        main_sizer.Add(self.generate_options_radiobox, flag=wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, border=10)

        # Adding widgets in buttons_sizer
        buttons_sizer.Add(self.open_button)
        buttons_sizer.AddSpacer(10)
        buttons_sizer.Add(self.generate_button)
        buttons_sizer.AddSpacer(10)
        buttons_sizer.Add(self.visualize_button)
        buttons_sizer.AddSpacer(10)
        buttons_sizer.Add(self.save_button)
        main_sizer.AddSpacer(20)
        main_sizer.Add(buttons_sizer, flag=wx.ALL | wx.ALIGN_RIGHT, border=10)

        self.panel.SetSizer(main_sizer)

        # Change the font of all widgets
        self.change_font(self)

        # Disable some buttons for default
        self.set_buttons_states(generate=False, visualize=False, save=False)

        self.SetMinClientSize(wx.Size(400, 400))
        self.SetClientSize(wx.Size(600, 600))
        self.SetIcon(wx.Icon('assets/img/logo.ico'))
        self.Center()


    def change_font(self, widget):
        widget.SetFont(self.font)
        for child in widget.GetChildren():
            self.change_font(child)


    def on_open(self, event):
        # Open the file open dialog
        file_dialog = wx.FileDialog(self, 'Select file',
                                    wildcard='Supported data files (xlsx, csv)|*.xlsx;*.csv')

        if file_dialog.ShowModal() == wx.ID_CANCEL:
            return

        response = self.app.core.analyzer.open_file(path=file_dialog.GetPath())

        if not response['success']:
            wx.MessageBox(response['msg_info']['message'], response['msg_info']['title'], wx.ICON_ERROR)


    def set_values(
        self, action: Union[str, None] = None, progress: Union[int, None] = None,
        quick_stats: Union[str, None] = None
    ):
        if action: self.action_text.SetLabel(action)
        if progress is not None: self.action_progress_gauge.SetValue(progress)
        if quick_stats is not None: self.file_info_textctrl.SetValue(quick_stats)


    def on_generate(self, event):
        self.app.core.analyzer.generate_data()

    def on_visualize(self, event):
        self.set_cursor('busy')
        from matplotlib.backends.backend_wxagg import (
            FigureCanvasWxAgg as FigureCanvas,
            NavigationToolbar2WxAgg as NavigationToolbar
        )
        from matplotlib.figure import Figure

        visualize_dialog = wx.Dialog(self, title='Visualize data', style=wx.DEFAULT_FRAME_STYLE )

        panel = wx.ScrolledWindow(visualize_dialog)
        panel.SetScrollRate(10, 10)
        panel.SetBackgroundStyle(wx.BG_STYLE_COLOUR)
        panel.SetBackgroundColour(wx.Colour(255, 255, 255))
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        panel.SetSizer(main_sizer)

        # data
        data = self.app.core.misc.get_visualization_data()

        for i, (title, d) in enumerate(data.items()):
            fig = Figure()

            ax = fig.add_subplot(111)
            ax.plot(d[0], d[1], marker='o')
            ax.tick_params('x', labelrotation=90)
            ax.set_title(title)
            ax.set_xlabel('Cities')
            ax.set_ylabel('No of Tickets')
            ax.grid(True)

            fig.tight_layout()

            canvas = FigureCanvas(panel, -1, fig)

            # add navigation toolbar
            toolbar = NavigationToolbar(canvas)
            toolbar.SetMinSize(wx.Size(400, -1))
            toolbar.Realize()
            for child in toolbar.GetChildren():
                if isinstance(child, wx.StaticText):
                    toolbar.RemoveChild(child)
                    child.Reparent(toolbar)
                    child.SetFont(wx.Font(
                        10, wx.FONTFAMILY_SWISS, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL, faceName='Tahoma'
                    ))
                    child.SetPosition(wx.Point(toolbar.GetSize().width - 200, 8))
                    break

            if not i: main_sizer.AddSpacer(50)

            main_sizer.Add(toolbar, 0, wx.EXPAND|wx.RIGHT|wx.LEFT, border=100)
            main_sizer.Add(canvas, 1, wx.EXPAND)
            main_sizer.AddSpacer(50)

        main_sizer.FitInside(panel)


        visualize_dialog.SetClientSize(wx.Size(800, 600))
        visualize_dialog.CenterOnParent()
        visualize_dialog.Maximize()
        self.set_cursor('default')
        visualize_dialog.ShowModal()


    def on_save(self, event):
        # Open the file save as dialog
        file_dialog = wx.FileDialog(
            self, 'Save file as',
            wildcard='Excel files (xlsx)|*.xlsx',
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT
        )

        if file_dialog.ShowModal() == wx.ID_CANCEL:
            return

        path = file_dialog.GetPath()

        # write the file
        response = self.app.core.writer.write_file(path, self.generate_options_radiobox.GetSelection())

        if not response['success']:
            wx.MessageBox(response['msg_info']['message'], response['msg_info']['title'], wx.ICON_ERROR)


    def set_buttons_states(
            self, generate: Union[bool, None]=None, visualize: Union[bool, None]=None, save: Union[bool, None]=None
    ):
        if generate is not None: self.generate_button.Enable(generate)
        if visualize is not None: self.visualize_button.Enable(visualize)
        if save is not None: self.save_button.Enable(save)


    def set_cursor(self, cursor: str):
        if cursor == 'busy':
            self.SetCursor(wx.Cursor(wx.CURSOR_WATCH))

        else:
            self.SetCursor(wx.Cursor(wx.NullCursor))


    def ask_file_open(self, path):
        response = wx.MessageBox(
            'File saved successfully!\nOpen it?',
            'Open generated file',
            wx.ICON_INFORMATION|wx.YES_NO
        )

        if response == wx.YES:
            self.app.core.misc.open_file(path=path)
