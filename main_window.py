from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QMainWindow, QFileDialog, QAction, QActionGroup, QLabel
from PyQt5.QtCore import Qt
from datetime import datetime
import csv
import h5py

import pyqtgraph as pg

from monitor import AttributeMonitor, QUALITY_NAMES
from status_dock import StatusDock


LIVE_WINDOW_PRESETS = [5, 15, 30, 60]

class MainWindow(QMainWindow):

    def __init__(self, appconf):
        super().__init__()
        self.appconf = appconf
        #attributes = appconf.attributes
        #refresh_period_ms = appconf.refresh_period_ms
        #live_window_presets = appconf.live_window_presets
        self.setWindowTitle("Tango Attribute Plotter")
        axis = pg.DateAxisItem()
        self.plot_widget = pg.PlotWidget(axisItems={"bottom": axis})
        self.setCentralWidget(self.plot_widget)
        
        # fixed window pan
        #self.live_window_mode = None
        self.live_window_width = None

        self._updating_view = False
        viewbox = self.plot_widget.getViewBox()
        viewbox.sigRangeChangedManually.connect(self.on_manual_view_change)
        viewbox_context_menu = viewbox.menu

        live_window_menu = viewbox_context_menu.addMenu("Live window")
        self.window_action_group = QActionGroup(self)
        self.window_action_group.setExclusive(True)

        # add off
        self.live_window_off_action = live_window_menu.addAction("Off")
        self.live_window_off_action.setCheckable(True)
        self.live_window_off_action.setData(None)
        self.window_action_group.addAction(self.live_window_off_action)
        # add current
        action = live_window_menu.addAction("Current")
        action.setCheckable(True)
        action.setData("current")
        self.window_action_group.addAction(action)
        # add presets
        for minutes in self.appconf.live_window_presets:
            action = live_window_menu.addAction(f"{minutes} min")
            action.setCheckable(True)
            action.setData(minutes*60)
            self.window_action_group.addAction(action)
        self.window_action_group.triggered.connect(self.on_live_window_selected)
        self.live_window_off_action.setChecked(True)

        self.monitors = []
        for attr in self.appconf.attributes:
            monitor = AttributeMonitor(attr, self.plot_widget.getPlotItem(),)
            self.monitors.append(monitor)
            monitor.start()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_plots)
        self.timer.start(self.appconf.refresh_period_ms)
        self.status_dock = StatusDock(self)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.status_dock,)
        self.status_dock.initialize(self.monitors)
        self.status_dock.color_changed.connect(self.change_curve_color)
        self.status_dock.marker_changed.connect(self.change_marker)
        file_menu = self.menuBar().addMenu("&File")
        save_action = QAction("Export CSV...", self, )
        save_action.triggered.connect(self.export_csv)
        file_menu.addAction(save_action)

        # crosshair
        self.crosshair_enabled = False
        crosshair_pen = pg.mkPen(color=(180, 180, 180),width=1,)
        self.crosshair_vline = pg.InfiniteLine(angle=90, movable=False, pen=crosshair_pen)
        self.crosshair_hline = pg.InfiniteLine(angle=0, movable=False, pen=crosshair_pen)
        self.crosshair_vline.hide()
        self.crosshair_hline.hide()
        self.plot_widget.addItem(self.crosshair_vline, ignoreBounds=True,)
        self.plot_widget.addItem(self.crosshair_hline,ignoreBounds=True,)
        self.mouse_proxy = pg.SignalProxy(
            self.plot_widget.scene().sigMouseMoved,
            rateLimit=60,
            slot=self.on_mouse_moved,
            )
        # add to the menu
        self.crosshair_action = QAction("Crosshair",self,)
        self.crosshair_action.setCheckable(True)
        self.crosshair_action.toggled.connect(self.set_crosshair_enabled)
        viewbox_context_menu.addAction(self.crosshair_action)
        
        # status bar
        self.statusBar()
        self.cursor_label = QLabel("")
        self.statusBar().addPermanentWidget(self.cursor_label)


        
    def on_mouse_moved(self, evt):
        pos = evt[0]
        vb = self.plot_widget.getViewBox()
        if not self.plot_widget.sceneBoundingRect().contains(pos):
            self.crosshair_vline.hide()
            self.crosshair_hline.hide()
            self.cursor_label.clear()
            return
        point = vb.mapSceneToView(pos)
        timestamp = datetime.fromtimestamp(point.x())
        self.cursor_label.setText(f"{timestamp:%H:%M:%S}   {point.y():.6g}")
        if self.crosshair_enabled:
            self.crosshair_vline.show()
            self.crosshair_hline.show()
            self.crosshair_vline.setPos(point.x())
            self.crosshair_hline.setPos(point.y())


    def set_crosshair_enabled(self,enabled,):
        self.crosshair_enabled = enabled
        if not enabled:
            self.crosshair_vline.hide()
            self.crosshair_hline.hide()
        # self.crosshair_vline.setVisible(enabled)
        # self.crosshair_hline.setVisible(enabled)

    def on_live_window_selected(self, action,):
        mode = action.data()
        self.set_live_window(mode)


    def set_live_window(self, mode):
        if mode is None:
            self.live_window_width = None
            return
        newest = self._get_newest_timestamp()
        if newest is None:
            return
        if mode == "current":
            xmin, xmax = (self.plot_widget.getViewBox().viewRange()[0])
            self.live_window_width = (xmax - xmin)
        else:
            self.live_window_width = float(mode)
        oldest = self._get_oldest_timestamp()
        step = self.live_window_width / 20.0
        if oldest is None:
            return

        history_span = newest - oldest
        if history_span < self.live_window_width:
            xmin = oldest - step
            xmax = (oldest + self.live_window_width - step)
        else:
            xmin = (newest - self.live_window_width + step)
            xmax = newest + step

        # xmin = (newest - self.live_window_width + step)
        # xmax = newest + step
        self._updating_view = True
        try:
            self.plot_widget.getViewBox().setXRange(xmin, xmax, padding=0,)
        finally:
            self._updating_view = False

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
        self.update_fixed_window()

    def _get_newest_timestamp(self):
        newest = None
        for monitor in self.monitors:
            ts = monitor.poller.last_timestamp
            if ts is None:
                continue
            if newest is None or ts > newest:
                newest = ts
        return newest
    
    def _get_oldest_timestamp(self):
        oldest = None
        for monitor in self.monitors:
            snapshot = monitor.poller.buffer.snapshot()
            if len(snapshot.timestamps) == 0:
                continue
            ts = snapshot.timestamps.min()
            if oldest is None or ts < oldest:
                oldest = ts
        return oldest

    def update_fixed_window(self):
        if self.live_window_width is None:
            return
        newest = self._get_newest_timestamp()
        if newest is None:
            return
        viewbox = self.plot_widget.getViewBox()
        xmin, xmax = viewbox.viewRange()[0]
        step = self.live_window_width / 20.0
        right_margin = step
        if newest > (xmax - right_margin):
            while newest > (xmax - right_margin):
                xmin += step
                xmax += step
            self._updating_view = True
            try:
                viewbox.setXRange(xmin, xmax, padding=0,)
            finally:
                self._updating_view = False

    def on_manual_view_change(self):
        if self._updating_view:
            return
        if self.live_window_width is None:
            return
        #self.live_window_mode = None
        self.live_window_width = None
        self.live_window_off_action.setChecked(True)

    def export_csv(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Export Data", "", "CSV Files (*.csv)",)
        if not filename:
            return
        with open(filename, "w", newline="",) as f:
            writer = csv.writer(f)
            writer.writerow(["attribute", "alias", "timestamp", "value", "quality",])
            for monitor in self.monitors:
                snapshot = (monitor.poller.buffer.snapshot())
                attr = monitor.config.attribute
                alias = monitor.config.display_name
                if alias == attr:
                    alias="None"
                for ts, val, qual in zip(snapshot.timestamps, snapshot.values, snapshot.qualities,):
                    iso_time = datetime.fromtimestamp(ts).isoformat()
                    quality_name = QUALITY_NAMES.get(qual,str(qual),)
                    writer.writerow([attr, alias, iso_time, val, quality_name,])

    def export_hdf(self):
        pass

    def closeEvent(self, event):
        self.timer.stop()
        for monitor in self.monitors:
            monitor.stop()
        for monitor in self.monitors:
            monitor.poller.wait()
        event.accept()