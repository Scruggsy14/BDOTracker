from PyQt6.QtWidgets import QMainWindow, QApplication, QMessageBox, QTableView, QHeaderView
from PyQt6.QtCore import Qt, QAbstractTableModel, QVariant
from gui import *
import csv


class TableModel(QtCore.QAbstractTableModel):
    """
    A class for writing data to a PyQt6 table.
    :param QtCore.QAbstractTableModel: QAbstractTableModel from PyQt6
    :var _data: variable containing table data
    """
    def __init__(self, data) -> None:
        """
        Method to set up the TableModel class
        :param data: data input from csv file as a 2D list
        """
        super().__init__()
        self._data = data

    def data(self, index, role) -> None | str | int:
        """
        Method for iterating over data and displaying it onto a table
        :param index: index parameter from QtCore
        :param role: role parameter from QtCore
        :return: None | str | int
        """
        if role == Qt.ItemDataRole.DisplayRole:
            value = self._data[index.row()][index.column()]

            try:
                value: int = int(value)
                if isinstance(value, int):
                    return f'{value:,}'
            except IndexError:
                return 'N/A'
            except ValueError:
                return value

    def rowCount(self, index) -> int:
        """
        Method for counting and returning rows
        :param index: index parameter from QtCore
        :return: int
        """
        return len(self._data)

    def columnCount(self, index) -> int:
        """
        Method for counting and returning columns
        :param index: index parameter from QtCore
        :return: int
        """
        return len(self._data[0])

