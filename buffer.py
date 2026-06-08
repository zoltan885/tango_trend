from dataclasses import dataclass
from threading import Lock

import numpy as np


@dataclass
class BufferSnapshot:
    timestamps: np.ndarray
    values: np.ndarray
    qualities: np.ndarray


class CircularBuffer:

    def __init__(self, size: int):

        self._size = size

        self._timestamps = np.empty(size, dtype=np.float64)
        self._values = np.empty(size, dtype=np.float64)
        self._qualities = np.empty(size, dtype=np.int32)

        self._head = 0
        self._count = 0

        self._lock = Lock()

    def append(
        self,
        timestamp: float,
        value: float,
        quality: int,
    ) -> None:

        with self._lock:

            self._timestamps[self._head] = timestamp
            self._values[self._head] = value
            self._qualities[self._head] = quality

            self._head = (self._head + 1) % self._size

            if self._count < self._size:
                self._count += 1

    def snapshot(self) -> BufferSnapshot:

        with self._lock:

            if self._count == 0:
                return BufferSnapshot(
                    np.array([], dtype=np.float64),
                    np.array([], dtype=np.float64),
                    np.array([], dtype=np.int32),
                )

            if self._count < self._size:

                return BufferSnapshot(
                    self._timestamps[:self._count].copy(),
                    self._values[:self._count].copy(),
                    self._qualities[:self._count].copy(),
                )

            idx = self._head

            timestamps = np.concatenate(
                (self._timestamps[idx:], self._timestamps[:idx])
            )

            values = np.concatenate(
                (self._values[idx:], self._values[:idx])
            )

            qualities = np.concatenate(
                (self._qualities[idx:], self._qualities[:idx])
            )

            return BufferSnapshot(
                timestamps,
                values,
                qualities,
            )