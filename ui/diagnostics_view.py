from PySide6.QtWidgets import(
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QApplication,
    QScrollArea
)

from PySide6.QtCore import Qt

from modules.diagnostics import run_diagnostic

class DiagnosticCard(QFrame):

    def __init__(self, title, parent=None):
        super().__init__(parent)

        self.setObjectName("diagnosticCard")

        layout = QVBoxLayout(self)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("cardTitle")

        self.value_label = QLabel("--")
        self.value_label.setObjectName("cardValue")

        self.detail_label = QLabel("Esperando diagnóstico...")
        self.detail_label.setObjectName("cardDetail")
        self.detail_label.setWordWrap(True)

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.detail_label)

    def update_card(self, value, detail, status):

        self.value_label.setText(value)
        self.detail_label.setText(detail)

        colors = {
            "NORMAL": "#27ae60",
            "ADVERTENCIA": "#f39c12",
            "CRITICO": "#e74c3c"
        }

        color = colors.get(status, "#3498db")

        self.value_label.setStyleSheet(
            f"color: {color}; font-size: 25px; font-weight: bold;"
        )

class DiagnosticsView(QWidget):

    def __init__(self):
        super().__init__()

        self.create_interface()
        self.run_diagnosis()

    def create_interface(self):

        #layout principal de la ventana
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        #area desplazable
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)

        #contenedor del contenido
        content_widget = QWidget()
        main_layout = QVBoxLayout(content_widget)

        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        scroll_area.setWidget(content_widget)
        outer_layout.addWidget(scroll_area)

        #titulo

        title = QLabel("Diagnóstico del sistema")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: white;"
        )

        description = QLabel(
            "Analiza el estado del equipo y detecta posibles problemas."
        )

        description.setStyleSheet("color: #bdc3c7; font-size: 13px;")

        main_layout.addWidget(title)
        main_layout.addWidget(description)

        #estado general

        self.general_frame = QFrame()
        self.general_frame.setObjectName("diagnosticCard")

        general_layout = QVBoxLayout(self.general_frame)

        general_title = QLabel("ESTADO GENERAL DEL EQUIPO")
        general_title.setStyleSheet(
            "font-size: 13px; color: #bdc3c7; font-weight: bold;"
        )

        self.general_status = QLabel("ANALIZANDO...")
        self.general_status.setStyleSheet(
            "font-size: 25px; font-weight: bold; color: #3498db;"
        )

        self.general_description = QLabel(
            "Ejecutando análisis del sistema..."
        )
        self.general_description.setWordWrap(True)

        general_layout.addWidget(general_title)
        general_layout.addWidget(self.general_status)
        general_layout.addWidget(self.general_description)

        main_layout.addWidget(self.general_frame)

        #tarjetas de componentes

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(12)

        self.cpu_card = DiagnosticCard("PROCESADOR")
        self.ram_card = DiagnosticCard("MEMORIA RAM")
        self.disk_card = DiagnosticCard("ALMACENAMIENTO")

        cards_layout.addWidget(self.cpu_card)
        cards_layout.addWidget(self.ram_card)
        cards_layout.addWidget(self.disk_card)

        main_layout.addLayout(cards_layout)

        #problemas detectados

        problems_title = QLabel("Problemas y recomendaciones")
        problems_title.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: white;"
        )

        main_layout.addWidget(problems_title)

        self.problems_frame = QFrame()
        self.problems_frame.setObjectName("diagnosticCard")

        self.problems_layout = QVBoxLayout(self.problems_frame)

        self.problems_label = QLabel(
            "Los resultados aparecerán aquí."
        )

        self.problems_label.setWordWrap(True)

        self.problems_layout.addWidget(self.problems_label)

        main_layout.addWidget(self.problems_frame)

        #procesos con mayor consumo

        processes_title = QLabel("Procesos con mayor consumo de RAM")
        processes_title.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: white;"
        )

        main_layout.addWidget(processes_title)

        self.process_table = QTableWidget()

        self.process_table.setColumnCount(3)
        self.process_table.setHorizontalHeaderLabels(
            ["Proceso", "PID", "RAM utilizada (MB)"]
        )

        self.process_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.process_table.setEditTriggers(
            QTableWidget.NoEditTriggers
        )

        self.process_table.setSelectionBehavior(
            QTableWidget.SelectRows
        )

        self.process_table.setAlternatingRowColors(True)
        self.process_table.setMinimumHeight(250)

        self.process_table.verticalHeader().setVisible(False)

        self.process_table.verticalHeader().setDefaultSectionSize(32)

        main_layout.addWidget(self.process_table)

        #boton de diagnostico

        self.refresh_button = QPushButton(
            "Ejecutar diagnóstico nuevamente"
        )

        self.refresh_button.setCursor(Qt.PointingHandCursor)
        self.refresh_button.setMinimumHeight(40)

        self.refresh_button.setStyleSheet("""
            QPushButton {
                background-color: #2980b9;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                padding: 8px;
            }

            QPushButton:hover {
                background-color: #3498db;
            }

            QPushButton:disabled {
                background-color: #566573;
            }
        """)

        self.refresh_button.clicked.connect(self.run_diagnosis)

        main_layout.addWidget(self.refresh_button)

        #fecha del diagnostico

        self.timestamp_label = QLabel("Último análisis: pendiente")
        self.timestamp_label.setStyleSheet(
            "color: #95a5a6; font-size: 11px;"
        )

        main_layout.addWidget(self.timestamp_label)

        main_layout.addStretch()

        self.setStyleSheet("""

            QWidget {
                background-color: #1b2635;
                color: white;
            }

            QScrollArea {
                border: none;
                background-color: #1b2635;
            }

            QScrollArea QWidget {
                background-color: #1b2635;
            }
            
            QFrame#diagnosticCard {
                background-color: #263445;
                border: 1px solid #34495e;
                border-radius: 8px;
            }

            QLabel {
                color: white;
            }

            QLabel#cardTitle {
                color: #bdc3c7;
                font-size: 12px;
                font-weight: bold;
            }

            QLabel#cardValue {
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#cardDetail {
                color: #bdc3c7;
                font-size: 12px;
            }

            QTableWidget {
                background-color: #263445;
                color: white;
                gridline-color: #34495e;
                border: 1px solid #34495e;
                border-radius: 6px;
            }

            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 7px;
                border: none;
                font-weight: bold;
            }
        """)
    def run_diagnosis(self):

        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("Analizando sistema...")

        self.general_status.setText("ANALIZANDO...")
        self.general_description.setText(
            "Por favor, espera mientras se revisa el equipo."
        )

        QApplication.processEvents()

        try:
            results = run_diagnostic()

            self.update_general_status(results)
            self.update_component_cards(results)
            self.update_problems(results)
            self.update_processes(results)

            from datetime import datetime

            current_time = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

            self.timestamp_label.setText(
                f"Último análisis: {current_time}"
            )

        except Exception as error:

            self.general_status.setText("ERROR")
            self.general_status.setStyleSheet(
                "font-size: 25px; font-weight: bold; color: #e74c3c;"
            )

            self.general_description.setText(
                f"No se pudo completar el diagnóstico: {error}"
            )
        finally:

            self.refresh_button.setEnabled(True)
            self.refresh_button.setText(
                "Ejecutar diagnóstico nuevamente"
            )

    def update_general_status(self, results):

        status = results.get("status", "NORMAL")

        colors = {
            "NORMAL": "#27ae60",
            "ADVERTENCIA": "#f39c12",
            "CRITICO": "#e74c3c"
        }

        descriptions = {
            "NORMAL": "No se detectaron problemas importantes.",
            "ADVERTENCIA": "Se detectaron condiciones que requieren atención.",
            "CRITICO": "Se detectaron condiciones críticas en el equipo."
        }

        color = colors.get(status, "#3498db")

        self.general_status.setText(status)
        self.general_status.setStyleSheet(
            f"font-size: 25px; font-weight: bold; color: {color};"
        )

        self.general_description.setText(
            descriptions.get(status, "Estado del sistema no identificado.")
        )

    def update_component_cards(self, results):

        cpu = results.get("cpu", {})
        ram = results.get("ram", {})
        disk = results.get("disk", {})

        self.cpu_card.update_card(
            f"{cpu.get('value', 0)}%",
            cpu.get("message", "Sin información"),
            cpu.get("status", "NORMAL")
        )

        ram_detail = ram.get("message", "Sin información")

        if "available_gb" in ram:
            ram_detail += (
                f"\nRAM disponible: {ram['available_gb']} GB"
            )

        self.ram_card.update_card(
            f"{ram.get('value', 0)}%",
            ram_detail,
            ram.get("status", "NORMAL")
        )

        disk_detail = disk.get("message", "Sin información")

        if "free_gb" in disk:
            disk_detail += (
                f"\nEspacio libre: {disk['free_gb']} GB"
            )

        self.disk_card.update_card(
            f"{disk.get('value', 0)}%",
            disk_detail,
            disk.get("status", "NORMAL")
        )

    def update_problems(self, results):
        #limpiar resultados anteriores

        while self.problems_layout.count():

            item = self.problems_layout.takeAt(0)
            widget = item.widget()

            if widget:
                widget.deleteLater()

        components = [
            ("Procesador", results.get("cpu", {})),
            ("Memoria RAM", results.get("ram", {})),
            ("Almacenamiento", results.get("disk", {})) 
        ]

        problems_found = False

        for component_name, component in components:

            status = component.get("status", "NORMAL")

            if status != "NORMAL":

                problems_found = True

                message = component.get(
                    "message",
                    "Se detectó una condición que requiere atención."
                )

                recommendation = component.get(
                    "recommendation",
                    "Revisar el componente."
                )

                label = QLabel(
                    f"⚠ {component_name} - {status}\n"
                    f"{message}\n"
                    f"Recomendación: {recommendation}"
                )

                label.setWordWrap(True)
                label.setStyleSheet(
                    "padding: 10px; color: #f1c40f; "
                    "background-color: #34495e; border-radius: 5px;"
                )

                self.problems_layout.addWidget(label)

        if not problems_found:

            label = QLabel(
                "✓ No se detectaron problemas en los componentes analizados."
            )

            label.setWordWrap(True)
            label.setStyleSheet(
                "padding: 10px; color: #2ecc71; font-weight: bold;"
            )

            self.problems_layout.addWidget(label)

    def update_processes(self, results):

        processes = results.get("processes", [])

        self.process_table.setRowCount(len(processes))

        for row, process in enumerate(processes):

            name = str(process.get("name", "Desconocido"))
            pid = str(process.get("pid", "N/A"))
            memory = str(round(process.get("memory_mb", 0), 2))

            self.process_table.setItem(
                row, 0, QTableWidgetItem(name)
            )

            self.process_table.setItem(
                row, 1, QTableWidgetItem(pid)
            )

            self.process_table.setItem(
                row, 2, QTableWidgetItem(memory)
            )
