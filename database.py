import sqlite3

DB_PATH = "oyunlar.db"

def veritabanini_kur():
    baglanti = sqlite3.connect(DB_PATH)
    cursor = baglanti.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS oyunlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            oyun_adi TEXT NOT NULL,
            platform TEXT NOT NULL,
            tur TEXT,
            durum TEXT,
            saat INTEGER DEFAULT 0,
            puan INTEGER DEFAULT 0,
            kapak_renk TEXT DEFAULT '#1b2838',
            favori INTEGER DEFAULT 0
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS kullanicilar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kullanici_adi TEXT UNIQUE NOT NULL,
            e_posta TEXT NOT NULL,
            sifre TEXT NOT NULL
        )
    """)

    # --- MİGRATİON: Eksik kolonları ekle ---
    kul_kolonlar = [row[1] for row in cursor.execute("PRAGMA table_info(kullanicilar)").fetchall()]
    if "e_posta" not in kul_kolonlar:
        cursor.execute("ALTER TABLE kullanicilar ADD COLUMN e_posta TEXT NOT NULL DEFAULT ''")
    if "sifre" not in kul_kolonlar:
        cursor.execute("ALTER TABLE kullanicilar ADD COLUMN sifre TEXT NOT NULL DEFAULT ''")

    oyun_kolonlar = [row[1] for row in cursor.execute("PRAGMA table_info(oyunlar)").fetchall()]
    if "kapak_renk" not in oyun_kolonlar:
        cursor.execute("ALTER TABLE oyunlar ADD COLUMN kapak_renk TEXT DEFAULT '#1b2838'")
    if "saat" not in oyun_kolonlar:
        cursor.execute("ALTER TABLE oyunlar ADD COLUMN saat INTEGER DEFAULT 0")
    if "puan" not in oyun_kolonlar:
        cursor.execute("ALTER TABLE oyunlar ADD COLUMN puan INTEGER DEFAULT 0")
    if "favori" not in oyun_kolonlar:
        cursor.execute("ALTER TABLE oyunlar ADD COLUMN favori INTEGER DEFAULT 0")
    # Eski kayıtlarda durum NULL veya boşsa Kütüphane yap
    cursor.execute("UPDATE oyunlar SET durum='Kütüphane' WHERE durum IS NULL OR durum=''")
    # favori=1 ama durum hâlâ Kütüphane olanları Favoriler'e taşı
    cursor.execute("UPDATE oyunlar SET durum='Favoriler' WHERE favori=1 AND durum='Kütüphane'")
    # ----------------------------------------

    cursor.execute("SELECT COUNT(*) FROM kullanicilar WHERE kullanici_adi = '202407125011'")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO kullanicilar (kullanici_adi, e_posta, sifre) VALUES (?, ?, ?)",
                       ("202407125011", "sudenazer@dogus.edu.tr", "1234"))

    # Varsayılan oyunlar — sadece DB tamamen boşsa eklenir
    cursor.execute("SELECT COUNT(*) FROM oyunlar")
    if cursor.fetchone()[0] == 0:
        varsayilan_oyunlar = [
            # (oyun_adi, platform, tur, durum, saat, puan, kapak_renk, favori)
            ("The Witcher 3",         "Steam",        "RPG",          "Bitti",         148, 10, "#1a3a2a", 1),
            ("Red Dead Redemption 2", "Steam",        "Aksiyon",      "Bitti",         112,  9, "#3a1b1b", 1),
            ("Elden Ring",            "Steam",        "RPG",          "Oynanıyor",      67,  9, "#2a1b3d", 0),
            ("God of War",            "PlayStation",  "Aksiyon",      "Bitti",          35,  10,"#1b2a4a", 1),
            ("Cyberpunk 2077",        "Steam",        "RPG",          "Oynanıyor",      54,  8, "#1b1b3a", 0),
            ("Hollow Knight",         "Steam",        "Indie",        "Bitti",          42,  9, "#1a2a3a", 0),
            ("Hades",                 "Epic Games",   "Aksiyon",      "Oynanıyor",      38,  9, "#3a1b2a", 0),
            ("Minecraft",             "Xbox",         "Simulasyon",   "Oynanıyor",     200,  8, "#1a3a1a", 0),
            ("GTA V",                 "Steam",        "Aksiyon",      "Bitti",         130,  7, "#2a2a1b", 0),
            ("Zelda: Tears of Kingdom","Nintendo",    "Macera",       "Oynanıyor",      45,  9, "#1b3a3a", 1),
            ("Horizon Forbidden West","PlayStation",  "Aksiyon",      "İstek Listesi",   0,  0, "#1b2a3a", 0),
            ("Baldur's Gate 3",       "Steam",        "RPG",          "İstek Listesi",   0,  0, "#2a1a3a", 0),
            ("FIFA 24",               "PlayStation",  "Spor/Yaris",   "İstek Listesi",   0,  0, "#1a3a2a", 0),
            ("Among Us",              "Epic Games",   "Indie",        "Bitti",          15,  6, "#3a2a1b", 0),
            ("Stardew Valley",        "Steam",        "Simulasyon",   "İstek Listesi",   0,  0, "#1b3a2a", 0),
        ]
        for o in varsayilan_oyunlar:
            cursor.execute(
                "INSERT INTO oyunlar (oyun_adi, platform, tur, durum, saat, puan, kapak_renk, favori) VALUES (?,?,?,?,?,?,?,?)",
                o
            )

    baglanti.commit()
    baglanti.close()

def kullanici_ekle(kullanici_adi, e_posta, sifre):
    try:
        baglanti = sqlite3.connect(DB_PATH)
        cursor = baglanti.cursor()
        cursor.execute("INSERT INTO kullanicilar (kullanici_adi, e_posta, sifre) VALUES (?, ?, ?)",
                       (kullanici_adi, e_posta, sifre))
        baglanti.commit()
        baglanti.close()
        return True
    except sqlite3.IntegrityError:
        return False

def kullanici_kontrol(kullanici_adi, sifre):
    baglanti = sqlite3.connect(DB_PATH)
    cursor = baglanti.cursor()
    cursor.execute("SELECT * FROM kullanicilar WHERE kullanici_adi = ? AND sifre = ?", (kullanici_adi, sifre))
    kullanici = cursor.fetchone()
    baglanti.close()
    return kullanici is not None

def oyun_ekle(oyun_adi, platform, tur, durum="Kütüphane", saat=0, puan=0):
    import random
    renkler = ['#1b2a4a','#2a1b3d','#1a3a2a','#3a1b1b','#1b3a3a','#2a2a1b','#1b1b3a','#3a2a1b']
    renk = random.choice(renkler)
    baglanti = sqlite3.connect(DB_PATH)
    cursor = baglanti.cursor()
    cursor.execute(
        "INSERT INTO oyunlar (oyun_adi, platform, tur, durum, saat, puan, kapak_renk, favori) VALUES (?, ?, ?, ?, ?, ?, ?, 0)",
        (oyun_adi, platform, tur, durum, saat, puan, renk)
    )
    baglanti.commit()
    baglanti.close()

def oyunlari_getir(arama_metni="", platform_filtre="", durum_filtre="", favori_filtre=False):
    baglanti = sqlite3.connect(DB_PATH)
    cursor = baglanti.cursor()
    sorgu = "SELECT * FROM oyunlar WHERE 1=1"
    parametreler = []
    if arama_metni:
        sorgu += " AND oyun_adi LIKE ?"
        parametreler.append('%' + arama_metni + '%')
    if platform_filtre and platform_filtre != "Tümü":
        sorgu += " AND platform = ?"
        parametreler.append(platform_filtre)
    if favori_filtre:
        sorgu += " AND favori = 1"
    elif durum_filtre and durum_filtre != "Tümü":
        sorgu += " AND durum = ?"
        parametreler.append(durum_filtre)
    else:
        # Kütüphane: sadece Kütüphane durumundaki oyunlar
        sorgu += " AND durum = 'Kütüphane'"
    sorgu += " ORDER BY oyun_adi"
    cursor.execute(sorgu, parametreler)
    veriler = cursor.fetchall()
    baglanti.close()
    return veriler

def oyun_guncelle(oyun_id, oyun_adi, platform, tur, durum, saat=0, puan=0):
    baglanti = sqlite3.connect(DB_PATH)
    cursor = baglanti.cursor()
    cursor.execute(
        "UPDATE oyunlar SET oyun_adi=?, platform=?, tur=?, durum=?, saat=?, puan=? WHERE id=?",
        (oyun_adi, platform, tur, durum, saat, puan, oyun_id)
    )
    baglanti.commit()
    baglanti.close()

def favori_toggle(oyun_id):
    baglanti = sqlite3.connect(DB_PATH)
    cursor = baglanti.cursor()
    cursor.execute("SELECT favori, durum FROM oyunlar WHERE id=?", (oyun_id,))
    row = cursor.fetchone()
    if not row:
        baglanti.close()
        return 0
    mevcut_favori, mevcut_durum = row
    yeni_favori = 0 if mevcut_favori else 1
    # Durum güncelleme: sadece Kütüphane ↔ Favoriler arasında geçiş yap
    if yeni_favori == 1 and mevcut_durum == "Kütüphane":
        yeni_durum = "Favoriler"
    elif yeni_favori == 0 and mevcut_durum == "Favoriler":
        yeni_durum = "Kütüphane"
    else:
        yeni_durum = mevcut_durum  # Oynanıyor/Bitti/İstek listesindeyken sadece flag değişir
    cursor.execute("UPDATE oyunlar SET favori=?, durum=? WHERE id=?", (yeni_favori, yeni_durum, oyun_id))
    baglanti.commit()
    baglanti.close()
    return yeni_favori

def durum_guncelle(oyun_id, yeni_durum):
    baglanti = sqlite3.connect(DB_PATH)
    cursor = baglanti.cursor()
    cursor.execute("UPDATE oyunlar SET durum=? WHERE id=?", (yeni_durum, oyun_id))
    baglanti.commit()
    baglanti.close()

def kutuphaneye_gonder(oyun_id):
    """Oyunu listeden kütüphaneye geri gönderir (silmez)."""
    baglanti = sqlite3.connect(DB_PATH)
    cursor = baglanti.cursor()
    cursor.execute("UPDATE oyunlar SET durum='Kütüphane', favori=0 WHERE id=?", (oyun_id,))
    baglanti.commit()
    baglanti.close()

def oyun_sil(oyun_id):
    baglanti = sqlite3.connect(DB_PATH)
    cursor = baglanti.cursor()
    cursor.execute("DELETE FROM oyunlar WHERE id=?", (oyun_id,))
    baglanti.commit()
    baglanti.close()

def istatistik_getir():
    baglanti = sqlite3.connect(DB_PATH)
    cursor = baglanti.cursor()
    cursor.execute("SELECT COUNT(*) FROM oyunlar")
    toplam = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM oyunlar WHERE durum='Oynanıyor'")
    oynanan = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM oyunlar WHERE durum='Bitti'")
    biten = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM oyunlar WHERE durum='İstek Listesi'")
    istek = cursor.fetchone()[0]
    cursor.execute("SELECT SUM(saat) FROM oyunlar")
    toplam_saat = cursor.fetchone()[0] or 0
    cursor.execute("SELECT COUNT(*) FROM oyunlar WHERE favori=1")
    favori = cursor.fetchone()[0]
    # Türe göre dağılım
    cursor.execute("SELECT tur, COUNT(*) FROM oyunlar WHERE tur IS NOT NULL GROUP BY tur ORDER BY COUNT(*) DESC")
    tur_dagilim = cursor.fetchall()
    # Platforma göre dağılım
    cursor.execute("SELECT platform, COUNT(*) FROM oyunlar GROUP BY platform ORDER BY COUNT(*) DESC")
    plat_dagilim = cursor.fetchall()
    baglanti.close()
    return {
        "toplam": toplam, "oynanan": oynanan, "biten": biten,
        "istek": istek, "toplam_saat": toplam_saat,
        "favori": favori, "tur_dagilim": tur_dagilim, "plat_dagilim": plat_dagilim
    }