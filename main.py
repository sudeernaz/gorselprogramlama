import sys
import time
import os
from PyQt5.QtWidgets import QApplication, QSplashScreen, QLabel, QDesktopWidget, QProgressBar, QWidget
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap, QPainter, QLinearGradient, QColor, QBrush
from login import GirisKayitEkrani
from ui_design import AnaPencere
import database

class SteamSplash(QWidget):
    def __init__(self, genislik=820, yukseklik=420):
        super().__init__()
        self.gw = genislik
        self.gh = yukseklik
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setFixedSize(genislik, yukseklik)
        ekran = QDesktopWidget().availableGeometry()
        self.move((ekran.width()-genislik)//2, (ekran.height()-yukseklik)//2)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self._setup()

    def _setup(self):
        # Arka plan resmi varsa göster
        resim_yolu = "arka_plan.jpg"
        self.bg_pixmap = None
        if os.path.exists(resim_yolu):
            self.bg_pixmap = QPixmap(resim_yolu).scaled(
                self.gw, self.gh, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)

        # Logo
        self.lbl_logo = QLabel("GAMEDOCK", self)
        self.lbl_logo.setGeometry(self.gw//2 - 50, 120, 340, 70)
        self.lbl_logo.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.lbl_logo.setFont(QFont("Georgia", 32, QFont.Bold))
        self.lbl_logo.setStyleSheet("color: #c6d4df; background: transparent; letter-spacing: 8px;")

        self.lbl_sub = QLabel("GAME LIBRARY MANAGER", self)
        self.lbl_sub.setGeometry(self.gw//2 - 50, 195, 340, 26)
        self.lbl_sub.setAlignment(Qt.AlignLeft)
        self.lbl_sub.setFont(QFont("Segoe UI", 11))
        self.lbl_sub.setStyleSheet("color: #66c0f4; background: transparent; letter-spacing: 3px;")

        # Progress bar
        self.progress = QProgressBar(self)
        self.progress.setGeometry(self.gw//2 - 50, self.gh - 60, 340, 5)
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet("""
            QProgressBar { background: #1e2838; border: none; border-radius: 2px; }
            QProgressBar::chunk {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #1a9fff, stop:1 #66c0f4);
                border-radius: 2px;
            }
        """)

        # Durum metni
        self.lbl_durum = QLabel("", self)
        self.lbl_durum.setGeometry(self.gw//2 - 50, self.gh - 85, 340, 20)
        self.lbl_durum.setAlignment(Qt.AlignLeft)
        self.lbl_durum.setFont(QFont("Segoe UI", 9))
        self.lbl_durum.setStyleSheet("color: #7591a7; background: transparent; letter-spacing: 1px;")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        if self.bg_pixmap:
            painter.drawPixmap(0, 0, self.bg_pixmap)
            # Sağ taraf için koyu overlay
            grad = QLinearGradient(self.gw * 0.35, 0, self.gw, 0)
            grad.setColorAt(0, QColor(23, 26, 33, 0))
            grad.setColorAt(0.3, QColor(23, 26, 33, 180))
            grad.setColorAt(1, QColor(23, 26, 33, 240))
            painter.fillRect(0, 0, self.gw, self.gh, QBrush(grad))
            # Alt koyu band
            grad2 = QLinearGradient(0, self.gh - 100, 0, self.gh)
            grad2.setColorAt(0, QColor(23, 26, 33, 0))
            grad2.setColorAt(1, QColor(23, 26, 33, 220))
            painter.fillRect(0, self.gh - 100, self.gw, 100, QBrush(grad2))
        else:
            grad = QLinearGradient(0, 0, self.gw, self.gh)
            grad.setColorAt(0, QColor("#1b2838"))
            grad.setColorAt(1, QColor("#0e1620"))
            painter.fillRect(self.rect(), QBrush(grad))

def main():
    database.veritabanini_kur()
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    splash = SteamSplash()
    splash.show()

    mesajlar = [
        (0,  40,  "KÜTÜPHANE YÜKLENİYOR..."),
        (40, 70,  "VERİTABANI HAZIRLANIYOR..."),
        (70, 90,  "KULLANICI PROFİLİ YÜKLENİYOR..."),
        (90, 100, "BAŞLATILIYOR..."),
    ]

    for baslangic, bitis, metin in mesajlar:
        for i in range(baslangic, bitis + 1):
            splash.progress.setValue(i)
            splash.lbl_durum.setText(f"{metin}  {i}%")
            app.processEvents()
            time.sleep(0.025)

    giris = GirisKayitEkrani(AnaPencere)
    giris.show()
    splash.close()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()