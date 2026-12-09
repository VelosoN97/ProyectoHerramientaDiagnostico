
import sys

from PySide6.QtWidgets import QApplication

from ui.blue_screen_view import BlueScreenView


app = QApplication(sys.argv)

window = BlueScreenView()
window.setWindowTitle("PC Medicine - Blue Screen Analyzer")
window.resize(1150, 850)

window.show()

sys.exit(app.exec())
