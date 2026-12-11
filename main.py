import sys
import re
from PyQt5.QtWidgets import QApplication, QWidget, QMessageBox, QTableWidgetItem, QInputDialog
from PyQt5.QtCore import Qt, QEvent
from form2 import Ui_Widget2
from podcluch import Connection
from datetime import datetime

class Widget2(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.ui = Ui_Widget2()
        self.ui.setupUi(self)

        self.connect = Connection()

        self.ui.exit.clicked.connect(self.exit)
        self.ui.comboBox.currentTextChanged.connect(self.on_combo_changed)
        self.ui.pushButton_4.clicked.connect(self.poisk)
        self.ui.add.clicked.connect(self.dobavit)
        self.ui.izm.clicked.connect(self.izmenit)

        self.ui.tableWidget.installEventFilter(self)
        self.current_index = 0

        self.pokazat_sotrudniki()

    def on_combo_changed(self, text):
        if text == "Сотрудники":
            self.current_index = 0
            self.pokazat_sotrudniki()

        elif text == "Пользователи":
            self.current_index = 1
            self.pokazat_polzovateli()

        elif text == "История должностей":
            self.current_index = 2
            self.pokazat_istoriyu()

        elif text == "Подразделения":
            self.current_index = 3
            self.pokazat_podrazdeleniya()

        elif text == "Помещения":
            self.current_index = 4
            self.pokazat_pomeshcheniya()

        elif text == "История перемещений":
            self.current_index = 5
            self.pokazat_peremeshcheniya()

        elif text == "Проекты":
            self.current_index = 6
            self.pokazat_proekty()

        elif text == "Заказчики":
            self.current_index = 7
            self.pokazat_zakazchiki()

    def poisk(self):
        search_text = self.ui.lineEdit.text().strip()

        if self.current_index == 0:
            self.pokazat_sotrudniki(search_text)

        elif self.current_index == 1:
            self.pokazat_polzovateli(search_text)

        elif self.current_index == 2:
            self.pokazat_istoriyu(search_text)

        elif self.current_index == 3:
            self.pokazat_podrazdeleniya(search_text)

        elif self.current_index == 4:
            self.pokazat_pomeshcheniya(search_text)

        elif self.current_index == 5:
            self.pokazat_peremeshcheniya(search_text)

        elif self.current_index == 6:
            self.pokazat_proekty(search_text)

        elif self.current_index == 7:
            self.pokazat_zakazchiki(search_text)

    def pokazat_sotrudniki(self, search_text=""):
        try:
            if search_text:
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
                    WHERE s.fio ILIKE %s
                    ORDER BY s.fio
                """, (f"%{search_text}%",))
            else:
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

            headers = ["ФИО", "Должность", "Подразделение", "Помещение"]
            data = self.connect.cur.fetchall()
            self.vivesti_v_tablicu(data, headers)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить сотрудников:\n{e}")

    def pokazat_polzovateli(self, search_text=""):
        try:
            if search_text:
                self.connect.cur.execute("""
                    SELECT login, rol, id_sotrudnika, id_podrazdeleniya, login
                    FROM users
                    WHERE login ILIKE %s
                    ORDER BY login
                """, (f"%{search_text}%",))
            else:
                self.connect.cur.execute("""
                    SELECT login, rol, id_sotrudnika, id_podrazdeleniya, login
                    FROM users
                    ORDER BY login
                """)

            headers = ["Логин", "Роль", "ID сотрудника", "ID подразделения"]
            data = self.connect.cur.fetchall()
            self.vivesti_v_tablicu(data, headers)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить пользователей:\n{e}")

    def pokazat_istoriyu(self, search_text=""):
        try:
            if search_text:
                self.connect.cur.execute("""
                    SELECT
                        s.fio,
                        COALESCE(h.staraya_dolzhnost, '—'),
                        h.novaya_dolzhnost,
                        TO_CHAR(h.data_smeny, 'DD.MM.YYYY'),
                        h.id_zapisi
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
                        TO_CHAR(h.data_smeny, 'DD.MM.YYYY'),
                        h.id_zapisi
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
                        COALESCE(kod_podrazdeleniya, '—'),
                        id_podrazdeleniya
                    FROM podrazdeleniya
                    WHERE nazvanie_podrazdeleniya ILIKE %s
                    ORDER BY nazvanie_podrazdeleniya
                """, (f"%{search_text}%",))
            else:
                self.connect.cur.execute("""
                    SELECT
                        nazvanie_podrazdeleniya,
                        COALESCE(kod_podrazdeleniya, '—'),
                        id_podrazdeleniya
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
                        pm.vmestimost,
                        pm.id_pomeshcheniya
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
                        pm.vmestimost,
                        pm.id_pomeshcheniya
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
                        TO_CHAR(h.data_peremeshcheniya, 'DD.MM.YYYY'),
                        h.id_peremeshcheniya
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
                        TO_CHAR(h.data_peremeshcheniya, 'DD.MM.YYYY'),
                        h.id_peremeshcheniya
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
                        COALESCE(email, '—'),
                        id_zakazchika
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
                        COALESCE(email, '—'),
                        id_zakazchika
                    FROM zakazchiki
                    ORDER BY nazvanie
                """)

            headers = ["Заказчик", "Адрес", "Телефон", "Email"]
            data = self.connect.cur.fetchall()
            self.vivesti_v_tablicu(data, headers)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить заказчиков:\n{e}")

    def vivesti_v_tablicu(self, data, headers):
        table = self.ui.tableWidget
        table.clearContents()
        table.setRowCount(len(data) + 1)
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)

        for row_num, row_data in enumerate(data):
            if self.current_index in (0, 1, 2, 3, 4, 5, 7):
                record_id = row_data[-1]
                values = row_data[:-1]
            else:
                record_id = None
                values = row_data

            for col_num, cell_data in enumerate(values):
                item = QTableWidgetItem(str(cell_data))

                if col_num == 0 and record_id is not None:
                    item.setData(Qt.UserRole, record_id)

                table.setItem(row_num, col_num, item)

        table.resizeColumnsToContents()

    def dobavit(self):
        table = self.ui.tableWidget
        row = table.rowCount() - 1

        def get_value(column):
            item = table.item(row, column)
            return item.text().strip() if item else ""

        try:
            if self.current_index == 0:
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

                if not re.fullmatch(r'[А-Яа-яЁёA-Za-z0-9 №.,()-]+', dolzhnost):
                    QMessageBox.warning(self, "Ошибка", "Некорректное название должности")
                    return

                if not re.fullmatch(r'[А-Яа-яЁёA-Za-z0-9 №.,()-]+', podrazdelenie):
                    QMessageBox.warning(self, "Ошибка", "Некорректное название подразделения")
                    return

                self.connect.cur.execute("SELECT id_sotrudnika FROM sotrudniki WHERE fio = %s", (fio,))
                if self.connect.cur.fetchone():
                    QMessageBox.warning(self, "Ошибка", "Такой сотрудник уже существует")
                    return

                self.connect.cur.execute("SELECT id_dolzhnosti FROM dolzhnosti WHERE nazvanie_dolzhnosti = %s", (dolzhnost,))
                result = self.connect.cur.fetchone()

                if result:
                    dolzhnost_id = result[0]
                else:
                    self.connect.cur.execute("INSERT INTO dolzhnosti (nazvanie_dolzhnosti) VALUES (%s) RETURNING id_dolzhnosti", (dolzhnost,))
                    dolzhnost_id = self.connect.cur.fetchone()[0]

                self.connect.cur.execute("SELECT id_podrazdeleniya FROM podrazdeleniya WHERE nazvanie_podrazdeleniya = %s", (podrazdelenie,))
                result = self.connect.cur.fetchone()

                if result:
                    podrazdelenie_id = result[0]
                else:
                    self.connect.cur.execute("INSERT INTO podrazdeleniya (nazvanie_podrazdeleniya) VALUES (%s) RETURNING id_podrazdeleniya", (podrazdelenie,))
                    podrazdelenie_id = self.connect.cur.fetchone()[0]

                pomeshchenie_id = None

                if pomeshchenie and pomeshchenie != "—":
                    self.connect.cur.execute("SELECT id_pomeshcheniya FROM pomeshcheniya WHERE nomer_pomeshcheniya = %s AND id_podrazdeleniya = %s", (pomeshchenie, podrazdelenie_id))
                    result = self.connect.cur.fetchone()

                    if result:
                        pomeshchenie_id = result[0]
                    else:
                        self.connect.cur.execute("INSERT INTO pomeshcheniya (nomer_pomeshcheniya, id_podrazdeleniya, vmestimost) VALUES (%s, %s, 10) RETURNING id_pomeshcheniya", (pomeshchenie, podrazdelenie_id))
                        pomeshchenie_id = self.connect.cur.fetchone()[0]

                self.connect.cur.execute("INSERT INTO sotrudniki (fio, id_podrazdeleniya, id_dolzhnosti, id_pol, id_pomeshcheniya) VALUES (%s, %s, %s, 1, %s)", (fio, podrazdelenie_id, dolzhnost_id, pomeshchenie_id))

            elif self.current_index == 3:
                name = get_value(0)
                kod = get_value(1)

                if not name:
                    QMessageBox.warning(self, "Ошибка", "Заполните название подразделения")
                    return

                if not re.fullmatch(r'[А-Яа-яЁёA-Za-z0-9 №.,()-]+', name):
                    QMessageBox.warning(self, "Ошибка", "Некорректное название подразделения")
                    return

                if kod and not re.fullmatch(r'[А-Яа-яЁёA-Za-z0-9-]+', kod):
                    QMessageBox.warning(self, "Ошибка", "Некорректный код подразделения")
                    return

                self.connect.cur.execute("INSERT INTO podrazdeleniya(nazvanie_podrazdeleniya, kod_podrazdeleniya) VALUES (%s, %s)", (name, kod or None))

            elif self.current_index == 4:
                nomer = get_value(0)
                podrazdelenie = get_value(1)
                vmestimost = get_value(2)

                if not nomer or not podrazdelenie or not vmestimost:
                    QMessageBox.warning(self, "Ошибка", "Заполните все поля помещения")
                    return

                if not vmestimost.isdigit() or int(vmestimost) <= 0:
                    QMessageBox.warning(self, "Ошибка", "Вместимость должна быть положительным числом")
                    return

                if not re.fullmatch(r'[А-Яа-яЁёA-Za-z0-9/-]+', nomer):
                    QMessageBox.warning(self, "Ошибка", "Некорректный номер помещения")
                    return

                self.connect.cur.execute("SELECT id_podrazdeleniya FROM podrazdeleniya WHERE nazvanie_podrazdeleniya = %s", (podrazdelenie,))
                result = self.connect.cur.fetchone()

                if result:
                    podrazdelenie_id = result[0]
                else:
                    self.connect.cur.execute("INSERT INTO podrazdeleniya (nazvanie_podrazdeleniya) VALUES (%s) RETURNING id_podrazdeleniya", (podrazdelenie,))
                    podrazdelenie_id = self.connect.cur.fetchone()[0]

                self.connect.cur.execute("INSERT INTO pomeshcheniya (nomer_pomeshcheniya, id_podrazdeleniya, vmestimost) VALUES (%s, %s, %s)", (nomer, podrazdelenie_id, int(vmestimost)))

            elif self.current_index == 2:
                fio = get_value(0)
                staraya = get_value(1)
                novaya = get_value(2)
                data = get_value(3)

                if not fio or not novaya or not data:
                    QMessageBox.warning(self, "Ошибка", "Заполните ФИО, новую должность и дату")
                    return

                try:
                    datetime.strptime(data, "%d.%m.%Y")
                except ValueError:
                    QMessageBox.warning(self, "Ошибка", "Введите корректную дату")
                    return

                self.connect.cur.execute(
                    "SELECT id_sotrudnika FROM sotrudniki WHERE fio = %s",
                    (fio,)
                )
                result = self.connect.cur.fetchone()

                if not result:
                    QMessageBox.warning(self, "Ошибка", "Такого сотрудника нет в базе")
                    return

                self.connect.cur.execute("""
                    INSERT INTO istoriya_dolzhnostey
                    (id_sotrudnika, staraya_dolzhnost, novaya_dolzhnost, data_smeny)
                    VALUES (%s, %s, %s, TO_DATE(%s, 'DD.MM.YYYY'))
                """, (result[0], None if staraya == "—" or not staraya else staraya,
                      novaya, data))

            elif self.current_index == 5:
                fio = get_value(0)
                obekt = get_value(1)
                tema = get_value(2)
                data = get_value(3)

                if not fio or not obekt or not tema or not data:
                    QMessageBox.warning(self, "Ошибка", "Заполните все поля истории перемещений")
                    return

                try:
                    datetime.strptime(data, "%d.%m.%Y")
                except ValueError:
                    QMessageBox.warning(self, "Ошибка", "Введите корректную дату")
                    return

                self.connect.cur.execute(
                    "SELECT id_sotrudnika FROM sotrudniki WHERE fio = %s",
                    (fio,)
                )
                sotrudnik = self.connect.cur.fetchone()

                if not sotrudnik:
                    QMessageBox.warning(self, "Ошибка", "Такого сотрудника нет в базе")
                    return

                self.connect.cur.execute(
                    "SELECT id_temy FROM temy WHERE nazvanie = %s",
                    (tema,)
                )
                tema_id = self.connect.cur.fetchone()

                if not tema_id:
                    QMessageBox.warning(self, "Ошибка", "Такой темы нет в базе")
                    return

                self.connect.cur.execute("""
                    INSERT INTO istoriya_peremeshcheniya
                    (id_sotrudnika, nazvanie_obekta, id_temy, data_peremeshcheniya)
                    VALUES (%s, %s, %s, TO_DATE(%s, 'DD.MM.YYYY'))
                """, (sotrudnik[0], obekt, tema_id[0], data))

            elif self.current_index == 7:
                nazvanie = get_value(0)
                adres = get_value(1)
                telefon = get_value(2)
                email = get_value(3)

                if not nazvanie:
                    QMessageBox.warning(self, "Ошибка", "Заполните название заказчика")
                    return

                self.connect.cur.execute("""
                    INSERT INTO zakazchiki (nazvanie, adres, telefon, email)
                    VALUES (%s, %s, %s, %s)
                """, (
                    nazvanie,
                    None if adres == "—" or not adres else adres,
                    None if telefon == "—" or not telefon else telefon,
                    None if email == "—" or not email else email
                ))
            else:
                QMessageBox.information(self, "Информация", "Добавление для этой таблицы не предусмотрено")
                return

            self.connect.con.commit()
            self.obnovit_tablicu()
            QMessageBox.information(self, "Успех", "Запись успешно добавлена")

        except Exception as e:
            self.connect.con.rollback()
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить запись:\n{e}")

    def izmenit(self):
        table = self.ui.tableWidget
        row = table.currentRow()

        if row < 0 or row == table.rowCount() - 1:
            QMessageBox.warning(self, "Ошибка", "Выберите существующую запись")
            return

        first_item = table.item(row, 0)
        record_id = first_item.data(Qt.UserRole) if first_item else None

        if record_id is None:
            QMessageBox.warning(self, "Ошибка", "Не удалось определить ID записи")
            return

        headers = [
            table.horizontalHeaderItem(i).text()
            for i in range(table.columnCount())
        ]

        values = [
            table.item(row, i).text() if table.item(row, i) else ""
            for i in range(table.columnCount())
        ]

        if self.current_index == 7:
            choices = [f"Роль: {values[1]}"]
        else:
            choices = [f"{headers[i]}: {values[i]}" for i in range(len(headers))]

        field, ok = QInputDialog.getItem(
            self, "Изменение записи", "Выберите поле:",
            choices, 0, False
        )

        if not ok:
            return

        index = 1 if self.current_index == 7 else choices.index(field)

        new_value, ok = QInputDialog.getText(
            self, "Изменение записи",
            f"Введите новое значение для поля «{headers[index]}»:",
            text=values[index]
        )

        if not ok:
            return

        new_value = new_value.strip()

        if not new_value and not (self.current_index == 6 and headers[index] in ("Адрес", "Телефон", "Email")):
            QMessageBox.warning(self, "Ошибка", "Поле не может быть пустым")
            return

        if headers[index] == "ФИО":
            if not re.fullmatch(r'[А-Яа-яЁёA-Za-z -]+', new_value):
                QMessageBox.warning(self, "Ошибка", "ФИО должно содержать только буквы")
                return

        if headers[index] in ("Подразделение", "Должность"):
            if not re.fullmatch(r'[А-Яа-яЁёA-Za-z0-9 №.,()-]+', new_value):
                QMessageBox.warning(self, "Ошибка", "Некорректное название")
                return
        if headers[index] == "Помещение" and new_value != "—":
            if not re.fullmatch(r'[А-Яа-яЁёA-Za-z0-9/-]+', new_value):
                QMessageBox.warning(self, "Ошибка", "Некорректный номер помещения")
                return

        try:
            if self.current_index == 1:
                roles = [
                    "Администратор",
                    "Кадровый сотрудник",
                    "Руководитель подразделения",
                    "Обычный сотрудник"
                ]

                new_role, ok = QInputDialog.getItem(
                    self, "Изменение роли", "Выберите новую роль:",
                    roles, roles.index(values[1]) if values[1] in roles else 0, False
                )

                if not ok:
                    return

                self.connect.cur.execute(
                    "UPDATE users SET rol = %s WHERE login = %s",
                    (new_role, record_id)
                )

            elif self.current_index == 0:
                if headers[index] == "ФИО":
                    self.connect.cur.execute("UPDATE sotrudniki SET fio = %s WHERE id_sotrudnika = %s", (new_value, record_id))

                elif headers[index] == "Должность":
                    self.connect.cur.execute("SELECT id_dolzhnosti FROM dolzhnosti WHERE nazvanie_dolzhnosti = %s", (new_value,))
                    result = self.connect.cur.fetchone()

                    if not result:
                        QMessageBox.warning(self, "Ошибка", "Такой должности нет в базе")
                        return

                    self.connect.cur.execute("UPDATE sotrudniki SET id_dolzhnosti = %s WHERE id_sotrudnika = %s", (result[0], record_id))

                elif headers[index] == "Подразделение":
                    self.connect.cur.execute("SELECT id_podrazdeleniya FROM podrazdeleniya WHERE nazvanie_podrazdeleniya = %s", (new_value,))
                    result = self.connect.cur.fetchone()

                    if not result:
                        QMessageBox.warning(self, "Ошибка", "Такого подразделения нет в базе")
                        return

                    self.connect.cur.execute("UPDATE sotrudniki SET id_podrazdeleniya = %s WHERE id_sotrudnika = %s", (result[0], record_id))

                elif headers[index] == "Помещение":
                    if new_value == "—":
                        self.connect.cur.execute("UPDATE sotrudniki SET id_pomeshcheniya = NULL WHERE id_sotrudnika = %s", (record_id,))
                    else:
                        self.connect.cur.execute("SELECT id_podrazdeleniya FROM sotrudniki WHERE id_sotrudnika = %s", (record_id,))

                        podrazdelenie = self.connect.cur.fetchone()

                        if not podrazdelenie:
                            QMessageBox.warning(self, "Ошибка", "Не удалось определить подразделение сотрудника")
                            return

                        self.connect.cur.execute("SELECT id_pomeshcheniya FROM pomeshcheniya WHERE nomer_pomeshcheniya = %s AND id_podrazdeleniya = %s", (new_value, podrazdelenie[0]))
                        result = self.connect.cur.fetchone()

                        if not result:
                            QMessageBox.warning(self, "Ошибка", "В выбранном подразделении нет помещения с таким номером")
                            return

                        self.connect.cur.execute("UPDATE sotrudniki SET id_pomeshcheniya = %s WHERE id_sotrudnika = %s", (result[0], record_id))

            elif self.current_index == 3:
                if headers[index] == "Подразделение":
                    self.connect.cur.execute("UPDATE podrazdeleniya SET nazvanie_podrazdeleniya = %s WHERE id_podrazdeleniya = %s", (new_value, record_id))

                elif headers[index] == "Код":
                    if not re.fullmatch(r'[А-Яа-яЁёA-Za-z0-9-]+', new_value):
                        QMessageBox.warning(self, "Ошибка", "Некорректный код подразделения")
                        return

                    self.connect.cur.execute("UPDATE podrazdeleniya SET kod_podrazdeleniya = %s WHERE id_podrazdeleniya = %s", (new_value, record_id))

            elif self.current_index == 4:
                if headers[index] == "Помещение":
                    self.connect.cur.execute("UPDATE pomeshcheniya SET nomer_pomeshcheniya = %s WHERE id_pomeshcheniya = %s", (new_value, record_id))

                elif headers[index] == "Подразделение":
                    self.connect.cur.execute("SELECT id_podrazdeleniya FROM podrazdeleniya WHERE nazvanie_podrazdeleniya = %s", (new_value,))
                    result = self.connect.cur.fetchone()

                    if not result:
                        QMessageBox.warning(self, "Ошибка", "Такого подразделения нет в базе")
                        return

                    self.connect.cur.execute("UPDATE pomeshcheniya SET id_podrazdeleniya = %s WHERE id_pomeshcheniya = %s", (result[0], record_id))

                elif headers[index] == "Вместимость":
                    if not new_value.isdigit() or int(new_value) <= 0:
                        QMessageBox.warning(self, "Ошибка", "Вместимость должна быть положительным числом")
                        return

                    self.connect.cur.execute("UPDATE pomeshcheniya SET vmestimost = %s WHERE id_pomeshcheniya = %s", (int(new_value), record_id))

            elif self.current_index == 2:
                if headers[index] == "ФИО":
                    self.connect.cur.execute("SELECT id_sotrudnika FROM sotrudniki WHERE fio = %s", (new_value,))
                    result = self.connect.cur.fetchone()

                    if not result:
                        QMessageBox.warning(self, "Ошибка", "Такого сотрудника нет в базе")
                        return

                    self.connect.cur.execute("UPDATE istoriya_dolzhnostey SET id_sotrudnika = %s WHERE id_zapisi = %s", (result[0], record_id))

                elif headers[index] == "Старая должность":
                    self.connect.cur.execute("UPDATE istoriya_dolzhnostey SET staraya_dolzhnost = %s WHERE id_zapisi = %s", (None if new_value == "—" or not new_value else new_value, record_id))

                elif headers[index] == "Новая должность":
                    self.connect.cur.execute("UPDATE istoriya_dolzhnostey SET novaya_dolzhnost = %s WHERE id_zapisi = %s", (new_value, record_id))

                elif headers[index] == "Дата смены":
                    try:
                        datetime.strptime(new_value, "%d.%m.%Y")
                    except ValueError:
                        QMessageBox.warning(self, "Ошибка", "Введите корректную дату")
                        return

                    self.connect.cur.execute("UPDATE istoriya_dolzhnostey SET data_smeny = TO_DATE(%s, 'DD.MM.YYYY') WHERE id_zapisi = %s", (new_value, record_id))

            elif self.current_index == 5:
                if headers[index] == "ФИО":
                    self.connect.cur.execute("SELECT id_sotrudnika FROM sotrudniki WHERE fio = %s", (new_value,))
                    result = self.connect.cur.fetchone()

                    if not result:
                        QMessageBox.warning(self, "Ошибка", "Такого сотрудника нет в базе")
                        return

                    self.connect.cur.execute("UPDATE istoriya_peremeshcheniya SET id_sotrudnika = %s WHERE id_peremeshcheniya = %s ", (result[0], record_id))

                elif headers[index] == "Объект":
                    self.connect.cur.execute("UPDATE istoriya_peremeshcheniya SET nazvanie_obekta = %s WHERE id_peremeshcheniya = %s", (new_value, record_id))

                elif headers[index] == "Тема":
                    self.connect.cur.execute("SELECT id_temy FROM temy WHERE nazvanie = %s", (new_value,))
                    result = self.connect.cur.fetchone()

                    if not result:
                        QMessageBox.warning(self, "Ошибка", "Такой темы нет в базе")
                        return

                    self.connect.cur.execute("UPDATE istoriya_peremeshcheniya SET id_temy = %s WHERE id_peremeshcheniya = %s", (result[0], record_id))

                elif headers[index] == "Дата перемещения":
                    try:
                        datetime.strptime(new_value, "%d.%m.%Y")
                    except ValueError:
                        QMessageBox.warning(self, "Ошибка", "Введите корректную дату")
                        return

                    self.connect.cur.execute("UPDATE istoriya_peremeshcheniya SET data_peremeshcheniya = TO_DATE(%s, 'DD.MM.YYYY') WHERE id_peremeshcheniya = %s", (new_value, record_id))

            elif self.current_index == 7:
                if headers[index] == "Заказчик":
                    self.connect.cur.execute("UPDATE zakazchiki SET nazvanie = %s WHERE id_zakazchika = %s ", (new_value, record_id))
                elif headers[index] == "Адрес": self.connect.cur.execute("UPDATE zakazchiki SET adres = %s WHERE id_zakazchika = %s", (None if new_value == "—" or not new_value else new_value, record_id))
                elif headers[index] == "Телефон": self.connect.cur.execute("UPDATE zakazchiki SET telefon = %s WHERE id_zakazchika = %s", (None if new_value == "—" or not new_value else new_value, record_id))
                elif headers[index] == "Email": self.connect.cur.execute("UPDATE zakazchiki SET email = %s WHERE id_zakazchika = %s", (None if new_value == "—" or not new_value else new_value, record_id))

            self.connect.con.commit()
            self.obnovit_tablicu()
            QMessageBox.information(self, "Успех", "Запись успешно изменена")

        except Exception as e:
            self.connect.con.rollback()
            QMessageBox.critical(self, "Ошибка", f"Не удалось изменить запись:\n{e}")

    def obnovit_tablicu(self):
        search_text = self.ui.lineEdit.text().strip()

        if self.current_index == 0:
            self.pokazat_sotrudniki(search_text)
        elif self.current_index == 1:
            self.pokazat_polzovateli(search_text)
        elif self.current_index == 2:
            self.pokazat_istoriyu(search_text)
        elif self.current_index == 3:
            self.pokazat_podrazdeleniya(search_text)
        elif self.current_index == 4:
            self.pokazat_pomeshcheniya(search_text)
        elif self.current_index == 5:
            self.pokazat_peremeshcheniya(search_text)
        elif self.current_index == 6:
            self.pokazat_proekty(search_text)
        elif self.current_index == 7:
            self.pokazat_zakazchiki(search_text)

    def eventFilter(self, obj, event):
        if obj == self.ui.tableWidget and event.type() == QEvent.KeyPress:
            if event.key() in (Qt.Key_Return, Qt.Key_Enter):
                row = self.ui.tableWidget.currentRow()

                if row == self.ui.tableWidget.rowCount() - 1:
                    self.dobavit()
                    return True

        return super().eventFilter(obj, event)

    def exit(self):
        self.hide()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = Widget2()
    widget.show()
    sys.exit(app.exec())