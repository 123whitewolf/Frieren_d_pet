import sys
from PyQt5.QtWidgets import QApplication
from pet import SimpleDesktopPet as DesktopPet

def main():
    app = QApplication(sys.argv)
    pet = DesktopPet()
    sys.exit(app.exec_())
if __name__ == "__main__":
    main()
