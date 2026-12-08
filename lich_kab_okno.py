
from PyQt5.QtWidgets import QWidget, QMessageBox
from lich_kab import Ui_Widget
from podcluch import Connection


class LichKab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.ui = Ui_Widget()
        self.ui.setupUi(self)

        self.connect = Connection()
        self.id_sotrudnika = None

        self.ui.close.clicked.connect(self.exit)

    def showEvent(self, event):
        super().showEvent(event)

        if self.id_sotrudnika is not None:
            self.load_data()

    def load_data(self):
        try:
            self.connect.cur.execute("""
                SELECT
                    s.fio,
                    p.nazvanie,
                    s.data_rozhdenia,
                    s.telefon,
                    s.pochta,
                    d.nazvanie_dolzhnosti,
                    pod.nazvanie_podrazdeleniya,
                    pom.nomer_pomeshcheniya
                FROM sotrudniki s
                JOIN pol p ON s.id_pol = p.id_pol
                JOIN dolzhnosti d ON s.id_dolzhnosti = d.id_dolzhnosti
                JOIN podrazdeleniya pod
                    ON s.id_podrazdeleniya = pod.id_podrazdeleniya
                LEFT JOIN pomeshcheniya pom
                    ON s.id_pomeshcheniya = pom.id_pomeshcheniya
                WHERE s.id_sotrudnika = %s
            """, (self.id_sotrudnika,))

            data = self.connect.cur.fetchone()

            if data is None:
                QMessageBox.warning(self, "Ошибка", "Данные сотрудника не найдены")
                return

            self.ui.label_fio.setText(str(data[0]))
            self.ui.label_pol.setText(str(data[1]))
            self.ui.label_data_rogh.setText(
                data[2].strftime("%d.%m.%Y") if data[2] else ""
            )
            self.ui.label_tel.setText(str(data[3] or ""))
            self.ui.label_13.setText(str(data[4] or ""))
            self.ui.label_dol.setText(str(data[5]))
            self.ui.label_podrazdel.setText(str(data[6]))
            self.ui.label_nomer_pomesh.setText(str(data[7] or "Не назначено"))

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def exit(self):
        self.hide()
