from logic import *


def main():
    application = QApplication([])
    window = Tracker()
    window.show()
    application.exec()

if __name__ == '__main__':
    main()