from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QMainWindow
from PyQt5.QtCore import Qt

import pyqtgraph as pg

from monitor import AttributeMonitor
from status_dock import StatusDock


class MainWindow(QMainWindow):

    def __init__(self, configs, refresh_period_ms=200,):
        super().__init__()
        self.setWindowTitle("Tango Attribute Plotter")
        axis = pg.DateAxisItem()
        self.plot_widget = pg.PlotWidget(axisItems={"bottom": axis})
        self.setCentralWidget(self.plot_widget)
        self.monitors = []
        for config in configs:
            monitor = AttributeMonitor(config, self.plot_widget.getPlotItem(),)
            self.monitors.append(monitor)
            monitor.start()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_plots)
        self.timer.start(refresh_period_ms)
        self.status_dock = StatusDock(self)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.status_dock,)
        self.status_dock.initialize(self.monitors)
        self.status_dock.color_changed.connect(self.change_curve_color)
        self.status_dock.marker_changed.connect(self.change_marker)

    def change_curve_color(self, monitor, color,):
        monitor.config.color = color
        monitor.update_style()
    
    def change_marker(self, monitor, marker_name):
        monitor.config.marker = marker_name
        monitor.update_style()

    def update_plots(self):
        for monitor in self.monitors:
            monitor.update_curve()
        self.status_dock.update_status(self.monitors)

    def closeEvent(self, event):
        self.timer.stop()
        for monitor in self.monitors:
            monitor.stop()
        event.accept()