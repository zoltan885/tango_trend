import time
import tango
from PyQt5.QtCore import QThread
from buffer import CircularBuffer
from enum import Enum

class ConnectionState(Enum):
    CONNECTED = 1
    DISCONNECTED = 2
    CONNECTING = 3

class TangoPoller(QThread):

    def __init__(self, attribute_name: str, poll_period_ms: int, history_length: int, parent=None, ):
        super().__init__(parent)

        self.attribute_name = attribute_name
        self.poll_period_ms = poll_period_ms

        self.buffer = CircularBuffer(history_length)

        self._running = True

        self.last_timestamp = None
        self.last_value = None
        self.last_quality = None
        self.connected = False

        self.proxy = None
        self.connection_state = (ConnectionState.DISCONNECTED)
        self.last_error = None


    def connect_proxy(self):
        try:
            self.proxy = tango.AttributeProxy(self.attribute_name)
            self.connection_state = (ConnectionState.CONNECTED)
            self.connected = True
            self.last_error = None
            return True
        except Exception as exc:
            self.proxy = None
            self.connected = False
            self.last_error = str(exc)
            self.connection_state = (ConnectionState.DISCONNECTED)
            return False

    def stop(self):
        self._running = False

    def run(self):
        reconnect_period_ms = 5000
        while self._running:
            if self.proxy is None:
                self.connection_state = (ConnectionState.CONNECTING)
                self.connect_proxy()
                if self.proxy is None:
                    self.msleep(reconnect_period_ms)
                    continue
            try:
                attr = self.proxy.read()
                timestamp = attr.time.totime()
                value = float(attr.value)
                quality = attr.quality
                self.buffer.append(timestamp, value, int(quality),)
                self.connected = True
                self.connection_state = (ConnectionState.CONNECTED)
                self.last_timestamp = timestamp
                self.last_value = value
                self.last_quality = quality
                self.msleep(self.poll_period_ms)
            except Exception as exc:
                self.connected = False
                self.last_error = str(exc)
                self.connection_state = (ConnectionState.DISCONNECTED)
                self.proxy = None

    @property
    def last_update_age(self):
        if self.last_timestamp is None:
            return None
        return time.time() - self.last_timestamp
    
    @property
    def quality_name(self):
        if self.last_quality is None:
            return "-"
        return (self.last_quality.name.replace("ATTR_", ""))