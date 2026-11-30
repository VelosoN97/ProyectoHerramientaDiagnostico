import sys

from PySide6.QtWidgets import QApplication
from ui.monitoring_view import MonitoringView

app = QApplication(sys.argv)

window = MonitoringView()
window.resize(1150, 750)
window.setWindowTitle("PC Medicine - Monitoreo")

window.show()

sys.exit(app.exec())