class Tracker(QMainWindow, Ui_MainWindow):
    """
    A class for a tracker object that controls the logic inside the GUI and writes user entries to a CSV file.
    :param QMainWindow: QMainWindow class from PyQt6
    :param Ui_MainWindow: Class from gui.py containing the GUI elements
    :var DARKSEEKER: List containing name and loot/treasure values of the Darkseeker area
    :var YZRAHID: List containing name and loot/treasure values of the Yzrahid area
    :var TUNGRAD: List containing name and loot/treasure values of the Tungrad area
    :var DEAD_CITY: List containing name and loot/treasure values of the Dead City area
    """

    # Defines monster zones [location, loot_value, treasure_value]
    DARKSEEKER = ['Darkseeker\'s Retreat', 45570, 360000000]
    YZRAHID = ['Yzrahid Highlands', 25190, 43200000]
    TUNGRAD = ['Tungrad Ruins', 35100, 30000000]
    DEAD_CITY = ['City of the Dead', 32900, 70750000]

    def __init__(self) -> None:
        """
        Method that allows GUI to be accessed in this class as well as assigning class methods to button clicks.
        :return: None
        """
        super().__init__()
        self.setupUi(self)
        self.table = QtWidgets.QTableView()

        self.entry_button.clicked.connect(lambda: self.new_entry())
        self.view_button.clicked.connect(lambda: self.view_data())
        self.cancel_button1.clicked.connect(lambda : self.cancel())
        self.cancel_button2.clicked.connect(lambda : self.cancel())
        self.submit_button.clicked.connect(lambda : self.submit_entry())

    def new_entry(self) -> None:
        """
        Method to set the GUI page to 1 - page for entering data for csv file.
        :return: None
        """
        self.stackedWidget.setCurrentIndex(1)

    def view_data(self) -> None:
        """
        Method to set the GUI to page 2 - page for viewing csv data then view table data.
        :return: None
        """
        self.stackedWidget.setCurrentIndex(2)

        data = []
        with open('logs.csv', 'r') as csvfile:
            reader = csv.reader(csvfile)
            for row in reader:
                data.append(row)

        self.model = TableModel(data)
        self.table.setModel(self.model)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)


        self.setCentralWidget(self.table)

    def get_total(self, location: list[int], loot: int, stones: int, treasure: int) -> int:
        """
        Method for calculating the total money made in one session
        :param location: Loot value from a list for a given location
        :param loot: Amount of loot collected in one session
        :param stones: Amount of black stones collected in one session
        :param treasure: Amount of treasure collected in one session
        :return: int
        """
        return (loot * location[1]) + (stones * 300000) + (treasure * location[2])

    def cancel(self) -> None:
        """
        Method for returning to the 'home' page of the GUI, canceling any operation and clearing input fields.
        :return: None
        """
        self.stackedWidget.setCurrentIndex(0)

        #Clears input fields
        self.lineEdit.clear()
        self.lineEdit_2.clear()
        self.lineEdit_3.clear()
        self.loot_error_label.setText('Please enter only numbers into the field.')
        self.stone_error_label.setText('Please enter only numbers into the field.')
        self.treasure_error_label.setText('Please enter only numbers into the field.')
        if self.zone_buttons.checkedButton() is not None:
            self.zone_buttons.setExclusive(False)
            self.zone_buttons.checkedButton().setChecked(False)
            self.zone_buttons.setExclusive(True)

    def submit_entry(self) -> None:
        """
        Method handling data validation and entry, then writes data to a CSV file. Also handles displaying error messages where necessary.
        :var valid_entries: Boolean representing whether the overall data entry is valid or not
        :var total_loot: Total loot value grabbed from user input
        :var total_stones: Total stone value grabbed from user input
        :var total_treasure: Total treasure value grabbed from user input
        :return: None
        """
        if self.darkseeker_button.isChecked():
            location = self.DARKSEEKER
        elif self.yzrahid_button.isChecked():
            location = self.YZRAHID
        elif self.tungrad_button.isChecked():
            location = self.TUNGRAD
        elif self.dead_button.isChecked():
            location = self.DEAD_CITY
        else: location = self.DARKSEEKER

        valid_entries: bool = False
        total_loot: str = self.lineEdit.text()
        total_stones: str = self.lineEdit_2.text()
        total_treasure: str = self.lineEdit_3.text()

        #If one of the radio buttons is checked, validates keyboard entries
        if self.zone_buttons.checkedButton():
            try:
                total_loot: int = int(total_loot)
                valid_loot = False if total_loot < 0 else True
            except ValueError:
                valid_loot = False
            if not valid_loot:
                self.loot_error_label.setText('Enter a valid number.')
            else: self.loot_error_label.setText('')

            try:
                total_stones: int = int(total_stones)
                valid_stones = False if total_stones < 0 else True
            except ValueError:
                valid_stones = False
            if not valid_stones:
                self.stone_error_label.setText('Enter a valid number.')
            else: self.stone_error_label.setText('')

            try:
                total_treasure: int = int(total_treasure)
                valid_treasure = False if total_treasure < 0 else True
            except ValueError:
                valid_treasure = False
            if not valid_treasure:
                self.treasure_error_label.setText('Enter a valid number.')
            else: self.treasure_error_label.setText('')

            #Final check for validating all entries
            if valid_loot and valid_stones and valid_treasure:
                valid_entries = True

        if valid_entries:
            total_money: int = self.get_total(location, total_loot, total_stones, total_treasure)

            #Clears input fields and labels
            self.lineEdit.clear()
            self.lineEdit_2.clear()
            self.lineEdit_3.clear()
            self.loot_error_label.setText('Enter only numbers into the field.')
            self.stone_error_label.setText('Enter only numbers into the field.')
            self.treasure_error_label.setText('Enter only numbers into the field.')
            if self.zone_buttons.checkedButton() is not None:
                self.zone_buttons.setExclusive(False)
                self.zone_buttons.checkedButton().setChecked(False)
                self.zone_buttons.setExclusive(True)

            #Writes data to logs.csv
            with open('logs.csv', 'a', newline='') as csvfile:
                content = csv.writer(csvfile)
                log = [location[0], total_loot, total_stones, total_treasure, total_money]
                content.writerow(log)

            #Shows alert box once process is finished
            QMessageBox.information(self, 'Info', 'Successful entry!')