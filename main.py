import sys

from PyQt5.QtWidgets import QApplication

from main_window import MainWindow
from models import AttributeConfig
from config import load_config


def main():

    app = QApplication(sys.argv)

    appconf = load_config("config.yaml")
    attrconf = appconf.attributes

    window = MainWindow(
        attrconf,
        refresh_period_ms=200,
    )

    window.resize(1200, 800)

    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()