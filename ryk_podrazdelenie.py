from PyQt5.QtWidgets import QWidget
from rykovod_podrazdel import Ui_Widget


class RykPodrazdel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.ui = Ui_Widget()
        self.ui.setupUi(self)

        self.ui.close.clicked.connect(self.exit)

    def exit(self):
        self.hide()
