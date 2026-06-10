import pyqtgraph as pg

from models import AttributeConfig
from poller import TangoPoller

QUALITY_NAMES = {
    0: "VALID",
    1: "INVALID",
    2: "ALARM",
    3: "CHANGING",
    4: "WARNING",
}

MARKERS = {
    "None": None,
    "Circle": "o",
    "Square": "s",
    "Triangle": "t",
    "Diamond": "d",
    "Cross": "x",
    "Plus": "+",
}

class AttributeMonitor:

    def __init__(self, config: AttributeConfig, plot_item: pg.PlotItem,):

        self.config = config
        self.poller = TangoPoller(
            attribute_name=config.attribute,
            poll_period_ms=config.poll_period_ms,
            history_length=config.history_length,
        )
        self.curve = plot_item.plot(name=config.display_name, pen=pg.mkPen(config.color, width=2),)
        self.curve.setDownsampling(auto=True)
        self.curve.setClipToView(True)
        self.update_style()

    def start(self):
        self.poller.start()

    def stop(self):
        self.poller.stop()
        self.poller.wait()

    def update_curve(self):
        snapshot = self.poller.buffer.snapshot()
        self.curve.setData(
            x=snapshot.timestamps,
            y=snapshot.values,
        )
    
    def apply_style(self):
        symbol = MARKERS[self.config.marker]
        self.curve.setSymbol(symbol)
        self.curve.setPen(pg.mkPen(self.config.color, width=2))

    def update_style(self):
        symbol = MARKERS.get(self.config.marker, None)
        self.curve.setPen(pg.mkPen( self.config.color, width=2,))
        self.curve.setSymbol(symbol)
        if symbol is not None:
            self.curve.setSymbolBrush(self.config.color)
            self.curve.setSymbolPen(self.config.color)
            self.curve.setSymbolSize(8)

    @property
    def status(self):
        return {
            "value": self.poller.last_value,
            "connected": self.poller.connected,
            "age": self.poller.last_update_age,
        }
    
    @property
    def unit(self):
        if self.config.unit:
            return self.config.unit
        if self.poller.unit:
            return self.poller.unit
        return None