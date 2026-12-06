import sys
from PyQt5.QtWidgets import QApplication, QWidget, QMessageBox, QTableWidgetItem

from form2 import Ui_Widget2
from podcluch import Connection


class Widget2(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.ui = Ui_Widget2()
        self.ui.setupUi(self)

        self.connect = Connection()

        self.ui.exit.clicked.connect(self.exit)
        self.ui.comboBox.currentTextChanged.connect(self.on_combo_changed)
        self.ui.pushButton_4.clicked.connect(self.poisk)

        self.current_index = 0

        self.pokazat_sotrudniki()

    def on_combo_changed(self, text):
        if text == "Сотрудники":
            self.current_index = 0
            self.pokazat_sotrudniki()

        elif text == "История должностей":
            self.current_index = 1
            self.pokazat_istoriyu()

        elif text == "Подразделения":
            self.current_index = 2
            self.pokazat_podrazdeleniya()

        elif text == "Помещения":
            self.current_index = 3
            self.pokazat_pomeshcheniya()

        elif text == "История перемещений":
            self.current_index = 4
            self.pokazat_peremeshcheniya()

        elif text == "Проекты":
            self.current_index = 5
            self.pokazat_proekty()

        elif text == "Заказчики":
            self.current_index = 6
            self.pokazat_zakazchiki()

    def poisk(self):
        search_text = self.ui.lineEdit.text().strip()

        if self.current_index == 0:
            self.pokazat_sotrudniki(search_text)

        elif self.current_index == 1:
            self.pokazat_istoriyu(search_text)

        elif self.current_index == 2:
            self.pokazat_podrazdeleniya(search_text)

        elif self.current_index == 3:
            self.pokazat_pomeshcheniya(search_text)

        elif self.current_index == 4:
            self.pokazat_peremeshcheniya(search_text)

        elif self.current_index == 5:
            self.pokazat_proekty(search_text)

        elif self.current_index == 6:
            self.pokazat_zakazchiki(search_text)

    def pokazat_sotrudniki(self, search_text=""):
        try:
            if search_text:
                self.connect.cur.execute("""
                    SELECT
                        s.fio,
                        d.nazvanie_dolzhnosti,
                        p.nazvanie_podrazdeleniya,
                        COALESCE(pm.nomer_pomeshcheniya, '—')
                    FROM sotrudniki s
                    JOIN dolzhnosti d ON s.id_dolzhnosti = d.id_dolzhnosti
                    JOIN podrazdeleniya p ON s.id_podrazdeleniya = p.id_podrazdeleniya
                    LEFT JOIN pomeshcheniya pm ON s.id_pomeshcheniya = pm.id_pomeshcheniya
                    WHERE s.fio ILIKE %s
                    ORDER BY s.fio
                """, (f"%{search_text}%",))
            else:
                self.connect.cur.execute("""
                    SELECT
                        s.fio,
                        d.nazvanie_dolzhnosti,
                        p.nazvanie_podrazdeleniya,
                        COALESCE(pm.nomer_pomeshcheniya, '—')
                    FROM sotrudniki s
                    JOIN dolzhnosti d ON s.id_dolzhnosti = d.id_dolzhnosti
                    JOIN podrazdeleniya p ON s.id_podrazdeleniya = p.id_podrazdeleniya
                    LEFT JOIN pomeshcheniya pm ON s.id_pomeshcheniya = pm.id_pomeshcheniya
                    ORDER BY s.fio
                """)

            headers = ["ФИО", "Должность", "Подразделение", "Помещение"]
            data = self.connect.cur.fetchall()
            self.vivesti_v_tablicu(data, headers)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить сотрудников:\n{e}")

    def pokazat_istoriyu(self, search_text=""):
        try:
            if search_text:
                self.connect.cur.execute("""
                    SELECT
                        s.fio,
                        COALESCE(h.staraya_dolzhnost, '—'),
                        h.novaya_dolzhnost,
                        TO_CHAR(h.data_smeny, 'DD.MM.YYYY')
                    FROM istoriya_dolzhnostey h
                    JOIN sotrudniki s ON h.id_sotrudnika = s.id_sotrudnika
                    WHERE s.fio ILIKE %s
                    ORDER BY h.data_smeny DESC
                """, (f"%{search_text}%",))
            else:
                self.connect.cur.execute("""
                    SELECT
                        s.fio,
                        COALESCE(h.staraya_dolzhnost, '—'),
                        h.novaya_dolzhnost,
                        TO_CHAR(h.data_smeny, 'DD.MM.YYYY')
                    FROM istoriya_dolzhnostey h
                    JOIN sotrudniki s ON h.id_sotrudnika = s.id_sotrudnika
                    ORDER BY h.data_smeny DESC
                """)

            headers = ["ФИО", "Старая должность", "Новая должность", "Дата смены"]
            data = self.connect.cur.fetchall()
            self.vivesti_v_tablicu(data, headers)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить историю:\n{e}")

    def pokazat_podrazdeleniya(self, search_text=""):
        try:
            if search_text:
                self.connect.cur.execute("""
                    SELECT
                        nazvanie_podrazdeleniya,
                        COALESCE(kod_podrazdeleniya, '—')
                    FROM podrazdeleniya
                    WHERE nazvanie_podrazdeleniya ILIKE %s
                    ORDER BY nazvanie_podrazdeleniya
                """, (f"%{search_text}%",))
            else:
                self.connect.cur.execute("""
                    SELECT
                        nazvanie_podrazdeleniya,
                        COALESCE(kod_podrazdeleniya, '—')
                    FROM podrazdeleniya
                    ORDER BY nazvanie_podrazdeleniya
                """)

            headers = ["Подразделение", "Код"]
            data = self.connect.cur.fetchall()
            self.vivesti_v_tablicu(data, headers)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить подразделения:\n{e}")

    def pokazat_pomeshcheniya(self, search_text=""):
        try:
            if search_text:
                self.connect.cur.execute("""
                    SELECT
                        pm.nomer_pomeshcheniya,
                        p.nazvanie_podrazdeleniya,
                        pm.vmestimost
                    FROM pomeshcheniya pm
                    JOIN podrazdeleniya p ON pm.id_podrazdeleniya = p.id_podrazdeleniya
                    WHERE pm.nomer_pomeshcheniya ILIKE %s
                    ORDER BY pm.nomer_pomeshcheniya
                """, (f"%{search_text}%",))
            else:
                self.connect.cur.execute("""
                    SELECT
                        pm.nomer_pomeshcheniya,
                        p.nazvanie_podrazdeleniya,
                        pm.vmestimost
                    FROM pomeshcheniya pm
                    JOIN podrazdeleniya p ON pm.id_podrazdeleniya = p.id_podrazdeleniya
                    ORDER BY pm.nomer_pomeshcheniya
                """)

            headers = ["Помещение", "Подразделение", "Вместимость"]
            data = self.connect.cur.fetchall()
            self.vivesti_v_tablicu(data, headers)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить помещения:\n{e}")

    def pokazat_peremeshcheniya(self, search_text=""):
        try:
            if search_text:
                self.connect.cur.execute("""
                    SELECT
                        s.fio,
                        h.nazvanie_obekta,
                        t.nazvanie,
                        TO_CHAR(h.data_peremeshcheniya, 'DD.MM.YYYY')
                    FROM istoriya_peremeshcheniya h
                    JOIN sotrudniki s ON h.id_sotrudnika = s.id_sotrudnika
                    JOIN temy t ON h.id_temy = t.id_temy
                    WHERE s.fio ILIKE %s
                    ORDER BY h.data_peremeshcheniya DESC
                """, (f"%{search_text}%",))
            else:
                self.connect.cur.execute("""
                    SELECT
                        s.fio,
                        h.nazvanie_obekta,
                        t.nazvanie,
                        TO_CHAR(h.data_peremeshcheniya, 'DD.MM.YYYY')
                    FROM istoriya_peremeshcheniya h
                    JOIN sotrudniki s ON h.id_sotrudnika = s.id_sotrudnika
                    JOIN temy t ON h.id_temy = t.id_temy
                    ORDER BY h.data_peremeshcheniya DESC
                """)

            headers = ["ФИО", "Объект", "Тема", "Дата перемещения"]
            data = self.connect.cur.fetchall()
            self.vivesti_v_tablicu(data, headers)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить историю перемещений:\n{e}")

    def pokazat_proekty(self, search_text=""):
        try:
            if search_text:
                self.connect.cur.execute("""
                    SELECT
                        pr.nazvanie,
                        COALESCE(p.nazvanie_podrazdeleniya, '—'),
                        COALESCE(z.nazvanie, '—'),
                        COALESCE(t.nazvanie, '—')
                    FROM proekty pr
                    LEFT JOIN podrazdeleniya p ON pr.id_podrazdeleniya = p.id_podrazdeleniya
                    LEFT JOIN zakazchiki z ON pr.id_zakazchika = z.id_zakazchika
                    LEFT JOIN temy t ON pr.id_temy = t.id_temy
                    WHERE pr.nazvanie ILIKE %s
                    ORDER BY pr.nazvanie
                """, (f"%{search_text}%",))
            else:
                self.connect.cur.execute("""
                    SELECT
                        pr.nazvanie,
                        COALESCE(p.nazvanie_podrazdeleniya, '—'),
                        COALESCE(z.nazvanie, '—'),
                        COALESCE(t.nazvanie, '—')
                    FROM proekty pr
                    LEFT JOIN podrazdeleniya p ON pr.id_podrazdeleniya = p.id_podrazdeleniya
                    LEFT JOIN zakazchiki z ON pr.id_zakazchika = z.id_zakazchika
                    LEFT JOIN temy t ON pr.id_temy = t.id_temy
                    ORDER BY pr.nazvanie
                """)

            headers = ["Проект", "Подразделение", "Заказчик", "Тема"]
            data = self.connect.cur.fetchall()
            self.vivesti_v_tablicu(data, headers)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить проекты:\n{e}")

    def pokazat_zakazchiki(self, search_text=""):
        try:
            if search_text:
                self.connect.cur.execute("""
                    SELECT
                        nazvanie,
                        COALESCE(adres, '—'),
                        COALESCE(telefon, '—'),
                        COALESCE(email, '—')
                    FROM zakazchiki
                    WHERE nazvanie ILIKE %s
                    ORDER BY nazvanie
                """, (f"%{search_text}%",))
            else:
                self.connect.cur.execute("""
                    SELECT
                        nazvanie,
                        COALESCE(adres, '—'),
                        COALESCE(telefon, '—'),
                        COALESCE(email, '—')
                    FROM zakazchiki
                    ORDER BY nazvanie
                """)

            headers = ["Заказчик", "Адрес", "Телефон", "Email"]
            data = self.connect.cur.fetchall()
            self.vivesti_v_tablicu(data, headers)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить заказчиков:\n{e}")

    def vivesti_v_tablicu(self, data, headers):
        self.ui.tableWidget.setRowCount(len(data))
        self.ui.tableWidget.setColumnCount(len(headers))
        self.ui.tableWidget.setHorizontalHeaderLabels(headers)

        for row_num, row_data in enumerate(data):
            for col_num, cell_data in enumerate(row_data):
                item = QTableWidgetItem(str(cell_data))
                self.ui.tableWidget.setItem(row_num, col_num, item)

        self.ui.tableWidget.resizeColumnsToContents()

    def exit(self):
        self.hide()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = Widget2()
    widget.show()
    sys.exit(app.exec())
