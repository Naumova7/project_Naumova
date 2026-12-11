import sys
import hashlib
from PyQt5.QtWidgets import QApplication, QWidget, QMessageBox
from PyQt5 import uic

from podcluch import Connection
from main import Widget2
from form1 import Ui_Widget
from kadr_sotrud import KadtSotr
from lich_kab_okno import LichKab
from ryk_podrazdelenie import RykPodrazdel

class Widget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ui = Ui_Widget()
        self.ui.setupUi(self)
        self.connect = Connection()
        self.glav = None
        self.login = 0
        self.parol = 0
        self.ui.vxod.clicked.connect(self.auth)

    def auth(self):
        self.login = self.ui.lineEdit_2.text()
        self.parol = self.ui.parol.text()

        hash_parol = hashlib.sha256(self.parol.encode()).hexdigest()

        cursor = self.connect.cur
        cursor.execute("SELECT parol, rol, id_sotrudnika FROM users WHERE login = %s",(self.login,))
        outpu = cursor.fetchone()

        if outpu is None:
            QMessageBox.information(self, "Сообщение", "Пользователь не зарегистрирован")
            return

        parol_bd, rol, id_sotrudnika = outpu

        if parol_bd != hash_parol and parol_bd != self.parol:
            QMessageBox.warning(self, "Ошибка", "Неверный пароль")
            return

        if parol_bd == self.parol:
            cursor.execute("UPDATE users SET parol = %s WHERE login = %s",(hash_parol, self.login))
            self.connect.con.commit()

        if rol == 'Администратор':
            self.glav = Widget2()
        elif rol == 'Кадровый сотрудник':
            self.glav = KadtSotr()
        elif rol == 'Руководитель подразделения':
            self.glav = RykPodrazdel()
        elif rol == 'Обычный сотрудник':
            self.glav = LichKab()
        else:
            QMessageBox.warning(self, "Предупреждение", f"Для роли {rol} пока нет окна")
            return

        self.glav.rol = rol
        self.glav.id_sotrudnika = id_sotrudnika

        QMessageBox.information(self, "Сообщение", "Вход совершен")
        self.glav.show()
        self.close()



if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = Widget()
    widget.show()
    app.exec()
