from PyQt5.QtWidgets import QApplication, QWidget, QMessageBox, QTableWidgetItem
from form1 import Ui_Widget
from podcluch import Connection

class Widget3(QWidget):
    def __init__(self):
        super().__init__()

        self.ui = Ui_Widget()
        self.ui.setupUi(self)

        self.connect = Connection()

        self.ui.close.clicked.connect(self.close)
        self.ui.sotrud.clicked.connect(self.sotrud)
        self.ui.istor_dol.clicked.connect(self.istor_dol)
        self.ui.add.clicked.connect(self.add)
        self.ui.red.clicked.connect(self.red)
        self.ui.delete_2.clicked.connect(self.delete_2)

        self.current_index = 0

        self.pokazat_sotrudniki()
