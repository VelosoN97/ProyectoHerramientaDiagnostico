from datetime import datetime

from PySide6.QtWidgets import (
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
    QScrollArea,
    QComboBox
)

from PySide6.QtCore import Qt

from modules.blue_screen import run_blue_screen_analysis

class BlueScreenCard(QFrame):

    def __init__(self, title, value="0", parent=None):
        super().__init__(parent)

        self.setObjectName("blueScreenCard")

        layout = QVBoxLayout(self)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("cardTitle")

        self.value_label = QLabel(value)
        self.value_label.setObjectName("cardValue")

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)

    def update_card(self, value, color="#55C8FF"):

        self.value_label.setText(str(value))
        self.value_label.setStyleSheet(
            f"font-size: 28px; font-weight: bold; color: {color};"
        )

class BlueScreenView(QWidget):

    def __init__(self):
        super().__init__()

        self.create_interface()
        self.run_analysis()

    def create_interface(self):

        #contenedor principal

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)

        content_widget = QWidget()
        main_layout = QVBoxLayout(content_widget)

        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(15)

        scroll_area.setWidget(content_widget)
        outer_layout.addWidget(scroll_area)

        #encabezado

        title = QLabel("Blue Screen Analyzer")
        title.setObjectName("pageTitle")

        description = QLabel(
            "Analiza los registros de Windows y busca evidencias "
            "relacionadas con pantallazos azules y reinicios inesperados."
        )

        description.setObjectName("pageDescription")
        description.setWordWrap(True)

        main_layout.addWidget(title)
        main_layout.addWidget(description)

        #selector de periodo

        period_layout = QHBoxLayout()

        period_label = QLabel("Período de análisis:")
        period_label.setObjectName("sectionTitle")

        self.period_selector = QComboBox()

        self.period_selector.addItem("Últimos 7 días", 7)
        self.period_selector.addItem("Últimos 30 días", 30)
        self.period_selector.addItem("Últimos 90 días", 90)

        self.period_selector.setCurrentIndex(2)

        period_layout.addWidget(period_label)
        period_layout.addWidget(self.period_selector)
        period_layout.addStretch()

        main_layout.addLayout(period_layout)

        #resumen de eventos

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(12)

        self.bugcheck_card = BlueScreenCard(
            "ERRORES BUGCHECK"
        )

        self.shutdown_card = BlueScreenCard(
            "REINICIOS INESPERADOS"
        )

        self.dump_card = BlueScreenCard(
            "ARCHIVOS DUMP"
        )

        cards_layout.addWidget(self.bugcheck_card)
        cards_layout.addWidget(self.shutdown_card)
        cards_layout.addWidget(self.dump_card)

        main_layout.addLayout(cards_layout)

        #estado del analisis

        status_title = QLabel("Estado del análisis")
        status_title.setObjectName("sectionTitle")

        self.status_label = QLabel(
            "Esperando análisis..."
        )

        self.status_label.setWordWrap(True)
        self.status_label.setObjectName("analysisStatus")

        main_layout.addWidget(status_title)
        main_layout.addWidget(self.status_label)

        #historial de eventos

        events_title = QLabel("Historial de eventos de Windows")
        events_title.setObjectName("sectionTitle")

        main_layout.addWidget(events_title)

        self.events_table = QTableWidget()

        self.events_table.setColumnCount(4)

        self.events_table.setHorizontalHeaderLabels([
            "Fecha",
            "ID",
            "Origen",
            "Tipo de evento"
        ])

        self.events_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.events_table.verticalHeader().setVisible(False)

        self.events_table.setEditTriggers(
            QTableWidget.NoEditTriggers
        )

        self.events_table.setSelectionBehavior(
            QTableWidget.SelectRows
        )

        self.events_table.setAlternatingRowColors(True)
        self.events_table.setMinimumHeight(220)

        main_layout.addWidget(self.events_table)

        #archivos de volcado

        dumps_title = QLabel("Archivos de volcado de memoria")
        dumps_title.setObjectName("sectionTitle")

        main_layout.addWidget(dumps_title)

        self.dumps_table = QTableWidget()

        self.dumps_table.setColumnCount(4)

        self.dumps_table.setHorizontalHeaderLabels([
            "Archivo",
            "Tamaño (MB)",
            "Fecha",
            "Ubicación"
        ])

        self.dumps_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.dumps_table.verticalHeader().setVisible(False)

        self.dumps_table.setEditTriggers(
            QTableWidget.NoEditTriggers
        )

        self.dumps_table.setSelectionBehavior(
            QTableWidget.SelectRows
        )

        self.dumps_table.setAlternatingRowColors(True)
        self.dumps_table.setMinimumHeight(180)

        main_layout.addWidget(self.dumps_table)

        #recomendaciones

        recommendations_title = QLabel("Recomendaciones")
        recommendations_title.setObjectName("sectionTitle")

        main_layout.addWidget(recommendations_title)

        self.recommendations_frame = QFrame()
        self.recommendations_frame.setObjectName(
            "blueScreenCard"
        )

        self.recommendations_layout = QVBoxLayout(
            self.recommendations_frame
        )

        self.recommendations_label = QLabel(
            "Las recomendaciones aparecerán aquí."
        )

        self.recommendations_label.setWordWrap(True)

        self.recommendations_layout.addWidget(
            self.recommendations_label
        )

        main_layout.addWidget(self.recommendations_frame)

        #boton de analisis

        self.analyze_button = QPushButton(
            "Ejecutar análisis nuevamente"
        )

        self.analyze_button.setObjectName("analyzeButton")

        self.analyze_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.analyze_button.setMinimumHeight(42)

        self.analyze_button.clicked.connect(
            self.run_analysis
        )

        main_layout.addWidget(self.analyze_button)

        #fecha de actualizacion

        self.timestamp_label = QLabel(
            "Último análisis: pendiente"
        )

        self.timestamp_label.setObjectName("timestampLabel")

        main_layout.addWidget(self.timestamp_label)

        main_layout.addStretch()

        #estilos

        self.setStyleSheet("""
            QWidget {
                background-color: #101C30;
                color: white;
            }

            QScrollArea {
                border: none;
                background-color: #101C30;
            }

            #pageTitle {
                color: white;
                font-size: 26px;
                font-weight: bold;
            }

            #pageDescription {
                color: #9AADC2;
                font-size: 13px;
            }

            #sectionTitle {
                color: #55C8FF;
                font-size: 14px;
                font-weight: bold;
            }

            QFrame#blueScreenCard {
                background-color: #192A40;
                border: 1px solid #29415C;
                border-radius: 10px;
                padding: 8px;
            }

            QLabel#cardTitle {
                color: #9AADC2;
                font-size: 11px;
                font-weight: bold;
            }

            QLabel#cardValue {
                color: #55C8FF;
                font-size: 28px;
                font-weight: bold;
            }

            QLabel#analysisStatus {
                background-color: #192A40;
                border: 1px solid #29415C;
                border-radius: 8px;
                padding: 12px;
                color: #D5E2EF;
            }

            QComboBox {
                background-color: #192A40;
                color: white;
                border: 1px solid #29415C;
                border-radius: 6px;
                padding: 7px;
                min-width: 150px;
            }

            QComboBox QAbstractItemView {
                background-color: #192A40;
                color: white;
                selection-background-color: #1676AE;
            }

            QTableWidget {
                background-color: #192A40;
                color: white;
                gridline-color: #29415C;
                border: 1px solid #29415C;
                border-radius: 7px;
                alternate-background-color: #20334B;
            }

            QHeaderView::section {
                background-color: #29415C;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
            }

            #analyzeButton {
                background-color: #1676AE;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 10px;
                font-weight: bold;
            }

            #analyzeButton:hover {
                background-color: #2196D2;
            }

            #analyzeButton:disabled {
                background-color: #29415C;
                color: #9AADC2;
            }

            #timestampLabel {
                color: #8295AC;
                font-size: 11px;
            }
        """)

    def run_analysis(self):

        self.analyze_button.setEnabled(False)
        self.analyze_button.setText("Analizando registros...")

        self.status_label.setText(
            "Consultando los registros de Windows..."
        )

        QApplication.processEvents()

        try:
            days = self.period_selector.currentData()

            results = run_blue_screen_analysis(days=days)

            self.update_cards(results)
            self.update_events_table(results)
            self.update_dumps_table(results)
            self.update_recommendations(results)

            if results["success"]:

                self.status_label.setText(
                    f"Análisis completado correctamente. "
                    f"Se revisaron los últimos {days} días y se "
                    f"encontraron {results['total_events']} eventos."
                )
            else:
                self.status_label.setText(
                    f"No se pudo consultar el registro de Windows: "
                    f"{results['error']}"
                )

            current_time = datetime.now().strftime(
                "%d/%m/%Y %H:%M:%S"
            )

            self.timestamp_label.setText(
                f"Último análisis: {current_time}"
            )

        except Exception as error:

            self.status_label.setText(
                f"Error al ejecutar el análisis: {error}"
            )

        finally:

            self.analyze_button.setEnabled(True)
            self.analyze_button.setText(
                "Ejecutar análisis nuevamente"
            )

    def update_cards(self, results):

        self.bugcheck_card.update_card(
            results["bugcheck_count"],
            "#E74C3C" if results["bugcheck_count"] > 0
            else "#35D18A"
        )

        self.shutdown_card.update_card(
            results["unexpected_shutdown_count"],
            "#F39C12" if results["unexpected_shutdown_count"] > 0
            else "#35D18A"
        )

        self.dump_card.update_card(
            results["dump_count"],
            "#55C8FF"
        )

    def update_events_table(self, results):

        events = (
            results.get("bugcheck_events", [])
            + results.get("unexpected_shutdowns", [])
        )

        events.sort(
            key=lambda event: event.get("date", ""),
            reverse=True
        )

        self.events_table.setRowCount(len(events))

        for row, event, in enumerate(events):

            event_id = event.get("event_id")

            if event_id == 1001:
                event_type = "BugCheck"
            elif event_id == 41:
                event_type = "Reinicio inesperado"
            else:
                event_type = "Otro evento"

            values = [
                event.get("date", "Desconocida"),
                str(event_id),
                event.get("provider", "Desconocido"),
                event_type
            ]

            for column, value, in enumerate(values):

                item = QTableWidgetItem(str(value))

                if column == 3 and event_id == 1001:
                    item.setForeground(Qt.GlobalColor.red)

                elif column == 3 and event_id == 41:
                    item.setForeground(Qt.GlobalColor.yellow)

                self.events_table.setItem(
                    row,
                    column,
                    item
                )

        if not events:
            self.events_table.setRowCount(1)

            item = QTableWidgetItem(
                "No se encontraron eventos durante el período consultado."
            )

            self.events_table.setItem(0, 0, item)
            self.events_table.setSpan(0, 0, 1, 4)

    def update_dumps_table(self, results):

        dumps = results.get("dump_files", [])

        self.dumps_table.setRowCount(len(dumps))

        if not dumps:
            self.dumps_table.setRowCount(1)

            item = QTableWidgetItem(
                "No se encontraron archivos .dmp."
            )

            self.dumps_table.setItem(0, 0, item)
            self.dumps_table.setSpan(0, 0, 1, 4)

            return

        for row, dump, in enumerate(dumps):

            values = [
                dump.get("name", "Desconocido"),
                str(dump.get("size_mb", 0)),
                dump.get("date", "Desconocida"),
                dump.get("path", "Sin ubicación")
            ]

            for column, value, in enumerate(values):

                self.dumps_table.setItem(
                    row,
                    column,
                    QTableWidgetItem(str(value))
                )

    def update_recommendations(self, results):

        while self.recommendations_layout.count():

            item = self.recommendations_layout.takeAt(0)
            widget = item.widget()

            if widget:
                widget.deleteLater()

        recommendations = results.get(
            "recommendations",
            []
        )

        if not recommendations:

            recommendations = [
                "No hay recomendaciones disponibles."
            ]

        for recommendation in recommendations:

            label = QLabel(f"• {recommendation}")
            label.setWordWrap(True)

            label.setStyleSheet(
                "color: #D5E2EF; padding: 7px;"
            )

            self.recommendations_layout.addWidget(label)

            



