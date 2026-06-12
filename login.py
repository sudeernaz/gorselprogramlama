from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                              QPushButton, QMessageBox, QStackedWidget, QDesktopWidget, QFrame)
from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty, QRect
from PyQt5.QtGui import QPalette, QFont, QColor, QPainter, QPainterPath, QLinearGradient, QBrush
import database

STEAM_DARK = "#1b2838"
STEAM_MID  = "#2a475e"
STEAM_BLUE = "#1a9fff"
STEAM_BLUE_DARK = "#1677c5"
STEAM_LIGHT = "#c6d4df"
STEAM_TEXT  = "#acb2b8"
STEAM_BG    = "#171a21"
STEAM_INPUT_BG = "#316282"
STEAM_INPUT_BG2 = "#1e3a4f"

STYLE = f"""
    QWidget {{
        background: transparent;
        font-family: 'Motiva Sans', 'Segoe UI', Arial, sans-serif;
    }}
    QLabel {{
        color: {STEAM_LIGHT};
        font-size: 13px;
        background: transparent;
    }}
    QLabel#title {{
        color: white;
        font-size: 28px;
        font-weight: bold;
        letter-spacing: 3px;
    }}
    QLabel#subtitle {{
        color: {STEAM_TEXT};
        font-size: 12px;
    }}
    QLabel#field_label {{
        color: {STEAM_TEXT};
        font-size: 11px;
        letter-spacing: 1px;
        text-transform: uppercase;
    }}
    QLineEdit {{
        background-color: {STEAM_INPUT_BG2};
        border: 1px solid {STEAM_MID};
        border-radius: 3px;
        padding: 10px 14px;
        font-size: 14px;
        color: white;
        selection-background-color: {STEAM_BLUE};
    }}
    QLineEdit:focus {{
        border: 1px solid {STEAM_BLUE};
        background-color: #1e3a52;
    }}
    QLineEdit::placeholder {{
        color: #5a7a8a;
    }}
    QPushButton#btn_primary {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 #47bfff, stop:0.5 {STEAM_BLUE}, stop:1 {STEAM_BLUE_DARK});
        color: white;
        font-size: 14px;
        font-weight: bold;
        padding: 12px;
        border-radius: 3px;
        border: none;
        letter-spacing: 0.5px;
    }}
    QPushButton#btn_primary:hover {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 #67cfff, stop:0.5 #2aafff, stop:1 #1e87d5);
    }}
    QPushButton#btn_primary:pressed {{
        background: {STEAM_BLUE_DARK};
        padding-top: 13px;
        padding-bottom: 11px;
    }}
    QPushButton#btn_link {{
        background: transparent;
        color: {STEAM_BLUE};
        font-size: 12px;
        border: none;
        padding: 4px;
        text-align: left;
    }}
    QPushButton#btn_link:hover {{
        color: #47bfff;
        text-decoration: underline;
    }}
    QPushButton#btn_tab {{
        background: transparent;
        color: {STEAM_TEXT};
        font-size: 13px;
        font-weight: bold;
        border: none;
        border-bottom: 2px solid transparent;
        padding: 10px 20px;
        border-radius: 0;
    }}
    QPushButton#btn_tab:hover {{
        color: {STEAM_LIGHT};
        background: rgba(255,255,255,0.05);
    }}
    QPushButton#btn_tab_active {{
        background: transparent;
        color: white;
        font-size: 13px;
        font-weight: bold;
        border: none;
        border-bottom: 2px solid {STEAM_BLUE};
        padding: 10px 20px;
        border-radius: 0;
    }}
    QFrame#divider {{
        background-color: #2a3f52;
        max-height: 1px;
        border: none;
    }}
"""

class SteamCard(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width(), self.height(), 4, 4)
        painter.fillPath(path, QColor("#1e3a52"))
        pen_color = QColor("#2a5577")
        painter.setPen(pen_color)
        painter.drawPath(path)

