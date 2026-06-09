import sys

from PyQt5.QtWidgets import QApplication

from main_window import MainWindow
from models import AttributeConfig
from config import load_app_config, load_workspace
from argparse import ArgumentParser


def main():
    parser = ArgumentParser()
    parser.add_argument("config", nargs="?", default="config.yaml")
    args = parser.parse_args()

    app = QApplication(sys.argv)
    appconf = load_app_config("app_config.yaml")
    appconf.attributes = load_workspace(args.config, appconf.default_colors)
    appconf.workspace_filename = args.config

    appconf.filename = args.config
    attrconf = appconf.attributes
    window = MainWindow(attrconf, refresh_period_ms=200,)
    window.resize(1200, 800)
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()