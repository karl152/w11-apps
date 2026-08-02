# Copyright (C) 2026 Karl Wesseler
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
# SPDX-License-Identifier: MIT

import wx, platform, argparse, psutil

if platform.system() == "Windows":
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
    base = wx.MiniFrame
else:
    base = wx.Frame

class WloadFrame(base):
    def __init__(self):
        super().__init__(None, title="wload", size=(250, 250))
        self.loads = [psutil.getloadavg()[0]]
        self.args = self.parseArgs()
        if self.args.foreground:
            self.TextColor = self.args.foreground
            self.GraphColor = self.args.foreground
        else:
            self.TextColor = wx.SystemSettings.GetColour(wx.SYS_COLOUR_WINDOWTEXT)
            self.GraphColor = wx.SystemSettings.GetColour(wx.SYS_COLOUR_HIGHLIGHT)
        if self.args.highlight:
            self.ScaleColor = self.args.highlight
        else:
            self.ScaleColor = wx.SystemSettings.GetColour(wx.SYS_COLOUR_WINDOWTEXT)
        self.panel = wx.Panel(self)
        self.timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self.updateLoads, self.timer)
        if self.args.update:
            self.timer.Start(self.args.update*1000)
        else:
            self.timer.Start(10000)
        self.panel.Bind(wx.EVT_PAINT, self.refresh)
    def updateLoads(self, _):
        self.loads.append(psutil.getloadavg()[0])
        self.panel.Refresh()
    def refresh(self, event):
        Width, Height = self.panel.GetClientSize()
        while True:
            if len(self.loads) > Width:
                if self.args.jumpscroll:
                    for i in range(self.args.jumpscroll):
                        if len(self.loads) > 0:
                            self.loads.pop(0)
                        else:
                            break
                else:
                    self.loads.pop(0)
            else:
                break
        ThingsToDraw = []
        for index, flt in enumerate(self.loads):
            ThingsToDraw.append((index, int(Height-flt*Height/(int(max(self.loads))+1))))
            if not self.args.flat:
                ThingsToDraw.append((index, Height))
        for point in ((len(self.loads)-1, Height), (0, Height), (0, int(self.loads[0]*Height/(int(max(self.loads))+1)))):
            ThingsToDraw.append(point)
        dc = wx.PaintDC(self.panel)
        if self.args.background:
            try:
                dc.SetBackground(wx.Brush(self.args.background))
                dc.Clear()
            except:
                print(f'Warning: Color name "{self.args.background}" is not defined')
        if self.args.scale or int(max(self.loads)) > 0:
            dc.SetPen(wx.Pen(self.ScaleColor))
            if self.args.scale:
                if (int(max(self.loads)))+1 > self.args.scale:
                    Scale = (int(max(self.loads)))+1
                else:
                    Scale = self.args.scale
            else:
                Scale = (int(max(self.loads)))+1
            for i in range(Scale):
                dc.DrawLine(0, int((Height/Scale)*(i+1)), Width, int((Height/Scale)*(i+1)))
        gc = wx.GraphicsContext.Create(dc)
        if not self.args.nolabel:
            gc.SetFont(gc.CreateFont(wx.SystemSettings.GetFont(wx.SYS_DEFAULT_GUI_FONT), self.TextColor))
            if self.args.label:
                Label = self.args.label
            else:
                Label = platform.node()
            gc.DrawText(Label, 4, 4)
        gc.SetBrush(wx.Brush(self.GraphColor))
        #gc.DrawLines(((50, 50), (100, 80), (Width, Height), (0, Height), (50, 50)))
        gc.DrawLines(tuple(ThingsToDraw))
    def parseArgs(self):
        parser = argparse.ArgumentParser(prog="wload")
        parser.add_argument("-background", type=str, help='background color')
        parser.add_argument("-foreground", type=str, help="graph color")
        parser.add_argument("-highlight", type=str, help="scale color")
        parser.add_argument("-update", type=int, help="interval between updates")
        parser.add_argument("-scale", type=int, help="number of scale lines")
        parser.add_argument("-label", type=str, help="annotation text")
        parser.add_argument("-nolabel", action="store_true", help="removes the label from above the chart")
        parser.add_argument("-jumpscroll", type=int, help="number of pixels to scroll on overflow")
        parser.add_argument("-flat", action="store_true", help="flattens the surface of the graph")
        return parser.parse_args()

app = wx.App()
frame = WloadFrame()
frame.Show()
app.MainLoop()