class GirisKayitEkrani(QWidget):
    def __init__(self, ana_pencere_sinifi):
        super().__init__()
        self.ana_pencere_sinifi = ana_pencere_sinifi
        self.aktif_sekme = "giris"
        self.init_ui()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        grad = QLinearGradient(0, 0, 0, self.height())
        grad.setColorAt(0, QColor("#1b2838"))
        grad.setColorAt(0.5, QColor("#141d26"))
        grad.setColorAt(1, QColor("#0e1620"))
        painter.fillRect(self.rect(), QBrush(grad))

    def init_ui(self):
        self.setWindowTitle("GameDock")
        self.setFixedSize(480, 580)
        ekran = QDesktopWidget().availableGeometry()
        self.move((ekran.width()-480)//2, (ekran.height()-580)//2)
        self.setStyleSheet(STYLE)

        ana = QVBoxLayout(self)
        ana.setContentsMargins(0, 0, 0, 0)
        ana.setSpacing(0)

        # --- ÜST LOGO BÖLÜMÜ ---
        header = QWidget()
        header.setFixedHeight(130)
        h_layout = QVBoxLayout(header)
        h_layout.setAlignment(Qt.AlignCenter)
        h_layout.setSpacing(6)

        logo = QLabel("GAMEDOCK")
        logo.setObjectName("title")
        logo.setAlignment(Qt.AlignCenter)
        h_layout.addWidget(logo)

        tagline = QLabel("GAME LIBRARY MANAGER")
        tagline.setObjectName("subtitle")
        tagline.setAlignment(Qt.AlignCenter)
        h_layout.addWidget(tagline)
        ana.addWidget(header)

        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        divider.setStyleSheet("background: #2a3f52;")
        ana.addWidget(divider)

        # --- SEKME BUTONLARI ---
        tab_bar = QWidget()
        tab_bar.setFixedHeight(46)
        tab_bar.setStyleSheet("background: #162231;")
        tab_layout = QHBoxLayout(tab_bar)
        tab_layout.setContentsMargins(0, 0, 0, 0)
        tab_layout.setSpacing(0)

        self.btn_giris_tab = QPushButton("GİRİŞ YAP")
        self.btn_giris_tab.setObjectName("btn_tab_active")
        self.btn_giris_tab.clicked.connect(lambda: self.sekme_degistir("giris"))

        self.btn_kayit_tab = QPushButton("KAYIT OL")
        self.btn_kayit_tab.setObjectName("btn_tab")
        self.btn_kayit_tab.clicked.connect(lambda: self.sekme_degistir("kayit"))

        tab_layout.addWidget(self.btn_giris_tab)
        tab_layout.addWidget(self.btn_kayit_tab)
        ana.addWidget(tab_bar)

        # --- İÇERİK (StackedWidget) ---
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background: transparent;")
        self.stack.addWidget(self._giris_sayfasi())
        self.stack.addWidget(self._kayit_sayfasi())
        ana.addWidget(self.stack, 1)

        # --- ALT BİLGİ ---
        footer = QLabel("© 2025 GameDock • Görsel Programlama Projesi")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet(f"color: #4a6a7a; font-size: 11px; padding: 12px; background: transparent;")
        ana.addWidget(footer)

    def sekme_degistir(self, sekme):
        self.aktif_sekme = sekme
        if sekme == "giris":
            self.btn_giris_tab.setObjectName("btn_tab_active")
            self.btn_kayit_tab.setObjectName("btn_tab")
            self.stack.setCurrentIndex(0)
        else:
            self.btn_giris_tab.setObjectName("btn_tab")
            self.btn_kayit_tab.setObjectName("btn_tab_active")
            self.stack.setCurrentIndex(1)
        self.btn_giris_tab.setStyle(self.btn_giris_tab.style())
        self.btn_kayit_tab.setStyle(self.btn_kayit_tab.style())

    def _form_field(self, label_text, placeholder, password=False):
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        lbl = QLabel(label_text)
        lbl.setObjectName("field_label")
        layout.addWidget(lbl)
        inp = QLineEdit()
        inp.setPlaceholderText(placeholder)
        inp.setFixedHeight(42)
        if password:
            inp.setEchoMode(QLineEdit.Password)
        layout.addWidget(inp)
        return container, inp

    def _giris_sayfasi(self):
        page = QWidget()
        page.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(50, 35, 50, 30)
        layout.setSpacing(16)

        user_box, self.inp_login_user = self._form_field("KULLANICI ADI", "Kullanıcı adı veya e-posta")
        pass_box, self.inp_login_pass = self._form_field("ŞİFRE", "Şifre", password=True)
        self.inp_login_pass.returnPressed.connect(self.sisteme_giris_yap)

        layout.addWidget(user_box)
        layout.addWidget(pass_box)
        layout.addSpacing(8)

        btn = QPushButton("  GİRİŞ YAP  →")
        btn.setObjectName("btn_primary")
        btn.setFixedHeight(44)
        btn.clicked.connect(self.sisteme_giris_yap)
        layout.addWidget(btn)

        alt = QHBoxLayout()
        alt.setAlignment(Qt.AlignCenter)
        hint = QLabel("Hesabın yok mu?")
        hint.setStyleSheet(f"color: {STEAM_TEXT}; font-size: 12px; background: transparent;")
        kayit_link = QPushButton("Kayıt ol")
        kayit_link.setObjectName("btn_link")
        kayit_link.clicked.connect(lambda: self.sekme_degistir("kayit"))
        alt.addWidget(hint)
        alt.addWidget(kayit_link)
        layout.addLayout(alt)
        layout.addStretch()
        return page

    def _kayit_sayfasi(self):
        page = QWidget()
        page.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(50, 28, 50, 28)
        layout.setSpacing(13)

        user_box, self.inp_reg_user = self._form_field("KULLANICI ADI", "Bir kullanıcı adı seç")
        mail_box, self.inp_reg_mail = self._form_field("E-POSTA", "eposta@ornek.com")
        pass_box, self.inp_reg_pass = self._form_field("ŞİFRE", "Güçlü bir şifre oluştur", password=True)

        layout.addWidget(user_box)
        layout.addWidget(mail_box)
        layout.addWidget(pass_box)
        layout.addSpacing(6)

        btn = QPushButton("  HESAP OLUŞTUR  →")
        btn.setObjectName("btn_primary")
        btn.setFixedHeight(44)
        btn.clicked.connect(self.sisteme_kayit_ol)
        layout.addWidget(btn)

        alt = QHBoxLayout()
        alt.setAlignment(Qt.AlignCenter)
        hint = QLabel("Zaten hesabın var mı?")
        hint.setStyleSheet(f"color: {STEAM_TEXT}; font-size: 12px; background: transparent;")
        giris_link = QPushButton("Giriş yap")
        giris_link.setObjectName("btn_link")
        giris_link.clicked.connect(lambda: self.sekme_degistir("giris"))
        alt.addWidget(hint)
        alt.addWidget(giris_link)
        layout.addLayout(alt)
        layout.addStretch()
        return page

    def sisteme_giris_yap(self):
        u = self.inp_login_user.text().strip()
        p = self.inp_login_pass.text().strip()
        if not u or not p:
            self._hata("Lütfen tüm alanları doldurun.")
            return
        if database.kullanici_kontrol(u, p):
            self.ana_ekran = self.ana_pencere_sinifi()
            self.ana_ekran.show()
            self.close()
        else:
            self.inp_login_pass.clear()
            self.inp_login_pass.setStyleSheet("""
                QLineEdit { background-color: #4a1a1a; border: 1px solid #e05252; border-radius: 3px;
                            padding: 10px 14px; font-size: 14px; color: white; }
            """)
            self._hata("Hatalı kullanıcı adı veya şifre.")

    def sisteme_kayit_ol(self):
        u = self.inp_reg_user.text().strip()
        e = self.inp_reg_mail.text().strip()
        p = self.inp_reg_pass.text().strip()
        if not u or not e or not p:
            self._hata("Lütfen tüm alanları doldurun.")
            return
        if database.kullanici_ekle(u, e, p):
            msg = QMessageBox(self)
            msg.setWindowTitle("Başarılı")
            msg.setText("✓  Hesabın oluşturuldu!\nŞimdi giriş yapabilirsin.")
            msg.setStyleSheet("QMessageBox { background: #1b2838; color: white; } QLabel { color: white; } QPushButton { background: #1a9fff; color: white; border-radius: 3px; padding: 6px 16px; border: none; }")
            msg.exec_()
            self.sekme_degistir("giris")
            self.inp_reg_user.clear(); self.inp_reg_mail.clear(); self.inp_reg_pass.clear()
        else:
            self._hata("Bu kullanıcı adı zaten alınmış.")

    def _hata(self, mesaj):
        msg = QMessageBox(self)
        msg.setWindowTitle("Hata")
        msg.setText(mesaj)
        msg.setStyleSheet("QMessageBox { background: #1b2838; } QLabel { color: #e05252; font-size: 13px; } QPushButton { background: #1a9fff; color: white; border-radius: 3px; padding: 6px 16px; border: none; }")
        msg.exec_()