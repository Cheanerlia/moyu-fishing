"""工位钓鱼入口。直接运行：python -X utf8 app.pyw"""
import os
import sys
import traceback


def main():
    from moyu.config import ERROR_LOG, LOG_DIR

    os.makedirs(LOG_DIR, exist_ok=True)

    def excepthook(exc_type, exc_value, exc_tb):
        with open(ERROR_LOG, "a", encoding="utf-8") as f:
            traceback.print_exception(exc_type, exc_value, exc_tb, file=f)

    sys.excepthook = excepthook

    from PyQt5.QtCore import Qt
    from PyQt5.QtWidgets import QApplication

    from moyu.ui import MainWindow

    QApplication.setAttribute(Qt.AA_DisableHighDpiScaling, True)
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
