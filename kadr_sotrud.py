
import re
from PyQt5.QtWidgets import QWidget, QMessageBox, QTableWidgetItem, QInputDialog
from kadr_sotr import Ui_Widget
from podcluch import Connection
from PyQt5.QtCore import Qt, QEvent


class KadtSotr(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.ui = Ui_Widget()
        self.ui.setupUi(self)
        self.connect = Connection()
        self.ui.close.clicked.connect(self.exit)
        self.ui.sotrud.clicked.connect(self.show_sotrudniki)
        self.ui.istor_dol.clicked.connect(self.show_istor_dol)
        self.ui.istor_perem.clicked.connect(self.show_istor_perem)
        self.ui.add.clicked.connect(self.dobavit)
        self.ui.red.clicked.connect(self.izmenit)
        self.ui.delete_2.clicked.connect(self.delete)
        self.ui.tableWidget.installEventFilter(self)

    def exit(self):
        self.hide()

    def show_sotrudniki(self):
        try:
            self.connect.cur.execute("""
                SELECT
                    s.fio,
                    d.nazvanie_dolzhnosti,
                    p.nazvanie_podrazdeleniya,
                    COALESCE(pm.nomer_pomeshcheniya, '—'),
                    s.id_sotrudnika
                FROM sotrudniki s
                JOIN dolzhnosti d ON s.id_dolzhnosti = d.id_dolzhnosti
                JOIN podrazdeleniya p ON s.id_podrazdeleniya = p.id_podrazdeleniya
                LEFT JOIN pomeshcheniya pm ON s.id_pomeshcheniya = pm.id_pomeshcheniya
                ORDER BY s.fio
            """)

            data = self.connect.cur.fetchall()
            headers = ["ФИО", "Должность", "Подразделение", "Помещение"]

            self.vivesti_v_tablicu(data, headers)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить сотрудников:\n{e}")

    def show_istor_dol(self):
        self.connect.cur.execute("""
            SELECT
                s.fio,
                i.staraya_dolzhnost,
                i.novaya_dolzhnost,
                i.data_smeny
            FROM istoriya_dolzhnostey i
            JOIN sotrudniki s ON i.id_sotrudnika = s.id_sotrudnika
            ORDER BY i.data_smeny
        """)

        data = self.connect.cur.fetchall()
        headers = ["ФИО", "Старая должность", "Новая должность", "Дата изменения"]
        self.show_table(data, headers)

    def show_istor_perem(self):
        self.connect.cur.execute("""
            SELECT
                s.fio,
                i.nazvanie_obekta,
                t.nazvanie,
                i.data_peremeshcheniya
            FROM istoriya_peremeshcheniya i
            JOIN sotrudniki s ON i.id_sotrudnika = s.id_sotrudnika
            JOIN temy t ON i.id_temy = t.id_temy
            ORDER BY i.data_peremeshcheniya
        """)

        data = self.connect.cur.fetchall()
        headers = ["ФИО", "Название объекта", "Тема", "Дата перемещения"]
        self.show_table(data, headers)

    def show_table(self, data, headers):
        table = self.ui.tableWidget
        table.clearContents()
        table.setRowCount(len(data))
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)

        for i in range(len(data)):
            for j in range(len(data[i])):
                table.setItem(i, j, QTableWidgetItem(str(data[i][j])))

        table.resizeColumnsToContents()

    def vivesti_v_tablicu(self, data, headers):
        table = self.ui.tableWidget
        table.clearContents()
        table.setRowCount(len(data) + 1)
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)

        for row_num, row_data in enumerate(data):
            record_id = row_data[-1]
            values = row_data[:-1]
            for col_num, cell_data in enumerate(values):
                item = QTableWidgetItem(str(cell_data))
                if col_num == 0:
                    item.setData(Qt.UserRole, record_id)
                table.setItem(row_num, col_num, item)
        table.resizeColumnsToContents()

    def dobavit(self):
        table = self.ui.tableWidget
        row = table.rowCount() - 1

        def get_value(column):
            item = table.item(row, column)
            return item.text().strip() if item else ""

        fio = get_value(0)
        dolzhnost = get_value(1)
        podrazdelenie = get_value(2)
        pomeshchenie = get_value(3)

        if not fio or not dolzhnost or not podrazdelenie:
            QMessageBox.warning(self, "Ошибка", "Заполните ФИО, должность и подразделение")
            return

        if not re.fullmatch(r'[А-Яа-яЁёA-Za-z -]+', fio):
            QMessageBox.warning(self, "Ошибка", "ФИО должно содержать только буквы")
            return

        try:
            self.connect.cur.execute("SELECT id_sotrudnika FROM sotrudniki WHERE fio = %s",(fio,))

            if self.connect.cur.fetchone():
                QMessageBox.warning(self, "Ошибка", "Такой сотрудник уже существует")
                return

            self.connect.cur.execute("SELECT id_dolzhnosti FROM dolzhnosti WHERE nazvanie_dolzhnosti = %s", (dolzhnost,))
            result = self.connect.cur.fetchone()

            if result:
                dolzhnost_id = result[0]
            else:
                self.connect.cur.execute("INSERT INTO dolzhnosti (nazvanie_dolzhnosti) VALUES (%s) RETURNING id_dolzhnosti",(dolzhnost,))
                dolzhnost_id = self.connect.cur.fetchone()[0]

            self.connect.cur.execute("SELECT id_podrazdeleniya FROM podrazdeleniya WHERE nazvanie_podrazdeleniya = %s",(podrazdelenie,))
            result = self.connect.cur.fetchone()

            if result:
                podrazdelenie_id = result[0]
            else:
                self.connect.cur.execute("INSERT INTO podrazdeleniya (nazvanie_podrazdeleniya) VALUES (%s) RETURNING id_podrazdeleniya",(podrazdelenie,))
                podrazdelenie_id = self.connect.cur.fetchone()[0]

            pomeshchenie_id = None

            if pomeshchenie and pomeshchenie != "—":
                self.connect.cur.execute("SELECT id_pomeshcheniya FROM pomeshcheniya WHERE nomer_pomeshcheniya = %s AND id_podrazdeleniya = %s",(pomeshchenie, podrazdelenie_id))
                result = self.connect.cur.fetchone()

                if result:
                    pomeshchenie_id = result[0]
                else:
                    self.connect.cur.execute("INSERT INTO pomeshcheniya(nomer_pomeshcheniya, id_podrazdeleniya, vmestimost) VALUES (%s, %s, 10) RETURNING id_pomeshcheniya", (pomeshchenie, podrazdelenie_id))
                    pomeshchenie_id = self.connect.cur.fetchone()[0]

            self.connect.cur.execute("INSERT INTO sotrudniki (fio, id_podrazdeleniya, id_dolzhnosti, id_pol, id_pomeshcheniya) VALUES (%s, %s, %s, 1, %s)",(fio, podrazdelenie_id, dolzhnost_id, pomeshchenie_id))

            self.connect.con.commit()
            self.show_sotrudniki()

            QMessageBox.information(self, "Успех", "Сотрудник успешно добавлен")

        except Exception as e:
            self.connect.con.rollback()
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить сотрудника:\n{e}")

    def izmenit(self):
        table = self.ui.tableWidget
        row = table.currentRow()

        if row < 0 or row == table.rowCount() - 1:
            QMessageBox.warning(self, "Ошибка", "Выберите существующего сотрудника")
            return

        first_item = table.item(row, 0)
        record_id = first_item.data(Qt.UserRole) if first_item else None

        if record_id is None:
            QMessageBox.warning(self, "Ошибка", "Не удалось определить ID сотрудника")
            return

        headers = ["ФИО", "Должность", "Подразделение", "Помещение"]

        values = [
            table.item(row, i).text() if table.item(row, i) else ""
            for i in range(4)
        ]

        choices = [f"{headers[i]}: {values[i]}" for i in range(4)]

        field, ok = QInputDialog.getItem(
            self, "Изменение сотрудника", "Выберите поле:",
            choices, 0, False
        )

        if not ok:
            return

        index = choices.index(field)

        new_value, ok = QInputDialog.getText(
            self, "Изменение сотрудника",
            f"Введите новое значение для поля «{headers[index]}»:",
            text=values[index]
        )

        if not ok:
            return

        new_value = new_value.strip()

        if not new_value and headers[index] != "Помещение":
            QMessageBox.warning(self, "Ошибка", "Поле не может быть пустым")
            return

        if headers[index] == "ФИО":
            if not re.fullmatch(r'[А-Яа-яЁёA-Za-z -]+', new_value):
                QMessageBox.warning(self, "Ошибка", "ФИО должно содержать только буквы")
                return

        try:
            if headers[index] == "ФИО":
                self.connect.cur.execute("UPDATE sotrudniki SET fio = %s WHERE id_sotrudnika = %s",(new_value, record_id))

            elif headers[index] == "Должность":
                self.connect.cur.execute("SELECT id_dolzhnosti FROM dolzhnosti WHERE nazvanie_dolzhnosti = %s",(new_value,))
                result = self.connect.cur.fetchone()

                if not result:
                    QMessageBox.warning(self, "Ошибка", "Такой должности нет в базе")
                    return

                self.connect.cur.execute("UPDATE sotrudniki SET id_dolzhnosti = %s WHERE id_sotrudnika = %s",(result[0], record_id))

            elif headers[index] == "Подразделение":
                self.connect.cur.execute("SELECT id_podrazdeleniya FROM podrazdeleniya WHERE nazvanie_podrazdeleniya = %s",(new_value,))
                result = self.connect.cur.fetchone()

                if not result:
                    QMessageBox.warning(self, "Ошибка", "Такого подразделения нет в базе")
                    return

                self.connect.cur.execute("UPDATE sotrudniki SET id_podrazdeleniya = %s WHERE id_sotrudnika = %s",(result[0], record_id))

            elif headers[index] == "Помещение":
                if new_value == "—" or not new_value:
                    self.connect.cur.execute("UPDATE sotrudniki SET id_pomeshcheniya = NULL WHERE id_sotrudnika = %s",(record_id,))
                else:
                    self.connect.cur.execute("SELECT id_podrazdeleniya FROM sotrudniki WHERE id_sotrudnika = %s",(record_id,))
                    podrazdelenie = self.connect.cur.fetchone()

                    self.connect.cur.execute("SELECT id_pomeshcheniya FROM pomeshcheniya WHERE nomer_pomeshcheniya = %s AND id_podrazdeleniya = %s", (new_value, podrazdelenie[0]))
                    result = self.connect.cur.fetchone()

                    if not result:
                        QMessageBox.warning(self, "Ошибка", "В выбранном подразделении нет такого помещения")
                        return

                    self.connect.cur.execute("UPDATE sotrudniki SET id_pomeshcheniya = %s WHERE id_sotrudnika = %s",(result[0], record_id))

            self.connect.con.commit()
            self.show_sotrudniki()

            QMessageBox.information(self, "Успех", "Данные сотрудника изменены")

        except Exception as e:
            self.connect.con.rollback()
            QMessageBox.critical(self, "Ошибка", f"Не удалось изменить сотрудника:\n{e}")

    def delete(self):
        table = self.ui.tableWidget
        row = table.currentRow()

        if row < 0 or row == table.rowCount() - 1:
            QMessageBox.warning(self, "Ошибка", "Выберите сотрудника")
            return

        first_item = table.item(row, 0)
        record_id = first_item.data(Qt.UserRole) if first_item else None

        if record_id is None:
            QMessageBox.warning(self, "Ошибка", "Не удалось определить ID сотрудника")
            return

        answer = QMessageBox.question(self,"Удаление","Вы действительно хотите удалить выбранного сотрудника?",QMessageBox.Yes | QMessageBox.No)

        if answer == QMessageBox.No:
            return

        try:
            self.connect.cur.execute("DELETE FROM sotrudniki WHERE id_sotrudnika = %s",(record_id,))

            self.connect.con.commit()
            self.show_sotrudniki()

            QMessageBox.information(self, "Успех", "Сотрудник удалён")

        except Exception as e:
            self.connect.con.rollback()
            QMessageBox.critical(self, "Ошибка", f"Не удалось удалить сотрудника:\n{e}")

    def eventFilter(self, obj, event):
        if obj == self.ui.tableWidget and event.type() == QEvent.KeyPress:
            if event.key() in (Qt.Key_Return, Qt.Key_Enter):
                row = self.ui.tableWidget.currentRow()

                if row == self.ui.tableWidget.rowCount() - 1:
                    self.dobavit()
                    return True

        return super().eventFilter(obj, event)

