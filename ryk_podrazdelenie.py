from PyQt5.QtWidgets import QWidget, QMessageBox, QTableWidgetItem
from PyQt5.QtCore import Qt
from rykovod_podrazdel import Ui_Widget
from podcluch import Connection


class RykPodrazdel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.ui = Ui_Widget()
        self.ui.setupUi(self)

        self.connect = Connection()
        self.id_sotrudnika = None
        self.id_podrazdeleniya = None
        self.current_view = "Сотрудники"

        self.ui.close.clicked.connect(self.exit)
        self.ui.comboBox.currentTextChanged.connect(self.load_data)

        self.ui.kard_sotrud.clicked.connect(self.card_sotrud)
        self.ui.istor_dol.clicked.connect(self.istor_dolzh)
        self.ui.istor_peremesh.clicked.connect(self.istor_perem)
        self.ui.back.clicked.connect(self.back)

        self.get_podrazdelenie()


    def get_podrazdelenie(self):
        try:
            self.connect.cur.execute("SELECT id_podrazdeleniya FROM users WHERE rol = 'Руководитель подразделения'")
            data = self.connect.cur.fetchone()

            if data is None:
                QMessageBox.warning(
                    self, "Ошибка", "Подразделение руководителя не найдено"
                )
                return

            self.id_podrazdeleniya = data[0]
            self.load_data()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def load_data(self):
        if self.id_podrazdeleniya is None:
            return

        razdel = self.ui.comboBox.currentText()
        self.current_view = razdel

        try:
            if razdel == "Сотрудники":
                self.connect.cur.execute("""
                    SELECT
                        s.id_sotrudnika,
                        s.fio,
                        d.nazvanie_dolzhnosti,
                        s.telefon,
                        s.pochta
                    FROM sotrudniki s
                    JOIN dolzhnosti d
                        ON s.id_dolzhnosti = d.id_dolzhnosti
                    WHERE s.id_podrazdeleniya = %s
                    ORDER BY s.fio
                """, (self.id_podrazdeleniya,))

                headers = ["ID", "ФИО", "Должность", "Телефон", "Почта"]

            elif razdel == "Заказчики":
                self.connect.cur.execute("""
                    SELECT id_zakazchika, nazvanie, adres, telefon, email
                    FROM zakazchiki
                    ORDER BY nazvanie
                """)

                headers = ["ID", "Название", "Адрес", "Телефон", "Email"]

            elif razdel == "Тема направления":
                self.connect.cur.execute("""
                    SELECT id_temy, nazvanie, opisanie
                    FROM temy
                    ORDER BY nazvanie
                """)

                headers = ["ID", "Название темы", "Описание"]

            elif razdel == "Проекты":
                self.connect.cur.execute("""
                    SELECT
                        p.id_proekta,
                        p.nazvanie,
                        z.nazvanie,
                        t.nazvanie
                    FROM proekty p
                    LEFT JOIN zakazchiki z
                        ON p.id_zakazchika = z.id_zakazchika
                    LEFT JOIN temy t
                        ON p.id_temy = t.id_temy
                    WHERE p.id_podrazdeleniya = %s
                    ORDER BY p.nazvanie
                """, (self.id_podrazdeleniya,))

                headers = ["ID", "Проект", "Заказчик", "Тема"]

            elif razdel == "История перемещения":
                self.connect.cur.execute("""
                    SELECT
                        s.fio,
                        i.nazvanie_obekta,
                        t.nazvanie,
                        i.data_peremeshcheniya
                    FROM istoriya_peremeshcheniya i
                    JOIN sotrudniki s
                        ON i.id_sotrudnika = s.id_sotrudnika
                    JOIN temy t
                        ON i.id_temy = t.id_temy
                    WHERE s.id_podrazdeleniya = %s
                    ORDER BY i.data_peremeshcheniya
                """, (self.id_podrazdeleniya,))

                headers = ["Сотрудник", "Объект", "Тема", "Дата"]

            else:
                return

            data = self.connect.cur.fetchall()
            self.show_table(headers, data)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def show_table(self, headers, data):
        self.ui.tableWidget.clear()
        self.ui.tableWidget.setColumnCount(len(headers))
        self.ui.tableWidget.setHorizontalHeaderLabels(headers)
        self.ui.tableWidget.setRowCount(len(data))

        for row, values in enumerate(data):
            for column, value in enumerate(values):
                item = QTableWidgetItem(
                    str(value) if value is not None else ""
                )
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.ui.tableWidget.setItem(row, column, item)

        self.ui.tableWidget.resizeColumnsToContents()

    def get_selected_sotrudnik(self):
        if self.current_view != "Сотрудники":
            QMessageBox.warning(
                self, "Предупреждение",
                "Сначала выберите таблицу «Сотрудники»"
            )
            return None

        row = self.ui.tableWidget.currentRow()

        if row < 0:
            QMessageBox.warning(
                self, "Предупреждение",
                "Выберите сотрудника в таблице"
            )
            return None

        return self.ui.tableWidget.item(row, 0).text()

    def card_sotrud(self):
        id_sotrudnika = self.get_selected_sotrudnik()

        if id_sotrudnika is None:
            return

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
            """, (id_sotrudnika,))

            data = self.connect.cur.fetchone()

            if data is None:
                QMessageBox.warning(
                    self, "Ошибка", "Данные сотрудника не найдены"
                )
                return

            headers = ["Параметр", "Информация"]

            names = [
                "ФИО",
                "Пол",
                "Дата рождения",
                "Телефон",
                "Электронная почта",
                "Должность",
                "Подразделение",
                "Помещение"
            ]

            values = [
                data[0],
                data[1],
                data[2].strftime("%d.%m.%Y") if data[2] else "",
                data[3],
                data[4],
                data[5],
                data[6],
                data[7] or "Не назначено"
            ]

            result = list(zip(names, values))
            self.current_view = "Карточка сотрудника"
            self.show_table(headers, result)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def istor_dolzh(self):
        id_sotrudnika = self.get_selected_sotrudnik()

        if id_sotrudnika is None:
            return

        try:
            self.connect.cur.execute("""
                SELECT
                    staraya_dolzhnost,
                    novaya_dolzhnost,
                    data_smeny
                FROM istoriya_dolzhnostey
                WHERE id_sotrudnika = %s
                ORDER BY data_smeny
            """, (id_sotrudnika,))

            data = self.connect.cur.fetchall()

            headers = [
                "Старая должность",
                "Новая должность",
                "Дата изменения"
            ]

            self.current_view = "История изменения должностей"
            self.show_table(headers, data)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def istor_perem(self):
        id_sotrudnika = self.get_selected_sotrudnik()

        if id_sotrudnika is None:
            return

        try:
            self.connect.cur.execute("""
                SELECT
                    i.nazvanie_obekta,
                    t.nazvanie,
                    i.data_peremeshcheniya
                FROM istoriya_peremeshcheniya i
                JOIN temy t ON i.id_temy = t.id_temy
                WHERE i.id_sotrudnika = %s
                ORDER BY i.data_peremeshcheniya
            """, (id_sotrudnika,))

            data = self.connect.cur.fetchall()

            headers = ["Объект", "Тема направления", "Дата перемещения"]

            self.current_view = "История перемещения сотрудника"
            self.show_table(headers, data)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def back(self):
        self.ui.comboBox.setCurrentText("Сотрудники")
        self.current_view = "Сотрудники"
        self.load_data()

    def exit(self):
        self.hide()


