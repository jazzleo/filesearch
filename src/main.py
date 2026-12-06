import sys
from PySide6.QtWidgets import QApplication
from gui.window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)

    app.setOrganizationName("FileSearch")
    app.setApplicationName("FileSearch")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())