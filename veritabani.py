import sqlite3
from tkinter import messagebox

def baglan():
    return sqlite3.connect("kutuphane.db")

def veritabani_olustur():
    try:
        con = baglan()
        cur = con.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS kitaplar (id INTEGER PRIMARY KEY, ad TEXT, yazar TEXT, tur TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS uyeler (id INTEGER PRIMARY KEY, ad_soyad TEXT, telefon TEXT, mail TEXT, sifre TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS odunc_takip (id INTEGER PRIMARY KEY, kitap_id INTEGER, uye_id INTEGER, alis_tarihi TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS adminler (kadi TEXT, sifre TEXT)")
        
        cur.execute("SELECT * FROM adminler WHERE kadi = 'admin'")
        if not cur.fetchone():
            cur.execute("INSERT INTO adminler (kadi, sifre) VALUES (?, ?)", ("admin", "1234"))
            con.commit()
        con.close()
    except Exception as e:
        messagebox.showerror("Hata", f"Veritabanı hatası: {e}")

def kitap_musait_mi(kitap_id):
    con = baglan(); cur = con.cursor()
    cur.execute("SELECT * FROM odunc_takip WHERE kitap_id = ?", (kitap_id,))
    sonuc = cur.fetchone(); con.close(); return sonuc is None

def kitaplari_getir_sql():
    con = baglan(); cur = con.cursor()
    cur.execute("SELECT * FROM kitaplar"); liste = cur.fetchall(); con.close(); return liste

def uye_kendi_kitaplarini_getir_sql(uye_id):
    con = baglan(); cur = con.cursor()
    sorgu = """SELECT kitaplar.ad, kitaplar.yazar, odunc_takip.alis_tarihi 
               FROM odunc_takip JOIN kitaplar ON odunc_takip.kitap_id = kitaplar.id 
               WHERE odunc_takip.uye_id = ?"""
    cur.execute(sorgu, (uye_id,)); liste = cur.fetchall(); con.close(); return liste

def uye_kayit_ol_sql(ad, tel, mail, sifre):
    try:
        con = baglan(); cur = con.cursor()
        cur.execute("SELECT * FROM uyeler WHERE mail=?", (mail,))
        if cur.fetchone():
            con.close(); messagebox.showerror("Hata", "Bu mail adresi zaten kayıtlı!"); return False
        cur.execute("INSERT INTO uyeler (ad_soyad, telefon, mail, sifre) VALUES (?, ?, ?, ?)", (ad, tel, mail, sifre))
        con.commit(); con.close(); return True
    except Exception as e:
        messagebox.showerror("Hata", f"Kayıt başarısız: {e}"); return False

def giris_kontrol_sql(kadi, sifre, mod):
    con = baglan(); cur = con.cursor()
    if mod == "member": cur.execute("SELECT * FROM uyeler WHERE mail=? AND sifre=?", (kadi, sifre))
    else: cur.execute("SELECT * FROM adminler WHERE kadi=? AND sifre=?", (kadi, sifre))
    sonuc = cur.fetchone(); con.close(); return sonuc

def kitap_ekle_sql(ad, yazar, tur):
    con = baglan(); cur = con.cursor()
    cur.execute("INSERT INTO kitaplar (ad, yazar, tur) VALUES (?, ?, ?)", (ad, yazar, tur))
    con.commit(); con.close()

def kitap_sil_sql(id_num):
    con = baglan(); cur = con.cursor()
    cur.execute("DELETE FROM kitaplar WHERE id=?", (id_num,)); con.commit(); con.close()

def uyeleri_getir_sql():
    con = baglan(); cur = con.cursor()
    cur.execute("SELECT * FROM uyeler"); liste = cur.fetchall(); con.close(); return liste

def uye_sil_sql(id_num):
    con = baglan(); cur = con.cursor()
    cur.execute("DELETE FROM uyeler WHERE id=?", (id_num,)); con.commit(); con.close()

def uye_uzerinde_kitap_var_mi(uid):
    con = baglan(); cur = con.cursor()
    cur.execute("SELECT * FROM odunc_takip WHERE uye_id=?", (uid,))
    res = cur.fetchone(); con.close(); return res is not None

def odunc_ver_sql(kid, uid, tarih):
    con = baglan(); cur = con.cursor()
    cur.execute("INSERT INTO odunc_takip (kitap_id, uye_id, alis_tarihi) VALUES (?,?,?)", (kid, uid, tarih))
    con.commit(); con.close()

def iade_al_sql(oid):
    con = baglan(); cur = con.cursor()
    cur.execute("DELETE FROM odunc_takip WHERE id=?", (oid,)); con.commit(); con.close()

def odunc_listesi_getir_sql():
    con = baglan(); cur = con.cursor()
    cur.execute("SELECT odunc_takip.id, kitaplar.ad, uyeler.ad_soyad, odunc_takip.alis_tarihi, uyeler.mail FROM odunc_takip JOIN kitaplar ON odunc_takip.kitap_id = kitaplar.id JOIN uyeler ON odunc_takip.uye_id = uyeler.id")
    res = cur.fetchall(); con.close(); return res