
from datetime import datetime

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QProgressBar
)

from PySide6.QtCore import Qt, QTimer

from modules.monitoring import get_monitoring_data


class MonitoringCard(QFrame):

    def __init__(self, title, description):
        super().__init__()

        self.setObjectName("monitoringCard")

        layout = QVBoxLayout(self)

        self.title = QLabel(title)
        self.title.setObjectName("monitoringCardTitle")

        self.value = QLabel("--")
        self.value.setObjectName("monitoringCardValue")

        self.description = QLabel(description)
        self.description.setObjectName(
            "monitoringCardDescription"
        )

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(8)

        layout.addWidget(self.title)
        layout.addWidget(self.value)
        layout.addWidget(self.description)
        layout.addWidget(self.progress)

        layout.setSpacing(12)

    def update_card(self, value, percentage):

        self.value.setText(str(value))

        self.progress.setValue(
            max(0, min(100, int(percentage)))
        )


class MonitoringView(QWidget):

    def __init__(self):
        super().__init__()

        self.previous_network = None
        self.previous_disk = None

        self.create_interface()

        # PRIMERA LECTURA PARA PREPARAR CPU

        get_monitoring_data()

        # TEMPORIZADOR

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.update_monitoring
        )

        self.timer.start(1000)

        self.update_monitoring()

    def create_interface(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            0, 0, 0, 0
        )

        # ENCABEZADO

        header = QHBoxLayout()

        title = QLabel("Monitoreo del sistema")
        title.setObjectName("monitoringPageTitle")

        self.status_label = QLabel(
            "Estado: Iniciando monitoreo..."
        )

        self.status_label.setObjectName(
            "monitoringStatus"
        )

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.status_label)

        main_layout.addLayout(header)

        description = QLabel(
            "Supervisa el rendimiento de tu computador "
            "en tiempo real."
        )

        description.setObjectName(
            "monitoringDescription"
        )

        main_layout.addWidget(description)

        # TARJETAS PRINCIPALES

        cards_layout = QHBoxLayout()

        self.cpu_card = MonitoringCard(
            "PROCESADOR",
            "Uso actual de CPU"
        )

        self.ram_card = MonitoringCard(
            "MEMORIA RAM",
            "Memoria utilizada"
        )

        self.disk_card = MonitoringCard(
            "ALMACENAMIENTO",
            "Espacio utilizado"
        )

        self.network_card = MonitoringCard(
            "RED",
            "Actividad de red"
        )

        cards_layout.addWidget(self.cpu_card)
        cards_layout.addWidget(self.ram_card)
        cards_layout.addWidget(self.disk_card)
        cards_layout.addWidget(self.network_card)

        main_layout.addLayout(cards_layout)

        # DETALLES DEL SISTEMA

        details_layout = QHBoxLayout()

        # ACTIVIDAD DE RED

        network_frame = QFrame()
        network_frame.setObjectName(
            "monitoringSection"
        )

        network_layout = QVBoxLayout(network_frame)

        network_title = QLabel("ACTIVIDAD DE RED")
        network_title.setObjectName(
            "monitoringSectionTitle"
        )

        self.download_label = QLabel(
            "Descarga: Calculando..."
        )

        self.upload_label = QLabel(
            "Subida: Calculando..."
        )

        self.received_label = QLabel(
            "Datos recibidos: --"
        )

        self.sent_label = QLabel(
            "Datos enviados: --"
        )

        for widget in [
            network_title,
            self.download_label,
            self.upload_label,
            self.received_label,
            self.sent_label
        ]:

            widget.setWordWrap(True)
            network_layout.addWidget(widget)

        # ACTIVIDAD DEL DISCO

        disk_frame = QFrame()
        disk_frame.setObjectName(
            "monitoringSection"
        )

        disk_layout = QVBoxLayout(disk_frame)

        disk_title = QLabel("ACTIVIDAD DEL DISCO")
        disk_title.setObjectName(
            "monitoringSectionTitle"
        )

        self.disk_read_label = QLabel(
            "Lectura: Calculando..."
        )

        self.disk_write_label = QLabel(
            "Escritura: Calculando..."
        )

        self.disk_total_label = QLabel(
            "Capacidad total: --"
        )

        self.disk_free_label = QLabel(
            "Espacio libre: --"
        )

        for widget in [
            disk_title,
            self.disk_read_label,
            self.disk_write_label,
            self.disk_total_label,
            self.disk_free_label
        ]:

            widget.setWordWrap(True)
            disk_layout.addWidget(widget)

        # INFORMACION DEL SISTEMA

        system_frame = QFrame()
        system_frame.setObjectName(
            "monitoringSection"
        )

        system_layout = QVBoxLayout(system_frame)

        system_title = QLabel(
            "INFORMACION DEL SISTEMA"
        )

        system_title.setObjectName(
            "monitoringSectionTitle"
        )

        self.frequency_label = QLabel(
            "Frecuencia CPU: --"
        )

        self.cores_label = QLabel(
            "Nucleos: --"
        )

        self.threads_label = QLabel(
            "Hilos: --"
        )

        self.uptime_label = QLabel(
            "Tiempo encendido: --"
        )

        for widget in [
            system_title,
            self.frequency_label,
            self.cores_label,
            self.threads_label,
            self.uptime_label
        ]:

            widget.setWordWrap(True)
            system_layout.addWidget(widget)

        details_layout.addWidget(network_frame)
        details_layout.addWidget(disk_frame)
        details_layout.addWidget(system_frame)

        main_layout.addLayout(details_layout)

        # CONTROLES

        controls_layout = QHBoxLayout()

        self.pause_button = QPushButton(
            "Pausar monitoreo"
        )

        self.pause_button.setObjectName(
            "monitoringButton"
        )

        self.pause_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.pause_button.clicked.connect(
            self.toggle_monitoring
        )

        self.update_label = QLabel(
            "Actualizando automaticamente cada segundo."
        )

        self.update_label.setObjectName(
            "monitoringUpdateLabel"
        )

        controls_layout.addWidget(self.pause_button)
        controls_layout.addWidget(self.update_label)

        main_layout.addLayout(controls_layout)

        main_layout.addStretch()

        self.apply_styles()

    def format_speed(self, bytes_per_second):

        units = ["B/s", "KB/s", "MB/s", "GB/s"]

        value = float(bytes_per_second)

        for unit in units:

            if value < 1024:
                return f"{value:.2f} {unit}"

            value /= 1024

        return f"{value:.2f} TB/s"

    def update_monitoring(self):

        try:

            data = get_monitoring_data()

            cpu = data["cpu"]
            ram = data["ram"]
            disk = data["disk"]
            network = data["network"]
            disk_activity = data["disk_activity"]
            uptime = data["uptime"]

            # CPU

            self.cpu_card.update_card(
                f'{cpu["usage"]:.1f}%',
                cpu["usage"]
            )

            # RAM

            self.ram_card.update_card(
                f'{ram["percentage"]:.1f}%',
                ram["percentage"]
            )

            self.ram_card.description.setText(
                f'{ram["used"]} GB usados de '
                f'{ram["total"]} GB'
            )

            # ALMACENAMIENTO

            self.disk_card.update_card(
                f'{disk["percentage"]:.1f}%',
                disk["percentage"]
            )

            self.disk_card.description.setText(
                f'{disk["used"]} GB utilizados de '
                f'{disk["total"]} GB'
            )

            # RED

            self.network_card.update_card(
                "Activa",
                100
            )

            self.network_card.description.setText(
                "Transmision de datos"
            )

            # VELOCIDAD DE RED

            current_network = (
                network["bytes_sent"],
                network["bytes_received"]
            )

            if self.previous_network is not None:

                sent_speed = max(
                    0,
                    current_network[0] - self.previous_network[0]
                )

                received_speed = max(
                    0,
                    current_network[1] - self.previous_network[1]
                )

                self.upload_label.setText(
                    "Subida: "
                    + self.format_speed(sent_speed)
                )

                self.download_label.setText(
                    "Descarga: "
                    + self.format_speed(received_speed)
                )

            # GUARDAR SIEMPRE LA MEDICION ACTUAL

            self.previous_network = current_network

            self.sent_label.setText(
                f'Datos enviados: {network["sent"]}'
            )

            self.received_label.setText(
                f'Datos recibidos: {network["received"]}'
            )

            # ACTIVIDAD DEL DISCO

            current_disk = (
                disk_activity["read"],
                disk_activity["write"]
            )

            if self.previous_disk is not None:

                read_speed = max(
                    0,
                    current_disk[0] - self.previous_disk[0]
                )

                write_speed = max(
                    0,
                    current_disk[1] - self.previous_disk[1]
                )

                self.disk_read_label.setText(
                    "Lectura: "
                    + self.format_speed(read_speed)
                )

                self.disk_write_label.setText(
                    "Escritura: "
                    + self.format_speed(write_speed)
                )

            # GUARDAR SIEMPRE LA MEDICION ACTUAL

            self.previous_disk = current_disk

            self.disk_total_label.setText(
                f'Tamano total: {disk["total"]} GB'
            )

            self.disk_free_label.setText(
                f'Espacio libre: {disk["free"]} GB'
            )

            # INFORMACION DEL PROCESADOR

            self.frequency_label.setText(
                f'Frecuencia CPU: {cpu["frequency"]:.0f} MHz'
            )

            self.cores_label.setText(
                f'Nucleos: {cpu["cores"]}'
            )

            self.threads_label.setText(
                f'Hilos: {cpu["threads"]}'
            )

            # TIEMPO DE ACTIVIDAD

            self.uptime_label.setText(
                f'Tiempo encendido: '
                f'{uptime["days"]} dias, '
                f'{uptime["hours"]} horas y '
                f'{uptime["minutes"]} minutos'
            )

            # ESTADO

            self.status_label.setText(
                "Estado: Monitoreo activo"
            )

            self.update_label.setText(
                "Actualizado: "
                + datetime.now().strftime("%H:%M:%S")
            )

        except Exception as error:

            self.status_label.setText(
                "Estado: Error de monitoreo"
            )

            self.update_label.setText(
                f"Error: {error}"
            )

    def toggle_monitoring(self):

        if self.timer.isActive():

            self.timer.stop()

            self.pause_button.setText(
                "Reanudar monitoreo"
            )

            self.status_label.setText(
                "Estado: Monitoreo pausado"
            )

        else:

            self.previous_network = None
            self.previous_disk = None

            self.timer.start(1000)

            self.pause_button.setText(
                "Pausar monitoreo"
            )

            self.status_label.setText(
                "Estado: Monitoreo activo"
            )

    def apply_styles(self):

        self.setStyleSheet("""

            QWidget {
                background-color: #101C30;
            }

            #monitoringPageTitle {
                color: white;
                font-size: 27px;
                font-weight: bold;
            }

            #monitoringDescription {
                color: #9AADC2;
                font-size: 13px;
            }

            #monitoringStatus {
                color: #55C8FF;
                font-size: 12px;
            }

            #monitoringCard {
                background-color: #192A40;
                border: 1px solid #29415C;
                border-radius: 12px;
                padding: 12px;
            }

            #monitoringCardTitle {
                color: #55C8FF;
                font-size: 11px;
                font-weight: bold;
            }

            #monitoringCardValue {
                color: white;
                font-size: 22px;
                font-weight: bold;
            }

            #monitoringCardDescription {
                color: #9AADC2;
                font-size: 10px;
            }

            QProgressBar {
                background-color: #293D54;
                border: none;
                border-radius: 4px;
            }

            QProgressBar::chunk {
                background-color: #55C8FF;
                border-radius: 4px;
            }

            #monitoringSection {
                background-color: #192A40;
                border: 1px solid #29415C;
                border-radius: 12px;
                padding: 10px;
            }

            #monitoringSectionTitle {
                color: #55C8FF;
                font-size: 12px;
                font-weight: bold;
                padding-bottom: 8px;
            }

            #monitoringSection QLabel {
                color: #D5E2EF;
                font-size: 11px;
                padding: 5px;
            }

            #monitoringButton {
                background-color: #1676AE;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 12px;
                font-weight: bold;
            }

            #monitoringButton:hover {
                background-color: #2196D2;
            }

            #monitoringUpdateLabel {
                color: #35D18A;
                font-size: 11px;
                padding: 5px;
            }

        """)
