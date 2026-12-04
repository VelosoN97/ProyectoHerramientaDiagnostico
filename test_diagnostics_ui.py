import sys

from PySide6.QtWidgets import QApplication

from ui.diagnostics_view import DiagnosticsView

app = QApplication(sys.argv)

window = DiagnosticsView()
window.setWindowTitle("PC Medicine - Diagnóstico")
window.resize(1100, 850)

window.show()

sys.exit(app.exec())