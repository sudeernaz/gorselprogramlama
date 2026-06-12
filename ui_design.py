from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QComboBox, QPushButton, QTableWidget,
                             QTableWidgetItem, QMessageBox, QHeaderView, QDesktopWidget,
                             QFrame, QScrollArea, QGridLayout, QSizePolicy, QSpinBox,
                             QStackedWidget, QAbstractItemView, QDialog, QDialogButtonBox)
from PyQt5.QtCore import Qt, QSize, QTimer
from PyQt5.QtGui import (QBrush, QPixmap, QFont, QColor, QPainter,
                          QPainterPath, QLinearGradient, QFontMetrics)
import database
import os
import random

# ─── RENK PALETİ ────────────────────────────────────────────────────
S_BG       = "#171a21"
S_PANEL    = "#1b2838"
S_CARD     = "#16202d"
S_CARD2    = "#1e2d3d"
S_BORDER   = "#2a3f52"
S_BLUE     = "#1a9fff"
S_BLUE2    = "#66c0f4"
S_LIGHT    = "#c6d4df"
S_TEXT     = "#acb2b8"
S_TEXT2    = "#7591a7"
S_GREEN    = "#4fb56a"
S_ORANGE   = "#e8a838"
S_RED      = "#c94f4f"
S_HOVER    = "#2a475e"
S_GOLD     = "#f5c518"

DURUM_RENK = {
    "Oynanıyor":      ("#1a3a2a", "#4fb56a"),
    "Bitti":          ("#1a2838", "#66c0f4"),
    "İstek Listesi":  ("#2a2a1a", "#e8a838"),
}

PLATFORM_ETIKET = {
    "Steam": "STM", "Epic Games": "EPC", "PlayStation": "PS",
    "Xbox": "XBX", "Nintendo": "NIN", "Diger": "OTH"
}

MAIN_STYLE = f"""
QMainWindow, QWidget {{
    background-color: {S_BG};
    font-family: 'Motiva Sans', 'Segoe UI', Arial, sans-serif;
    color: {S_LIGHT};
}}
QScrollBar:vertical {{
    background: {S_PANEL}; width: 8px; border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: #2a475e; border-radius: 4px; min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{ background: {S_BLUE}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
QScrollBar:horizontal {{
    background: {S_PANEL}; height: 8px; border-radius: 4px;
}}
QScrollBar::handle:horizontal {{
    background: #2a475e; border-radius: 4px;
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0px; }}
QLineEdit {{
    background: {S_CARD}; border: 1px solid {S_BORDER};
    border-radius: 3px; padding: 8px 12px;
    color: white; font-size: 14px;
    selection-background-color: {S_BLUE};
}}
QLineEdit:focus {{ border: 1px solid {S_BLUE}; background: {S_CARD2}; }}
QComboBox {{
    background: {S_CARD}; border: 1px solid {S_BORDER};
    border-radius: 3px; padding: 7px 10px;
    color: {S_LIGHT}; font-size: 14px; min-width: 110px;
}}
QComboBox:hover {{ border: 1px solid {S_BLUE2}; }}
QComboBox::drop-down {{ border: none; width: 24px; }}
QComboBox::down-arrow {{ image: none; border: none; }}
QComboBox QAbstractItemView {{
    background: #253849; border: 1px solid {S_BORDER};
    color: {S_LIGHT}; selection-background-color: {S_HOVER}; outline: none;
}}
QSpinBox {{
    background: {S_CARD}; border: 1px solid {S_BORDER};
    border-radius: 3px; padding: 7px 10px;
    color: {S_LIGHT}; font-size: 14px; min-width: 70px;
}}
QSpinBox:focus {{ border: 1px solid {S_BLUE}; }}
QTableWidget {{
    background: {S_PANEL}; border: none;
    gridline-color: {S_BORDER}; color: {S_LIGHT};
    font-size: 14px; outline: none;
}}
QTableWidget::item {{ padding: 10px 14px; border-bottom: 1px solid #1e2d3d; }}
QTableWidget::item:selected {{ background: {S_HOVER}; color: white; }}
QTableWidget::item:hover {{ background: #1e2d3d; }}
QHeaderView::section {{
    background: #1e2838; color: {S_TEXT};
    font-weight: bold; font-size: 12px;
    padding: 10px 14px; border: none;
    border-bottom: 2px solid {S_BORDER};
    letter-spacing: 1px;
}}
QMessageBox {{ background: {S_PANEL}; }}
QMessageBox QLabel {{ color: {S_LIGHT}; font-size: 14px; }}
QMessageBox QPushButton {{
    background: {S_BLUE}; color: white;
    border-radius: 3px; padding: 6px 18px;
    border: none; font-weight: bold;
}}
"""

def btn_style(bg, hover, text="white", border=None):
    b = border or bg
    return f"""
        QPushButton {{
            background: {bg}; color: {text};
            border: 1px solid {b}; border-radius: 3px;
            padding: 8px 16px; font-size: 14px; font-weight: bold;
        }}
        QPushButton:hover {{ background: {hover}; }}
        QPushButton:pressed {{ background: {bg}; padding-top: 9px; padding-bottom: 7px; }}
        QPushButton:disabled {{ background: #2a3a4a; color: #4a6a7a; border-color: #2a3a4a; }}
    """


