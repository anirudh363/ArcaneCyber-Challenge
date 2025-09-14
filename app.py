import sys
import webbrowser
import yaml
from pathlib import Path

from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QPixmap, QMouseEvent
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGraphicsBlurEffect 

WINDOW_WIDTH = 500
WINDOW_HEIGHT = 300

BACKGROUND_IMAGE = "assets/tron.png"
YAML_FILE = "data.yaml"

CARD_WIDTH = 320
CARD_HEIGHT = 120

BORDER_COLOR_NORMAL = "#00e5ff"
BORDER_COLOR_HOVER = "#0268EC"
TRANSPARENT_BACKGROUND = "rgba(0, 0, 0, 140)"


# Read YAML
def load_yaml(path: str):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {
            "Message": "Error loading YAML file"
        }
    
# Tooltip on Hover
class TooltipPopup(QWidget):
    def __init__(self, parent=None, text=""):
        super().__init__(parent, Qt.FramelessWindowHint) #####
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.label = QLabel(text, self)
        self.label.setWordWrap(True)
        self.label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.label.setStyleSheet("""
        QLabel {
                background: rgba(60, 60, 60, 230);
                color: #f0f0f0;
                padding: 8px;
                border-radius: 6px;
                font-size: 11px;
                }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)
        self.adjustSize()

    
    def set_text(self, text: str):
        self.label.setText(text)
        self.adjustSize()

# Scorecard
class ScoreCard(QWidget):
    def __init__(self, parent_window: QWidget, bg_pixmap: QPixmap, yaml_data: dict):
        super().__init__(parent_window)
        self.parent_window = parent_window
        self.bg_pixmap = bg_pixmap
        self.yaml_data = yaml_data

        self.setFixedSize(CARD_WIDTH, CARD_HEIGHT)
        self.setCursor(Qt.PointingHandCursor)

        self.setObjectName("scorecard")
        self.setStyleSheet(self._stylesheet(BORDER_COLOR_NORMAL))

        self.blur_label = QLabel(self)
        self.blur_label.setGeometry(0, 0, CARD_WIDTH, CARD_HEIGHT)

        self.overlay = QLabel(self)
        self.overlay.setGeometry(0, 0, CARD_WIDTH, CARD_HEIGHT)

        self.overlay = QLabel(self)
        self.overlay.setGeometry(0, 0, CARD_WIDTH, CARD_HEIGHT)
        self.overlay.setStyleSheet(f"background-color: {TRANSPARENT_BACKGROUND}; border-radius: 10px;")
        self.overlay.lower()

        content_widget = QWidget(self)
        content_widget.setGeometry(0, 0, CARD_WIDTH, CARD_HEIGHT)
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(14, 10, 14, 10)
        title = QLabel("TRON Legacy")
        title.setStyleSheet("color: white; font-weight: 600;")
        subtitle = QLabel("Click to open")
        subtitle.setStyleSheet("color: rgba(255,255,255,0.85); font-size: 11px;")
        content_layout.addWidget(title)
        content_layout.addWidget(subtitle)
        content_layout.addStretch()

        content_widget.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.tooltip = TooltipPopup(None)
        self.tooltip.set_text(self._yaml_to_text(self.yaml_data))
        self.tooltip.hide()

        self.update_blur()

    def _yaml_to_text(self, d: dict) -> str:
        lines = []
        for k, v in (d.items() if isinstance(d, dict) else []):
            lines.append(f"{k}: {v}")
        return "\n".join(lines) if lines else "No data"
    
    def _stylesheet(self, border_color: str) -> str:
        return f"""
            QWidget {{
                border-radius: 10px;
                border: 3px solid {border_color};
                background: transparent;
            }}
        """
    
    def enterEvent(self, event):
        self.setStyleSheet(self._stylesheet(BORDER_COLOR_HOVER))
        global_mid = self.mapToGlobal(QPoint(self.width() // 2, self.height()))
        popup_x = global_mid.x() - (self.tooltip.width() // 2)
        popup_y = global_mid.y() + 10
        self.tooltip.move(popup_x, popup_y)
        self.tooltip.show()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.setStyleSheet(self._stylesheet(BORDER_COLOR_NORMAL))
        self.tooltip.hide()
        super().leaveEvent(event)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            webbrowser.open("https://en.wikipedia.org/wiki/Tron:_Legacy")
        super().mousePressEvent(event)

    def update_blur(self):
        parent = self.parent_window

        win_w, win_h = parent.width(), parent.height()
        card_x = self.x()
        card_y = self.y()

        try:
            cropped = self.bg_pixmap.copy(card_x, card_y, CARD_WIDTH, CARD_HEIGHT)
        except Exception:
            cropped = self.bg_pixmap.scaled(CARD_WIDTH, CARD_HEIGHT, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)

        self.blur_label.setPixmap(cropped)
        blur = QGraphicsBlurEffect(self)
        blur.setBlurRadius(10)
        self.blur_label.setGraphicsEffect(blur)
        self.blur_label.lower()

# Main Window
class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tron Scorecard (Challenge)")
        self.setFixedSize(WINDOW_WIDTH, WINDOW_HEIGHT)

        self.bg_path = Path(BACKGROUND_IMAGE)

        self.bg_pixmap_full = QPixmap(str(self.bg_path))

        self.bg_scaled = self.bg_pixmap_full.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)

        self.bg_label = QLabel(self)
        self.bg_label.setPixmap(self.bg_scaled)
        self.bg_label.setGeometry(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)

        yaml_data = load_yaml(YAML_FILE)

        self.card = ScoreCard(self, self.bg_scaled, yaml_data)
        self.center_card()

    def center_card(self):
        x = (self.width() - CARD_WIDTH) // 2
        y = (self.height() - CARD_HEIGHT) // 2
        self.card.move(x, y)
        self.card.update_blur()


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
