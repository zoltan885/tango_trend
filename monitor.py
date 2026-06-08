import pyqtgraph as pg

from models import AttributeConfig
from poller import TangoPoller


class AttributeMonitor:

    def __init__(
        self,
        config: AttributeConfig,
        plot_item: pg.PlotItem,
    ):

        self.config = config

        self.poller = TangoPoller(
            attribute_name=config.name,
            poll_period_ms=config.poll_period_ms,
            history_length=config.history_length,
        )

        self.curve = plot_item.plot(
            name=config.name,
            pen=pg.mkPen(config.color, width=2),
        )

        self.curve.setDownsampling(auto=True)
        self.curve.setClipToView(True)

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

    @property
    def status(self):

        return {
            "value": self.poller.last_value,
            "connected": self.poller.connected,
            "age": self.poller.last_update_age,
        }