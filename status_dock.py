from PyQt5.QtWidgets import (
    QDockWidget,
    QTableWidget,
    QTableWidgetItem,
    QColorDialog,
    QComboBox,
)
from PyQt5.QtGui import QColor
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QHeaderView
from PyQt5.QtCore import pyqtSignal

from formatting import format_value


class StatusDock(QDockWidget):
    color_changed = pyqtSignal(object, str)
    marker_changed = pyqtSignal(object, str)

    HEADERS = [
        "",
        "Marker",
        "Name",
        "Value",
        "Quality",
        "Age [s]",
        "State",
        "Error",
    ]

    def __init__(self, parent=None):
        super().__init__("Attribute Status", parent,)
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.HEADERS))
        self.table.setHorizontalHeaderLabels(self.HEADERS)
        self.table.cellClicked.connect(self._on_cell_clicked)
        self.setWidget(self.table)

    def initialize(self, monitors):
        self._monitors = monitors
        self.table.setRowCount(len(monitors))
        self.table.verticalHeader().hide()

        self.table.horizontalHeader().setSectionResizeMode(7, QHeaderView.Stretch)
        self.table.setColumnWidth(0, 20)
        self.table.setColumnWidth(1, 80)
        self.table.setColumnWidth(2, 300)
        self.table.setColumnWidth(3, 100)
        self.table.setColumnWidth(4, 100)
        self.table.setColumnWidth(5, 100)
        for row, monitor in enumerate(monitors):
            color_item = QTableWidgetItem("")
            color_item.setFlags(Qt.ItemIsEnabled)
            color_item.setData(Qt.UserRole, monitor)
            color_item.setBackground(QColor(monitor.config.color))
            self.table.setItem(row, 0, color_item)

            combo = QComboBox()
            combo.currentTextChanged.connect(lambda text, m=monitor: self.marker_changed.emit(m, text,))
            # symbols
            combo.addItem("None")
            combo.addItem("Circle")
            combo.addItem("Square")
            combo.addItem("Triangle")
            combo.addItem("Diamond")
            combo.addItem("Cross")
            combo.addItem("Plus")
            combo.setCurrentText(monitor.config.marker)
            self.table.setCellWidget(row, 1, combo, )
            name_item = QTableWidgetItem(monitor.config.display_name)
            name_item.setToolTip(monitor.config.attribute)
            self.table.setItem(row, 2, name_item )
            #self.table.setItem(row, 1, QTableWidgetItem(monitor.config.display_name))
            for col in range(3, 8):
                self.table.setItem(row, col, QTableWidgetItem(""))

    def update_status(self, monitors):
        for row, monitor in enumerate(monitors):
            poller = monitor.poller
            # Value
            if poller.last_value is None:
                value_text = "-"
            else:
                value_text = format_value(poller.last_value, monitor.unit) #f"{poller.last_value:.5g}"
            # Quality
            quality_text = poller.quality_name
            # Age
            age = poller.last_update_age
            if age is None:
                age_text = "-"
            else:
                age_text = f"{age:.1f}"
            # State
            state_text = poller.connection_state.name
            # Error
            error_text = poller.last_error or ""
            # Update cells
            self.table.item(row, 3).setText(value_text)
            self.table.item(row, 4).setText(quality_text)
            self.table.item(row, 5).setText(age_text)
            self.table.item(row, 6).setText(state_text)
            self.table.item(row, 7).setText(error_text)

    def _on_cell_clicked(self, row, column):
        if column != 0:
            return
        item = self.table.item(row, 0)
        monitor = self._monitors[row]
        current_color = item.background().color()
        color = QColorDialog.getColor(current_color, self, "Select curve color", )
        if not color.isValid():
            return
        item.setBackground(color)
        self.color_changed.emit(monitor, color.name())