# ─── OYUN KARTI ──────────────────────────────────────────────────────
class OyunKarti(QFrame):
    def __init__(self, oyun_verisi, on_detay=None, on_sil=None, on_favori=None, on_durum=None, context_mod="kutuphane"):
        super().__init__()
        self.oyun_id    = oyun_verisi[0]
        self.oyun_adi   = oyun_verisi[1]
        self.platform   = oyun_verisi[2]
        self.tur        = oyun_verisi[3] or ""
        self.durum      = oyun_verisi[4] or ""
        self.saat       = oyun_verisi[5] if len(oyun_verisi) > 5 else 0
        self.puan       = oyun_verisi[6] if len(oyun_verisi) > 6 else 0
        self.kapak_renk = oyun_verisi[7] if len(oyun_verisi) > 7 else "#1b2838"
        self.favori     = bool(oyun_verisi[8]) if len(oyun_verisi) > 8 else False
        self.on_detay   = on_detay
        self.on_sil     = on_sil
        self.on_favori  = on_favori
        self.on_durum   = on_durum
        self.context_mod = context_mod
        self._hovered   = False
        self._hover_anim = 0.0  # 0.0 → 1.0 arası animasyon değeri
        self._anim_timer = QTimer()
        self._anim_timer.setInterval(16)  # ~60fps
        self._anim_dir = 0  # +1 gir, -1 çık
        self._anim_timer.timeout.connect(self._anim_step)
        self.setFixedSize(210, 300)
        self.setFrameShape(QFrame.NoFrame)
        self.setCursor(Qt.PointingHandCursor)
        self._build()

    def _anim_step(self):
        self._hover_anim += self._anim_dir * 0.12
        self._hover_anim = max(0.0, min(1.0, self._hover_anim))
        self.update()
        if self._hover_anim in (0.0, 1.0):
            self._anim_timer.stop()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Kapak ──
        self.kapak = QWidget()
        self.kapak.setFixedHeight(150)
        self.kapak.setStyleSheet(f"background: {self.kapak_renk}; border-radius: 4px 4px 0 0;")
        kapak_l = QVBoxLayout(self.kapak)
        kapak_l.setAlignment(Qt.AlignCenter)
        kapak_l.setContentsMargins(8, 8, 8, 8)

        plat_lbl = QLabel(self.platform.upper())
        plat_lbl.setAlignment(Qt.AlignCenter)
        plat_lbl.setStyleSheet("""
            color: rgba(198,212,223,0.85); font-size: 11px; font-weight: bold;
            background: rgba(0,0,0,0.25); border-radius: 3px;
            padding: 3px 8px; letter-spacing: 2px;
        """)
        kapak_l.addWidget(plat_lbl)

        kisalt_lbl = QLabel(self.oyun_adi[:2].upper())
        kisalt_lbl.setAlignment(Qt.AlignCenter)
        kisalt_lbl.setStyleSheet("color: rgba(255,255,255,0.18); font-size: 52px; font-weight: bold; background: transparent;")
        kapak_l.addWidget(kisalt_lbl)

        layout.addWidget(self.kapak)

        # ── Alt bilgi ──
        alt = QWidget()
        alt.setFixedHeight(150)
        alt.setStyleSheet("background: #16202d; border-radius: 0 0 4px 4px; border-top: 1px solid #2a3f52;")
        alt_l = QVBoxLayout(alt)
        alt_l.setContentsMargins(10, 8, 10, 8)
        alt_l.setSpacing(3)

        isim = QLabel(self.oyun_adi)
        isim.setWordWrap(True)
        isim.setStyleSheet("color: white; font-size: 13px; font-weight: bold; background: transparent;")
        alt_l.addWidget(isim)

        tur_lbl = QLabel(self.tur)
        tur_lbl.setStyleSheet(f"color: {S_TEXT2}; font-size: 11px; background: transparent;")
        alt_l.addWidget(tur_lbl)

        if self.context_mod in ("oynaniyor", "tamamlandi"):
            saat_lbl = QLabel(f"{self.saat} saat")
            saat_lbl.setStyleSheet(f"color: {S_TEXT2}; font-size: 11px; background: transparent;")
            alt_l.addWidget(saat_lbl)

        alt_l.addStretch()

        # ── Context butonları ──
        if self.context_mod == "kutuphane":
            btn_row = QHBoxLayout()
            btn_row.setSpacing(3)
            for etiket, durum_deger, renk in [
                ("İstek", "İstek Listesi", S_ORANGE),
                ("★ Fav",  None,            S_GOLD),
                ("▶ Oyna", "Oynanıyor",     S_GREEN),
            ]:
                b = QPushButton(etiket)
                b.setFixedHeight(26)
                b.setStyleSheet(f"""
                    QPushButton {{
                        background: {renk}22; color: {renk};
                        border: 1px solid {renk}55; border-radius: 3px;
                        font-size: 11px; font-weight: bold; padding: 0 3px;
                    }}
                    QPushButton:hover {{ background: {renk}55; }}
                """)
                if durum_deger is not None:
                    _d = durum_deger
                    b.clicked.connect(lambda _, d=_d: self.on_durum and self.on_durum(self.oyun_id, d))
                else:
                    b.clicked.connect(self._favori_ekle)
                btn_row.addWidget(b)
            alt_l.addLayout(btn_row)

        elif self.context_mod == "oynaniyor":
            row = QHBoxLayout()
            row.setSpacing(4)
            btn_bitti = QPushButton("✓ Bitti olarak işaretle")
            btn_bitti.setFixedHeight(28)
            btn_bitti.setStyleSheet(f"""
                QPushButton {{
                    background: {S_BLUE}22; color: {S_BLUE};
                    border: 1px solid {S_BLUE}55; border-radius: 3px;
                    font-size: 11px; font-weight: bold; padding: 0 6px;
                }}
                QPushButton:hover {{ background: {S_BLUE}55; }}
            """)
            btn_bitti.clicked.connect(lambda: self.on_durum and self.on_durum(self.oyun_id, "Bitti"))
            row.addWidget(btn_bitti, 1)
            self.btn_fav = QPushButton("★" if self.favori else "☆")
            self.btn_fav.setFixedSize(28, 28)
            self.btn_fav.setStyleSheet(f"""
                QPushButton {{ color: {S_GOLD if self.favori else S_TEXT2};
                    font-size: 16px; background: transparent; border: none; padding: 0; }}
                QPushButton:hover {{ color: {S_GOLD}; }}
            """)
            self.btn_fav.clicked.connect(self._favori_toggle)
            row.addWidget(self.btn_fav)
            alt_l.addLayout(row)

        elif self.context_mod in ("tamamlandi", "istek", "favori"):
            row = QHBoxLayout()
            row.setSpacing(4)
            self.btn_fav = QPushButton("★" if self.favori else "☆")
            self.btn_fav.setFixedSize(28, 28)
            self.btn_fav.setStyleSheet(f"""
                QPushButton {{ color: {S_GOLD if self.favori else S_TEXT2};
                    font-size: 16px; background: transparent; border: none; padding: 0; }}
                QPushButton:hover {{ color: {S_GOLD}; }}
            """)
            self.btn_fav.clicked.connect(self._favori_toggle)
            row.addWidget(self.btn_fav)

            if self.context_mod == "tamamlandi" and self.puan > 0:
                puan_lbl = QLabel("★" * min(self.puan, 5))
                puan_lbl.setStyleSheet(f"color: {S_GOLD}; font-size: 12px; background: transparent;")
                row.addWidget(puan_lbl)

            row.addStretch()

            btn_sil = QPushButton("↩ Kütüphaneye")
            btn_sil.setFixedHeight(26)
            btn_sil.setStyleSheet(f"""
                QPushButton {{
                    background: {S_TEXT2}22; color: {S_TEXT2};
                    border: 1px solid {S_TEXT2}55; border-radius: 3px;
                    font-size: 11px; font-weight: bold; padding: 0 6px;
                }}
                QPushButton:hover {{ background: {S_TEXT2}44; color: {S_LIGHT}; }}
            """)
            btn_sil.clicked.connect(lambda: self.on_sil and self.on_sil(self.oyun_id, self.oyun_adi))
            row.addWidget(btn_sil)
            alt_l.addLayout(row)

        layout.addWidget(alt)

    def _favori_ekle(self):
        """Kütüphaneden favorilere ekle: favori flag'ini 1 yap + durum değiştirme"""
        if self.on_favori:
            self.on_favori(self.oyun_id)

    def _favori_toggle(self):
        if self.on_favori:
            self.on_favori(self.oyun_id)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Hover animasyonu: yukarı kayma efekti
        t = self._hover_anim
        offset = int(t * 6)
        scale_extra = t * 0.02

        path = QPainterPath()
        path.addRoundedRect(0, offset, self.width(), self.height() - offset, 4, 4)

        # Renk geçişi
        r1 = QColor("#16202d")
        r2 = QColor("#1e3a5a")
        r = int(r1.red()   + (r2.red()   - r1.red())   * t)
        g = int(r1.green() + (r2.green() - r1.green()) * t)
        b = int(r1.blue()  + (r2.blue()  - r1.blue())  * t)
        painter.fillPath(path, QColor(r, g, b))

        # Border rengi
        b1 = QColor("#2a3f52")
        b2 = QColor(S_BLUE)
        br = int(b1.red()   + (b2.red()   - b1.red())   * t)
        bg = int(b1.green() + (b2.green() - b1.green()) * t)
        bb = int(b1.blue()  + (b2.blue()  - b1.blue())  * t)
        painter.setPen(QColor(br, bg, bb))
        painter.drawPath(path)

    def enterEvent(self, event):
        self._anim_dir = 1
        if not self._anim_timer.isActive():
            self._anim_timer.start()

    def leaveEvent(self, event):
        self._anim_dir = -1
        if not self._anim_timer.isActive():
            self._anim_timer.start()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.on_detay:
            self.on_detay(self.oyun_id)
        elif event.button() == Qt.RightButton and self.on_sil:
            self.on_sil(self.oyun_id, self.oyun_adi)




# ─── OYUN DETAY DİYALOGU ────────────────────────────────────────────
class OyunDetayDialog(QDialog):
    def __init__(self, parent, oyun_verisi):
        super().__init__(parent)
        self.oyun = oyun_verisi
        self.setWindowTitle(oyun_verisi[1])
        self.setFixedSize(520, 420)
        self.setModal(True)
        self.setStyleSheet(f"""
            QDialog {{ background: {S_PANEL}; }}
            QLabel {{ color: {S_LIGHT}; background: transparent; }}
        """)
        self._build()

    def _build(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Sol: renkli kapak
        kapak = QWidget()
        kapak.setFixedWidth(160)
        kapak_renk = self.oyun[7] if len(self.oyun) > 7 else "#1b2838"
        kapak.setStyleSheet(f"background: {kapak_renk};")
        kl = QVBoxLayout(kapak)
        kl.setAlignment(Qt.AlignCenter)

        kisalt = QLabel(self.oyun[1][:2].upper())
        kisalt.setAlignment(Qt.AlignCenter)
        kisalt.setStyleSheet("color: rgba(255,255,255,0.2); font-size: 56px; font-weight: bold; background: transparent;")
        kl.addWidget(kisalt)

        plat = QLabel(self.oyun[2].upper())
        plat.setAlignment(Qt.AlignCenter)
        plat.setStyleSheet(f"color: {S_BLUE2}; font-size: 11px; font-weight: bold; letter-spacing: 2px; background: transparent;")
        kl.addWidget(plat)

        layout.addWidget(kapak)

        # Sag: bilgiler
        sag = QWidget()
        sag.setStyleSheet(f"background: {S_PANEL};")
        sl = QVBoxLayout(sag)
        sl.setContentsMargins(24, 24, 24, 24)
        sl.setSpacing(12)

        isim = QLabel(self.oyun[1])
        isim.setWordWrap(True)
        isim.setStyleSheet("color: white; font-size: 20px; font-weight: bold; background: transparent;")
        sl.addWidget(isim)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background: {S_BORDER};")
        sl.addWidget(sep)

        def bilgi_satir(etiket, deger, renk=None):
            row = QHBoxLayout()
            lbl_e = QLabel(etiket)
            lbl_e.setStyleSheet(f"color: {S_TEXT2}; font-size: 13px; min-width: 110px;")
            lbl_e.setFixedWidth(110)
            lbl_d = QLabel(str(deger))
            lbl_d.setStyleSheet(f"color: {renk or S_LIGHT}; font-size: 14px; font-weight: bold;")
            row.addWidget(lbl_e)
            row.addWidget(lbl_d)
            row.addStretch()
            return row

        durum = self.oyun[4] or "-"
        durum_renk = DURUM_RENK.get(durum, ("#2a2a2a", S_TEXT))[1]
        sl.addLayout(bilgi_satir("Tur", self.oyun[3] or "-"))
        sl.addLayout(bilgi_satir("Durum", durum, durum_renk))
        sl.addLayout(bilgi_satir("Oynanan Saat", f"{self.oyun[5] if len(self.oyun)>5 else 0} saat"))

        puan = self.oyun[6] if len(self.oyun) > 6 else 0
        if puan and puan > 0:
            yildizlar = "★" * puan + "☆" * (10 - puan)
            sl.addLayout(bilgi_satir("Puan", f"{yildizlar}  ({puan}/10)", S_GOLD))
        else:
            sl.addLayout(bilgi_satir("Puan", "Henuz puan verilmedi"))

        favori = self.oyun[8] if len(self.oyun) > 8 else 0
        sl.addLayout(bilgi_satir("Favori", "Evet  ★" if favori else "Hayir", S_GOLD if favori else S_TEXT2))

        sl.addStretch()

        btn_row = QHBoxLayout()
        btn_duzenle = QPushButton("Duzenle")
        btn_duzenle.setFixedHeight(38)
        btn_duzenle.setStyleSheet(btn_style(S_BLUE, "#2aafff"))
        btn_duzenle.clicked.connect(lambda: self.done(2))

        btn_kapat = QPushButton("Kapat")
        btn_kapat.setFixedHeight(38)
        btn_kapat.setStyleSheet(btn_style(S_CARD, S_HOVER, S_TEXT, S_BORDER))
        btn_kapat.clicked.connect(self.reject)

        btn_row.addWidget(btn_duzenle)
        btn_row.addWidget(btn_kapat)
        sl.addLayout(btn_row)

        layout.addWidget(sag)


# ─── İSTATİSTİK DİYALOGU ─────────────────────────────────────────────
class IstatistikDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Kutuphane Istatistikleri")
        self.setFixedSize(640, 520)
        self.setModal(True)
        self.setStyleSheet(f"""
            QDialog {{ background: {S_PANEL}; }}
            QLabel {{ color: {S_LIGHT}; background: transparent; }}
        """)
        self._build()

    def _build(self):
        veri = database.istatistik_getir()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        baslik = QLabel("KUTUPHANE ISTATISTIKLERI")
        baslik.setStyleSheet("color: white; font-size: 17px; font-weight: bold; letter-spacing: 2px;")
        layout.addWidget(baslik)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background: {S_BORDER};")
        layout.addWidget(sep)

        # Ozet kartlar
        ozet_row = QHBoxLayout()
        ozet_row.setSpacing(10)
        ozet_items = [
            ("TOPLAM", str(veri["toplam"]), S_BLUE2),
            ("OYNANIYOR", str(veri["oynanan"]), S_GREEN),
            ("TAMAMLANDI", str(veri["biten"]), S_BLUE),
            ("ISTEK", str(veri["istek"]), S_ORANGE),
            ("FAVORI", str(veri["favori"]), S_GOLD),
            ("TOPLAM SAAT", str(veri["toplam_saat"]), "#9a78d5"),
        ]
        for lbl, val, renk in ozet_items:
            kart = QWidget()
            kart.setStyleSheet(f"background: {S_CARD}; border-radius: 4px; border: 1px solid {S_BORDER};")
            kl = QVBoxLayout(kart)
            kl.setContentsMargins(10, 8, 10, 8)
            kl.setSpacing(2)
            kl.setAlignment(Qt.AlignCenter)
            v = QLabel(val)
            v.setAlignment(Qt.AlignCenter)
            v.setStyleSheet(f"color: {renk}; font-size: 22px; font-weight: bold;")
            e = QLabel(lbl)
            e.setAlignment(Qt.AlignCenter)
            e.setStyleSheet(f"color: {S_TEXT2}; font-size: 10px; font-weight: bold; letter-spacing: 1px;")
            kl.addWidget(v)
            kl.addWidget(e)
            ozet_row.addWidget(kart)
        layout.addLayout(ozet_row)

        # Alt: iki grafik yan yana
        grafik_row = QHBoxLayout()
        grafik_row.setSpacing(16)

        grafik_row.addWidget(self._bar_grafik("PLATFORMA GORE", veri["plat_dagilim"], S_BLUE))
        grafik_row.addWidget(self._bar_grafik("TURE GORE", veri["tur_dagilim"], S_ORANGE))
        layout.addLayout(grafik_row, 1)

        # Tamamlanma orani
        if veri["toplam"] > 0:
            oran = int(veri["biten"] / veri["toplam"] * 100)
            oran_lbl = QLabel(f"Tamamlanma orani:  {oran}%   |   Ortalama saat/oyun: {veri['toplam_saat'] // max(veri['toplam'],1)} saat")
            oran_lbl.setStyleSheet(f"color: {S_TEXT2}; font-size: 13px;")
            layout.addWidget(oran_lbl)

        btn_kapat = QPushButton("Kapat")
        btn_kapat.setFixedHeight(38)
        btn_kapat.setStyleSheet(btn_style(S_CARD, S_HOVER, S_TEXT, S_BORDER))
        btn_kapat.clicked.connect(self.reject)
        layout.addWidget(btn_kapat)

    def _bar_grafik(self, baslik, veri, renk):
        """Basit SVG-free bar grafik widget'i."""
        container = QWidget()
        container.setStyleSheet(f"background: {S_CARD}; border-radius: 4px; border: 1px solid {S_BORDER};")
        cl = QVBoxLayout(container)
        cl.setContentsMargins(14, 12, 14, 12)
        cl.setSpacing(8)

        bl = QLabel(baslik)
        bl.setStyleSheet(f"color: {S_TEXT2}; font-size: 11px; font-weight: bold; letter-spacing: 1px;")
        cl.addWidget(bl)

        if not veri:
            bos = QLabel("Veri yok")
            bos.setStyleSheet(f"color: {S_TEXT2}; font-size: 13px;")
            cl.addWidget(bos)
            return container

        max_val = max(v[1] for v in veri) if veri else 1
        for ad, sayi in veri[:7]:
            satir = QHBoxLayout()
            satir.setSpacing(8)

            ad_lbl = QLabel((ad or "?")[:12])
            ad_lbl.setFixedWidth(90)
            ad_lbl.setStyleSheet(f"color: {S_LIGHT}; font-size: 12px;")
            satir.addWidget(ad_lbl)

            bar_bg = QWidget()
            bar_bg.setFixedHeight(14)
            bar_bg.setStyleSheet(f"background: {S_BORDER}; border-radius: 3px;")
            bar_bg_l = QHBoxLayout(bar_bg)
            bar_bg_l.setContentsMargins(0, 0, 0, 0)
            bar_bg_l.setSpacing(0)

            bar_ic = QWidget()
            oran = max(int(sayi / max_val * 130), 8)
            bar_ic.setFixedSize(oran, 14)
            bar_ic.setStyleSheet(f"background: {renk}; border-radius: 3px;")
            bar_bg_l.addWidget(bar_ic)
            bar_bg_l.addStretch()
            satir.addWidget(bar_bg)

            sayi_lbl = QLabel(str(sayi))
            sayi_lbl.setFixedWidth(22)
            sayi_lbl.setStyleSheet(f"color: {renk}; font-size: 12px; font-weight: bold;")
            satir.addWidget(sayi_lbl)

            cl.addLayout(satir)

        cl.addStretch()
        return container


# ─── OYUN EKLE/DUZENLE DİYALOGU ─────────────────────────────────────
class OyunDialog(QDialog):
    def __init__(self, parent=None, oyun_verisi=None):
        super().__init__(parent)
        self.oyun_verisi = oyun_verisi
        self.setWindowTitle("Oyun Ekle" if not oyun_verisi else "Oyunu Duzenle")
        self.setFixedSize(480, 500)
        self.setModal(True)
        self.setStyleSheet(f"""
            QDialog {{ background: {S_PANEL}; }}
            QLabel {{ color: {S_TEXT}; font-size: 12px; font-weight: bold; letter-spacing: 1px; background: transparent; }}
            QLabel#title {{ color: white; font-size: 17px; font-weight: bold; letter-spacing: 2px; }}
            QLineEdit {{
                background: {S_CARD}; border: 1px solid {S_BORDER}; border-radius: 3px;
                padding: 9px 12px; color: white; font-size: 14px;
            }}
            QLineEdit:focus {{ border: 1px solid {S_BLUE}; background: {S_CARD2}; }}
            QComboBox {{
                background: {S_CARD}; border: 1px solid {S_BORDER}; border-radius: 3px;
                padding: 8px 10px; color: {S_LIGHT}; font-size: 14px;
            }}
            QComboBox QAbstractItemView {{
                background: #253849; border: 1px solid {S_BORDER};
                color: {S_LIGHT}; selection-background-color: {S_HOVER};
            }}
            QSpinBox {{
                background: {S_CARD}; border: 1px solid {S_BORDER}; border-radius: 3px;
                padding: 8px 10px; color: {S_LIGHT}; font-size: 14px;
            }}
        """)
        self._build()
        if oyun_verisi:
            self._doldur()

    def _field(self, label_text):
        return QLabel(label_text)

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(14)

        baslik = QLabel("OYUN DUZENLE" if self.oyun_verisi else "YENI OYUN EKLE")
        baslik.setObjectName("title")
        layout.addWidget(baslik)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background: {S_BORDER};")
        layout.addWidget(sep)
        layout.addSpacing(4)

        layout.addWidget(self._field("OYUN ADI"))
        self.inp_adi = QLineEdit()
        self.inp_adi.setPlaceholderText("Oyunun adini gir...")
        self.inp_adi.setFixedHeight(42)
        layout.addWidget(self.inp_adi)

        row1 = QHBoxLayout()
        row1.setSpacing(14)
        col1 = QVBoxLayout(); col1.setSpacing(5)
        col1.addWidget(self._field("PLATFORM"))
        self.combo_platform = QComboBox()
        self.combo_platform.addItems(["Steam","Epic Games","PlayStation","Xbox","Nintendo","Diger"])
        self.combo_platform.setFixedHeight(40)
        col1.addWidget(self.combo_platform)

        col2 = QVBoxLayout(); col2.setSpacing(5)
        col2.addWidget(self._field("TUR"))
        self.combo_tur = QComboBox()
        self.combo_tur.addItems(["Aksiyon","Macera","RPG","Strateji","FPS","Simulasyon","Spor/Yaris","Indie","Korku","Diger"])
        self.combo_tur.setFixedHeight(40)
        col2.addWidget(self.combo_tur)

        row1.addLayout(col1); row1.addLayout(col2)
        layout.addLayout(row1)

        row2 = QHBoxLayout(); row2.setSpacing(14)
        col3 = QVBoxLayout(); col3.setSpacing(5)
        col3.addWidget(self._field("DURUM"))
        self.combo_durum = QComboBox()
        self.combo_durum.addItems(["Kütüphane", "İstek Listesi", "Oynanıyor", "Bitti", "Favoriler"])
        self.combo_durum.setFixedHeight(40)
        col3.addWidget(self.combo_durum)

        col4 = QVBoxLayout(); col4.setSpacing(5)
        col4.addWidget(self._field("OYNANAN SAAT"))
        self.spin_saat = QSpinBox()
        self.spin_saat.setRange(0, 10000)
        self.spin_saat.setSuffix(" saat")
        self.spin_saat.setFixedHeight(40)
        col4.addWidget(self.spin_saat)

        col5 = QVBoxLayout(); col5.setSpacing(5)
        col5.addWidget(self._field("PUAN (0-10)"))
        self.spin_puan = QSpinBox()
        self.spin_puan.setRange(0, 10)
        self.spin_puan.setFixedHeight(40)
        col5.addWidget(self.spin_puan)

        row2.addLayout(col3); row2.addLayout(col4); row2.addLayout(col5)
        layout.addLayout(row2)
        layout.addStretch()

        btn_row = QHBoxLayout(); btn_row.setSpacing(10)
        btn_iptal = QPushButton("Iptal")
        btn_iptal.setFixedHeight(42)
        btn_iptal.setStyleSheet(btn_style(S_CARD, S_HOVER, S_TEXT, S_BORDER))
        btn_iptal.clicked.connect(self.reject)

        btn_kaydet = QPushButton("Kaydet")
        btn_kaydet.setFixedHeight(42)
        btn_kaydet.setStyleSheet(btn_style(S_BLUE, "#2aafff", "white"))
        btn_kaydet.clicked.connect(self.accept)

        btn_row.addWidget(btn_iptal); btn_row.addWidget(btn_kaydet)
        layout.addLayout(btn_row)

    def _doldur(self):
        v = self.oyun_verisi
        self.inp_adi.setText(v[1])
        i = self.combo_platform.findText(v[2])
        if i >= 0: self.combo_platform.setCurrentIndex(i)
        i = self.combo_tur.findText(v[3])
        if i >= 0: self.combo_tur.setCurrentIndex(i)
        i = self.combo_durum.findText(v[4])
        if i >= 0: self.combo_durum.setCurrentIndex(i)
        if len(v) > 5: self.spin_saat.setValue(v[5] or 0)
        if len(v) > 6: self.spin_puan.setValue(v[6] or 0)

    def get_data(self):
        return {
            'adi': self.inp_adi.text().strip(),
            'platform': self.combo_platform.currentText(),
            'tur': self.combo_tur.currentText(),
            'durum': self.combo_durum.currentText(),
            'saat': self.spin_saat.value(),
            'puan': self.spin_puan.value()
        }


# ─── ANA PENCERE ─────────────────────────────────────────────────────
class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GameDock — Kutuphane")
        self.setMinimumSize(1100, 720)
        self.resize(1280, 800)
        self.setStyleSheet(MAIN_STYLE)
        ekran = QDesktopWidget().availableGeometry()
        self.move((ekran.width()-1280)//2, (ekran.height()-800)//2)
        self._gorunum = "kart"
        self._aktif_durum_filtre = ""
        self._aktif_plat_filtre  = ""
        self._favori_filtre      = False
        self._build()
        self.listeyi_yenile()

    # ── UI INSA ──────────────────────────────────────────────────────
    def _build(self):
        merkez = QWidget()
        self.setCentralWidget(merkez)
        ana = QHBoxLayout(merkez)
        ana.setContentsMargins(0, 0, 0, 0)
        ana.setSpacing(0)

        ana.addWidget(self._sidebar())

        sag = QWidget()
        sag.setStyleSheet(f"background: {S_BG};")
        sag_l = QVBoxLayout(sag)
        sag_l.setContentsMargins(0, 0, 0, 0)
        sag_l.setSpacing(0)

        sag_l.addWidget(self._ust_bar())
        sag_l.addWidget(self._stat_bar())
        sag_l.addWidget(self._filtre_bar())

        self.stack = QStackedWidget()
        self.stack.setStyleSheet(f"background: {S_BG};")

        # Kart gorunumu
        self.kart_scroll = QScrollArea()
        self.kart_scroll.setWidgetResizable(True)
        self.kart_scroll.setFrameShape(QFrame.NoFrame)
        self.kart_scroll.setStyleSheet(f"QScrollArea {{ background: {S_BG}; border: none; }}")
        self.kart_container = QWidget()
        self.kart_container.setStyleSheet(f"background: {S_BG};")
        self.kart_grid = QGridLayout(self.kart_container)
        self.kart_grid.setContentsMargins(20, 16, 20, 20)
        self.kart_grid.setSpacing(14)
        self.kart_grid.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.kart_scroll.setWidget(self.kart_container)
        self.stack.addWidget(self.kart_scroll)

        # Liste gorunumu
        self.tablo = QTableWidget()
        self.tablo.setColumnCount(6)
        self.tablo.setHorizontalHeaderLabels(["OYUN ADI","PLATFORM","TUR","DURUM","SAAT","PUAN"])
        self.tablo.verticalHeader().setVisible(False)
        self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tablo.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        for i in range(1, 6):
            self.tablo.horizontalHeader().setSectionResizeMode(i, QHeaderView.ResizeToContents)
        self.tablo.setShowGrid(False)
        self.tablo.setAlternatingRowColors(True)
        self.tablo.setStyleSheet(MAIN_STYLE + f"QTableWidget {{ alternate-background-color: #1e2838; }}")
        self.tablo.doubleClicked.connect(self._tablo_duzenle)
        self.stack.addWidget(self.tablo)

        sag_l.addWidget(self.stack, 1)
        ana.addWidget(sag, 1)

    def _sidebar(self):
        sb = QWidget()
        sb.setFixedWidth(226)
        sb.setStyleSheet(f"background: {S_PANEL}; border-right: 1px solid {S_BORDER};")
        layout = QVBoxLayout(sb)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Logo
        logo_w = QWidget()
        logo_w.setFixedHeight(64)
        logo_w.setStyleSheet(f"background: {S_PANEL}; border-bottom: 1px solid {S_BORDER};")
        ll = QHBoxLayout(logo_w)
        ll.setContentsMargins(20, 0, 20, 0)
        logo_lbl = QLabel("GAMEDOCK")
        logo_lbl.setStyleSheet("color: white; font-size: 16px; font-weight: bold; letter-spacing: 3px; background: transparent;")
        ll.addWidget(logo_lbl)
        layout.addWidget(logo_w)

        # Navigasyon
        nav_items = [
            ("KUTUPHANE",    ""),
            ("OYNANIYOR",    "Oynanıyor"),
            ("TAMAMLANANLAR","Bitti"),
            ("ISTEK LISTESI","İstek Listesi"),
        ]
        self.nav_btns = []
        for metin, filtre in nav_items:
            btn = QPushButton(f"   {metin}")
            btn.setCheckable(True)
            btn.setFixedHeight(46)
            btn.setStyleSheet(self._nav_btn_stil())
            btn.clicked.connect(lambda checked, f=filtre: self._nav_filtre(f))
            self.nav_btns.append((btn, filtre))
            layout.addWidget(btn)
        self.nav_btns[0][0].setChecked(True)

        # Favori filtre butonu
        self.btn_favori_filtre = QPushButton("   FAVORILER  ★")
        self.btn_favori_filtre.setCheckable(True)
        self.btn_favori_filtre.setFixedHeight(46)
        self.btn_favori_filtre.setStyleSheet(self._nav_btn_stil(altin=True))
        self.btn_favori_filtre.clicked.connect(self._favori_filtre_toggle)
        layout.addWidget(self.btn_favori_filtre)

        layout.addSpacing(8)
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background: {S_BORDER};")
        layout.addWidget(sep)

        # Platform filtreleri
        plat_baslik = QLabel("  PLATFORMLAR")
        plat_baslik.setStyleSheet(f"color: {S_TEXT2}; font-size: 11px; font-weight: bold; letter-spacing: 2px; padding: 12px 20px 4px 20px; background: transparent;")
        layout.addWidget(plat_baslik)

        self.plat_btns = []
        for plat in ["Steam","Epic Games","PlayStation","Xbox","Nintendo","Diger"]:
            btn = QPushButton(f"   {plat}")
            btn.setCheckable(True)
            btn.setFixedHeight(40)
            btn.setStyleSheet(self._nav_btn_stil(kucuk=True))
            btn.clicked.connect(lambda checked, p=plat: self._plat_filtre(p))
            self.plat_btns.append((btn, plat))
            layout.addWidget(btn)

        layout.addStretch()

        sep2 = QFrame()
        sep2.setFixedHeight(1)
        sep2.setStyleSheet(f"background: {S_BORDER};")
        layout.addWidget(sep2)

        # Istatistik butonu
        btn_stat = QPushButton("  Istatistikler")
        btn_stat.setFixedHeight(42)
        btn_stat.setStyleSheet(f"""
            QPushButton {{
                background: transparent; color: {S_TEXT};
                font-size: 13px; font-weight: bold; border: none;
                text-align: left; padding-left: 20px; letter-spacing: 0.5px;
            }}
            QPushButton:hover {{ background: rgba(255,255,255,0.05); color: {S_LIGHT}; }}
        """)
        btn_stat.clicked.connect(self._istatistik_goster)
        layout.addWidget(btn_stat)

        # Yeni oyun ekle
        btn_ekle = QPushButton("  + YENI OYUN EKLE")
        btn_ekle.setFixedHeight(46)
        btn_ekle.setStyleSheet(f"""
            QPushButton {{
                background: {S_BLUE}; color: white;
                font-size: 13px; font-weight: bold; border: none;
                letter-spacing: 1px;
            }}
            QPushButton:hover {{ background: #2aafff; }}
        """)
        btn_ekle.clicked.connect(self.oyun_ekle_dialog)
        layout.addWidget(btn_ekle)
        return sb

    def _nav_btn_stil(self, kucuk=False, altin=False):
        renk = S_GOLD if altin else S_BLUE
        boyut = "13px" if not kucuk else "12px"
        return f"""
            QPushButton {{
                background: transparent; color: {S_TEXT};
                font-size: {boyut}; font-weight: bold; text-align: left;
                padding-left: 20px; border: none; letter-spacing: 0.5px;
                border-left: 3px solid transparent;
            }}
            QPushButton:hover {{ background: rgba(255,255,255,0.05); color: {S_LIGHT}; }}
            QPushButton:checked {{
                background: rgba(26,159,255,0.1); color: white;
                border-left: 3px solid {renk};
            }}
        """

    def _ust_bar(self):
        bar = QWidget()
        bar.setFixedHeight(58)
        bar.setStyleSheet(f"background: {S_PANEL}; border-bottom: 1px solid {S_BORDER};")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(10)

        self.lbl_baslik = QLabel("KUTUPHANE")
        self.lbl_baslik.setStyleSheet("color: white; font-size: 16px; font-weight: bold; letter-spacing: 2px; background: transparent;")
        layout.addWidget(self.lbl_baslik)
        layout.addStretch()

        self.btn_kart_gorunum = QPushButton("Kartlar")
        self.btn_kart_gorunum.setFixedHeight(36)
        self.btn_kart_gorunum.setStyleSheet(btn_style(S_BLUE, "#2aafff"))
        self.btn_kart_gorunum.clicked.connect(lambda: self._gorunum_degistir("kart"))

        self.btn_liste_gorunum = QPushButton("Liste")
        self.btn_liste_gorunum.setFixedHeight(36)
        self.btn_liste_gorunum.setStyleSheet(btn_style(S_CARD, S_HOVER, S_TEXT, S_BORDER))
        self.btn_liste_gorunum.clicked.connect(lambda: self._gorunum_degistir("liste"))

        layout.addWidget(self.btn_kart_gorunum)
        layout.addWidget(self.btn_liste_gorunum)
        return bar

    def _stat_bar(self):
        bar = QWidget()
        bar.setFixedHeight(80)
        bar.setStyleSheet(f"background: #141d26; border-bottom: 1px solid {S_BORDER};")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 12, 20, 12)
        layout.setSpacing(0)

        self.stat_cards = {}
        stats = [
            ("toplam",  "TOPLAM OYUN",   "0", S_BLUE2),
            ("oynanan", "OYNANIYOR",      "0", S_GREEN),
            ("biten",   "TAMAMLANDI",     "0", S_BLUE),
            ("istek",   "ISTEK LISTESI",  "0", S_ORANGE),
            ("favori",  "FAVORI",         "0", S_GOLD),
            ("saat",    "TOPLAM SAAT",    "0", "#9a78d5"),
        ]
        for i, (key, lbl, val, renk) in enumerate(stats):
            if i > 0:
                sep = QFrame()
                sep.setFrameShape(QFrame.VLine)
                sep.setStyleSheet(f"background: {S_BORDER}; max-width: 1px;")
                layout.addWidget(sep)
            kart = QWidget()
            kart.setStyleSheet("background: transparent;")
            kl = QVBoxLayout(kart)
            kl.setContentsMargins(20, 0, 20, 0)
            kl.setSpacing(2)
            kl.setAlignment(Qt.AlignCenter)
            deger = QLabel(val)
            deger.setAlignment(Qt.AlignCenter)
            deger.setStyleSheet(f"color: {renk}; font-size: 22px; font-weight: bold; background: transparent;")
            etik = QLabel(lbl)
            etik.setAlignment(Qt.AlignCenter)
            etik.setStyleSheet(f"color: {S_TEXT2}; font-size: 10px; font-weight: bold; letter-spacing: 1px; background: transparent;")
            kl.addWidget(deger)
            kl.addWidget(etik)
            layout.addWidget(kart)
            self.stat_cards[key] = deger
        return bar

    def _filtre_bar(self):
        bar = QWidget()
        bar.setFixedHeight(56)
        bar.setStyleSheet(f"background: {S_BG}; border-bottom: 1px solid {S_BORDER};")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 8, 20, 8)
        layout.setSpacing(10)

        self.inp_arama = QLineEdit()
        self.inp_arama.setPlaceholderText("Kutuphanede ara...")
        self.inp_arama.setFixedHeight(38)
        self.inp_arama.setMaximumWidth(320)
        self.inp_arama.textChanged.connect(self.listeyi_yenile)
        layout.addWidget(self.inp_arama)
        layout.addStretch()

        lbl_sirala = QLabel("Sirala:")
        lbl_sirala.setStyleSheet(f"color: {S_TEXT2}; font-size: 13px; background: transparent;")
        layout.addWidget(lbl_sirala)

        self.combo_sirala = QComboBox()
        self.combo_sirala.addItems(["A-Z","Z-A","Oynanan Saat","Puan"])
        self.combo_sirala.setFixedHeight(38)
        self.combo_sirala.currentIndexChanged.connect(self.listeyi_yenile)
        layout.addWidget(self.combo_sirala)
        return bar

    # ── FİLTRE / NAV ────────────────────────────────────────────────
    def _nav_filtre(self, filtre):
        self._aktif_durum_filtre = filtre
        self._favori_filtre = False
        self.btn_favori_filtre.setChecked(False)
        for btn, f in self.nav_btns:
            btn.setChecked(f == filtre)
        for btn, p in self.plat_btns:
            btn.setChecked(False)
        self._aktif_plat_filtre = ""
        basliklar = {
            "": "KUTUPHANE", "Oynanıyor": "OYNANIYOR",
            "Bitti": "TAMAMLANANLAR", "İstek Listesi": "ISTEK LISTESI"
        }
        self.lbl_baslik.setText(basliklar.get(filtre, "KUTUPHANE"))
        self.listeyi_yenile()

    def _plat_filtre(self, platform):
        self._aktif_plat_filtre = platform
        self._favori_filtre = False
        self.btn_favori_filtre.setChecked(False)
        for btn, p in self.plat_btns:
            btn.setChecked(p == platform)
        for btn, f in self.nav_btns:
            btn.setChecked(f == "")
        self._aktif_durum_filtre = ""
        self.lbl_baslik.setText(platform.upper())
        self.listeyi_yenile()

    def _favori_filtre_toggle(self):
        self._favori_filtre = self.btn_favori_filtre.isChecked()
        if self._favori_filtre:
            for btn, _ in self.nav_btns:
                btn.setChecked(False)
            for btn, _ in self.plat_btns:
                btn.setChecked(False)
            self._aktif_durum_filtre = ""
            self._aktif_plat_filtre  = ""
            self.lbl_baslik.setText("FAVORILER  ★")
        else:
            self.nav_btns[0][0].setChecked(True)
            self.lbl_baslik.setText("KUTUPHANE")
        self.listeyi_yenile()

    def _gorunum_degistir(self, mod):
        self._gorunum = mod
        if mod == "kart":
            self.stack.setCurrentIndex(0)
            self.btn_kart_gorunum.setStyleSheet(btn_style(S_BLUE, "#2aafff"))
            self.btn_liste_gorunum.setStyleSheet(btn_style(S_CARD, S_HOVER, S_TEXT, S_BORDER))
        else:
            self.stack.setCurrentIndex(1)
            self.btn_liste_gorunum.setStyleSheet(btn_style(S_BLUE, "#2aafff"))
            self.btn_kart_gorunum.setStyleSheet(btn_style(S_CARD, S_HOVER, S_TEXT, S_BORDER))
        self.listeyi_yenile()

    # ── VERİ YENİLEME ────────────────────────────────────────────────
    def listeyi_yenile(self):
        arama   = self.inp_arama.text() if hasattr(self, 'inp_arama') else ""
        durum_f = getattr(self, '_aktif_durum_filtre', "")
        plat_f  = getattr(self, '_aktif_plat_filtre', "")
        fav_f   = getattr(self, '_favori_filtre', False)
        oyunlar = database.oyunlari_getir(arama, plat_f, durum_f, fav_f)

        idx = self.combo_sirala.currentIndex() if hasattr(self, 'combo_sirala') else 0
        if idx == 0:   oyunlar = sorted(oyunlar, key=lambda x: x[1].lower())
        elif idx == 1: oyunlar = sorted(oyunlar, key=lambda x: x[1].lower(), reverse=True)
        elif idx == 2: oyunlar = sorted(oyunlar, key=lambda x: x[5] if len(x)>5 else 0, reverse=True)
        elif idx == 3: oyunlar = sorted(oyunlar, key=lambda x: x[6] if len(x)>6 else 0, reverse=True)

        if self._gorunum == "kart":
            self._kart_yenile(oyunlar)
        else:
            self._tablo_yenile(oyunlar)
        self._stat_yenile()

    def _kart_yenile(self, oyunlar):
        while self.kart_grid.count():
            item = self.kart_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not oyunlar:
            bos = QLabel("Hic oyun bulunamadi\n\nSol alttaki '+ Yeni Oyun Ekle' butonuna tikla")
            bos.setAlignment(Qt.AlignCenter)
            bos.setStyleSheet(f"color: {S_TEXT2}; font-size: 15px; background: transparent;")
            self.kart_grid.addWidget(bos, 0, 0, 1, 5)
            return

        genislik = self.kart_scroll.width()
        sutun = max(2, (genislik - 40) // 224)

        for i, oyun in enumerate(oyunlar):
            if self._favori_filtre:
                ctx = "favori"
            elif self._aktif_durum_filtre == "Oynanıyor":
                ctx = "oynaniyor"
            elif self._aktif_durum_filtre == "Bitti":
                ctx = "tamamlandi"
            elif self._aktif_durum_filtre == "İstek Listesi":
                ctx = "istek"
            else:
                ctx = "kutuphane"
            kart = OyunKarti(
                oyun,
                on_detay=self._kart_detay,
                on_sil=self._kart_sil_onay,
                on_favori=self._favori_toggle,
                on_durum=self._hizli_durum,
                context_mod=ctx,
            )
            self.kart_grid.addWidget(kart, i // sutun, i % sutun)

    def _tablo_yenile(self, oyunlar):
        self.tablo.setRowCount(0)
        for i, o in enumerate(oyunlar):
            self.tablo.insertRow(i)
            adi = QTableWidgetItem(("★ " if (len(o)>8 and o[8]) else "") + o[1])
            adi.setData(Qt.UserRole, o[0])
            adi.setForeground(QColor(S_GOLD if (len(o)>8 and o[8]) else "white"))
            adi.setFont(QFont("Segoe UI", 14, QFont.Bold))
            self.tablo.setItem(i, 0, adi)

            for col, val in [(1, o[2]), (2, o[3])]:
                item = QTableWidgetItem(str(val or ""))
                item.setForeground(QColor(S_TEXT))
                item.setTextAlignment(Qt.AlignCenter)
                item.setFont(QFont("Segoe UI", 13))
                self.tablo.setItem(i, col, item)

            durum_renk = DURUM_RENK.get(o[4], ("#2a2a2a", "#888"))
            d_item = QTableWidgetItem(f"  {o[4]}")
            d_item.setForeground(QColor(durum_renk[1]))
            d_item.setTextAlignment(Qt.AlignCenter)
            d_item.setFont(QFont("Segoe UI", 13, QFont.Bold))
            self.tablo.setItem(i, 3, d_item)

            saat_val = o[5] if len(o)>5 else 0
            s_item = QTableWidgetItem(f"{saat_val} saat")
            s_item.setForeground(QColor(S_TEXT2))
            s_item.setTextAlignment(Qt.AlignCenter)
            s_item.setFont(QFont("Segoe UI", 13))
            self.tablo.setItem(i, 4, s_item)

            puan_val = o[6] if len(o)>6 else 0
            stars = "★" * puan_val + "☆" * (10 - puan_val) if puan_val > 0 else "—"
            p_item = QTableWidgetItem(stars[:8] if puan_val > 0 else "—")
            p_item.setForeground(QColor(S_ORANGE if puan_val>0 else S_TEXT2))
            p_item.setTextAlignment(Qt.AlignCenter)
            self.tablo.setItem(i, 5, p_item)

            self.tablo.setRowHeight(i, 48)
        self._tablo_oyun_listesi = oyunlar

    def _stat_yenile(self):
        veri = database.istatistik_getir()
        self.stat_cards["toplam"].setText(str(veri["toplam"]))
        self.stat_cards["oynanan"].setText(str(veri["oynanan"]))
        self.stat_cards["biten"].setText(str(veri["biten"]))
        self.stat_cards["istek"].setText(str(veri["istek"]))
        self.stat_cards["favori"].setText(str(veri["favori"]))
        self.stat_cards["saat"].setText(str(veri["toplam_saat"]))

    # ── OYUN İŞLEMLERİ ───────────────────────────────────────────────
    def _kart_detay(self, oyun_id):
        oyunlar = database.oyunlari_getir()
        oyun = next((o for o in oyunlar if o[0] == oyun_id), None)
        if not oyun:
            return
        dlg = OyunDetayDialog(self, oyun)
        sonuc = dlg.exec_()
        if sonuc == 2:  # "Duzenle" basildi
            self.oyun_duzenle_dialog(oyun_id)

    def _favori_toggle(self, oyun_id):
        database.favori_toggle(oyun_id)
        self.listeyi_yenile()

    def _hizli_durum(self, oyun_id, yeni_durum):
        database.durum_guncelle(oyun_id, yeni_durum)
        self.listeyi_yenile()

    def oyun_ekle_dialog(self):
        dialog = OyunDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            d = dialog.get_data()
            if d['adi']:
                database.oyun_ekle(d['adi'], d['platform'], d['tur'], d['durum'], d['saat'], d['puan'])
                self.listeyi_yenile()

    def oyun_duzenle_dialog(self, oyun_id):
        oyunlar = database.oyunlari_getir()
        oyun = next((o for o in oyunlar if o[0] == oyun_id), None)
        if not oyun:
            return
        dialog = OyunDialog(self, oyun)
        if dialog.exec_() == QDialog.Accepted:
            d = dialog.get_data()
            if d['adi']:
                database.oyun_guncelle(oyun_id, d['adi'], d['platform'], d['tur'], d['durum'], d['saat'], d['puan'])
                self.listeyi_yenile()

    def _kart_sil_onay(self, oyun_id, oyun_adi):
        # Mevcut context'i belirle
        if self._favori_filtre:
            ctx = "favori"
        elif self._aktif_durum_filtre == "Oynanıyor":
            ctx = "oynaniyor"
        elif self._aktif_durum_filtre == "Bitti":
            ctx = "tamamlandi"
        elif self._aktif_durum_filtre == "İstek Listesi":
            ctx = "istek"
        else:
            ctx = "kutuphane"

        if ctx == "kutuphane":
            # Kütüphaneden gerçekten sil
            msg = QMessageBox(self)
            msg.setWindowTitle("Oyunu Sil")
            msg.setText(f"<b>{oyun_adi}</b> kalici olarak silinsin mi?")
            msg.setStyleSheet(f"""
                QMessageBox {{ background: {S_PANEL}; }}
                QLabel {{ color: {S_LIGHT}; font-size: 14px; }}
                QPushButton {{ background: {S_CARD}; color: {S_TEXT}; border: 1px solid {S_BORDER};
                              border-radius: 3px; padding: 6px 16px; font-weight: bold; }}
                QPushButton:hover {{ background: {S_HOVER}; }}
            """)
            btn_sil = msg.addButton("Sil", QMessageBox.DestructiveRole)
            btn_sil.setStyleSheet(f"background: {S_RED}; color: white; border: none; border-radius: 3px; padding: 6px 16px; font-weight: bold;")
            msg.addButton("Iptal", QMessageBox.RejectRole)
            msg.exec_()
            if msg.clickedButton() == btn_sil:
                database.oyun_sil(oyun_id)
                self.listeyi_yenile()
        else:
            # Listeden çıkar → kütüphaneye geri gönder
            database.kutuphaneye_gonder(oyun_id)
            self.listeyi_yenile()

    def _tablo_duzenle(self, index):
        row = index.row()
        oyun_id = self.tablo.item(row, 0).data(Qt.UserRole)
        if oyun_id:
            self._kart_detay(oyun_id)

    def _istatistik_goster(self):
        dlg = IstatistikDialog(self)
        dlg.exec_()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._gorunum == "kart" and hasattr(self, 'kart_grid'):
            QTimer.singleShot(50, self.listeyi_yenile)