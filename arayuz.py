import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# Kendi yazdığımız modülleri dahil ediyoruz
from ayarlar import ODUNC_SURESI
from yardimcilar import tr_upper, kilitle, placeholder_ekle, telefon_kontrol, tam_ekran_yap, ortala
from veritabani import (kitap_musait_mi, kitaplari_getir_sql, uye_kendi_kitaplarini_getir_sql, 
                        uye_kayit_ol_sql, giris_kontrol_sql, kitap_ekle_sql, kitap_sil_sql, 
                        uyeleri_getir_sql, uye_sil_sql, uye_uzerinde_kitap_var_mi, 
                        odunc_ver_sql, iade_al_sql, odunc_listesi_getir_sql)

root = None # Uygulamanın ana penceresini globalde tutuyoruz

# ========================================================
#                 MİSAFİR EKRANI
# ========================================================
def misafir_ekrani():
    global root
    root.withdraw()
    mis_win = tk.Toplevel()
    mis_win.title("Misafir Girişi")
    tam_ekran_yap(mis_win)

    def geri_don():
        mis_win.destroy(); root.deiconify(); 
        try: root.state('zoomed')
        except: pass

    frm_head = tk.Frame(mis_win, bg="#FF9800", pady=15)
    frm_head.pack(fill="x")
    tk.Label(frm_head, text="MİSAFİR ERİŞİMİ", font=("Segoe UI", 16, "bold"), bg="#FF9800", fg="white").pack(side="left", padx=20)
    tk.Button(frm_head, text="ANA MENÜYE DÖN", command=geri_don, bg="white", fg="black", font=("Segoe UI", 10, "bold"), relief="flat").pack(side="right", padx=20)

    frm_ara = tk.Frame(mis_win, pady=15, padx=20)
    frm_ara.pack(fill="x")
    tk.Label(frm_ara, text="🔍 Arama:", font=("Segoe UI", 12)).pack(side="left")
    ent_ara = ttk.Entry(frm_ara, font=("Segoe UI", 12)); ent_ara.pack(side="left", fill="x", expand=True, padx=15)
    placeholder_ekle(ent_ara, "Kitap İsmi veya Yazar Giriniz...")

    cols = ("ID", "Kitap Adı", "Yazar", "Tür", "Durum")
    tree = ttk.Treeview(mis_win, columns=cols, show="headings")
    
    tree.column("ID", width=60, minwidth=60, anchor="center", stretch=False)
    tree.column("Kitap Adı", width=450, minwidth=450, anchor="w", stretch=False)
    tree.column("Yazar", width=300, minwidth=300, anchor="w", stretch=False)
    tree.column("Tür", width=200, minwidth=200, anchor="center", stretch=False)
    tree.column("Durum", width=150, minwidth=150, anchor="center", stretch=False)
    
    for col in cols: tree.heading(col, text=col)
    
    scrol = ttk.Scrollbar(mis_win, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrol.set); scrol.pack(side="right", fill="y")
    tree.pack(fill="both", expand=True, padx=20, pady=10)
    tree.tag_configure("dolu", foreground="red"); tree.tag_configure("bos", foreground="green")
    kilitle(tree) 

    def yukle(filtre=""):
        tree.delete(*tree.get_children())
        if filtre == "KİTAP İSMİ VEYA YAZAR GİRİNİZ...": filtre = ""
        for b in kitaplari_getir_sql():
            musait = kitap_musait_mi(b[0])
            durum_txt = "RAFTA" if musait else "EMANETTE"
            tag = "bos" if musait else "dolu"
            if filtre in tr_upper(b[1]) or filtre in tr_upper(b[2]):
                tree.insert("", "end", values=(b[0], b[1], b[2], b[3], durum_txt), tags=(tag,))

    ent_ara.bind("<KeyRelease>", lambda e: yukle(tr_upper(ent_ara.get()))); yukle()
    mis_win.protocol("WM_DELETE_WINDOW", geri_don)

# ========================================================
#                 ÜYE PANELİ
# ========================================================
def uye_paneli_ac(uye_bilgisi):
    global root
    root.withdraw()
    uye_win = tk.Toplevel()
    uye_win.title(f"Kütüphane - {uye_bilgisi[1]}")
    tam_ekran_yap(uye_win)
    
    frm_header = tk.Frame(uye_win, bg="#2E7D32", pady=15)
    frm_header.pack(fill="x")
    tk.Label(frm_header, text=f"Hoşgeldin, {uye_bilgisi[1]}", font=("Segoe UI", 18, "bold"), bg="#2E7D32", fg="white").pack(side="left", padx=20)
    tk.Button(frm_header, text="GÜVENLİ ÇIKIŞ", command=lambda: [uye_win.destroy(), root.deiconify(), root.state('zoomed')], bg="#c62828", fg="white", font=("Segoe UI", 10, "bold"), relief="flat").pack(side="right", padx=20)

    paned = tk.PanedWindow(uye_win, orient=tk.HORIZONTAL, sashwidth=8, bg="#ddd")
    paned.pack(fill="both", expand=True, padx=10, pady=10)

    frm_sol = ttk.LabelFrame(paned, text="📚 Kütüphane Kataloğu")
    paned.add(frm_sol, width=900)

    frm_ara = tk.Frame(frm_sol, pady=5); frm_ara.pack(fill="x", padx=5)
    tk.Label(frm_ara, text="🔍 Ara:", font=("Segoe UI", 11)).pack(side="left")
    ent_ara = ttk.Entry(frm_ara, font=("Segoe UI", 11)); ent_ara.pack(side="left", fill="x", expand=True, padx=5)
    placeholder_ekle(ent_ara, "Kitap İsmi Giriniz...")

    tree = ttk.Treeview(frm_sol, columns=("ID", "Ad", "Yazar", "Tür", "Durum"), show="headings")
    tree.column("ID", width=50, minwidth=50, anchor="center", stretch=False)
    tree.column("Ad", width=350, minwidth=350, anchor="w", stretch=False)
    tree.column("Yazar", width=250, minwidth=250, anchor="w", stretch=False)
    tree.column("Tür", width=150, minwidth=150, anchor="center", stretch=False)
    tree.column("Durum", width=100, minwidth=100, anchor="center", stretch=False)
    
    for c in ("ID", "Ad", "Yazar", "Tür", "Durum"): tree.heading(c, text=c)
    tree.pack(fill="both", expand=True, pady=5)
    tree.tag_configure("dolu", foreground="red"); tree.tag_configure("bos", foreground="green")
    kilitle(tree)

    def k_yukle(filtre=""):
        tree.delete(*tree.get_children())
        if filtre == "KİTAP İSMİ GİRİNİZ...": filtre = ""
        for b in kitaplari_getir_sql():
            if filtre in tr_upper(b[1]) or filtre in tr_upper(b[2]):
                mus = kitap_musait_mi(b[0])
                durum = "RAFTA" if mus else "EMANETTE"
                tree.insert("", "end", values=(b[0], b[1], b[2], b[3], durum), tags=("bos" if mus else "dolu",))
            
    ent_ara.bind("<KeyRelease>", lambda e: k_yukle(tr_upper(ent_ara.get()))); k_yukle()

    frm_sag = ttk.LabelFrame(paned, text="📖 Üzerimdeki Kitaplar")
    paned.add(frm_sag)
    
    tree2 = ttk.Treeview(frm_sag, columns=("Kitap", "Yazar", "Durum"), show="headings")
    tree2.column("Kitap", width=250, minwidth=250, anchor="w", stretch=False)
    tree2.column("Yazar", width=150, minwidth=150, anchor="w", stretch=False)
    tree2.column("Durum", width=200, minwidth=200, anchor="center", stretch=False)
    
    for c in ("Kitap", "Yazar", "Durum"): tree2.heading(c, text=c)
    tree2.pack(fill="both", expand=True, pady=5)
    kilitle(tree2)
    
    for b in uye_kendi_kitaplarini_getir_sql(uye_bilgisi[0]):
        try:
            alis = datetime.strptime(b[2], "%d.%m.%Y"); gun = (datetime.now() - alis).days; kalan = ODUNC_SURESI - gun
            durum = f"{kalan} gün kaldı" if kalan >= 0 else "GECİKTİ!"
        except: durum = "-"
        tree2.insert("", "end", values=(b[0], b[1], durum))

# ========================================================
#                 ADMİN PANELİ
# ========================================================
def admin_paneli_ac():
    global root
    root.withdraw()
    adm_win = tk.Toplevel()
    adm_win.title("Yönetici Paneli")
    tam_ekran_yap(adm_win)

    s = ttk.Style()
    s.configure('TNotebook.Tab', font=('Segoe UI', 12, 'bold'), padding=[20, 10])

    notebook = ttk.Notebook(adm_win)
    notebook.pack(fill="both", expand=True, padx=20, pady=20)
    
    reg_digit = adm_win.register(telefon_kontrol)

    # --- TAB 1: KİTAPLAR ---
    t1 = tk.Frame(notebook); notebook.add(t1, text=" 📚 KİTAP İŞLEMLERİ ")
    
    f1 = tk.Frame(t1, padx=20, pady=20); f1.pack(side="left", fill="y")
    tk.Label(f1, text="YENİ KİTAP EKLE", font=("Segoe UI", 14, "bold"), fg="#1565C0").pack(pady=(0,20))
    lfont = ("Segoe UI", 11); efont = ("Segoe UI", 11)
    
    tk.Label(f1, text="Kitap Adı:", font=lfont).pack(anchor="w"); e_ka = ttk.Entry(f1, width=35, font=efont); e_ka.pack(pady=5)
    tk.Label(f1, text="Yazar:", font=lfont).pack(anchor="w"); e_ky = ttk.Entry(f1, width=35, font=efont); e_ky.pack(pady=5)
    tk.Label(f1, text="Türü:", font=lfont).pack(anchor="w"); e_kt = ttk.Entry(f1, width=35, font=efont); e_kt.pack(pady=5)

    f2 = tk.Frame(t1); f2.pack(side="right", fill="both", expand=True, padx=20, pady=20)
    tk.Label(f2, text="Kitap Ara:", font=lfont).pack(anchor="w")
    e_kara = ttk.Entry(f2, font=efont); e_kara.pack(fill="x", pady=5)
    placeholder_ekle(e_kara, "Kitap Ara...")

    tree_k = ttk.Treeview(f2, columns=("ID","Ad","Yazar","Tür","Durum"), show="headings")
    tree_k.column("ID", width=50, minwidth=50, anchor="center", stretch=False)
    tree_k.column("Ad", width=350, minwidth=350, anchor="w", stretch=False)
    tree_k.column("Yazar", width=250, minwidth=250, anchor="w", stretch=False)
    tree_k.column("Tür", width=150, minwidth=150, anchor="center", stretch=False)
    tree_k.column("Durum", width=120, minwidth=120, anchor="center", stretch=False)
    
    for c in ("ID","Ad","Yazar","Tür","Durum"): tree_k.heading(c, text=c)
    tree_k.pack(fill="both", expand=True)
    tree_k.tag_configure("dolu", background="#FFEBEE"); tree_k.tag_configure("bos", background="white")
    kilitle(tree_k)

    def kyukle(filtre=""):
        tree_k.delete(*tree_k.get_children())
        if filtre == "KİTAP ARA...": filtre = ""
        for b in kitaplari_getir_sql():
            if filtre in tr_upper(b[1]) or filtre in tr_upper(b[2]):
                mus = kitap_musait_mi(b[0])
                durum = "RAFTA" if mus else "EMANETTE"
                tree_k.insert("", "end", values=(b[0], b[1], b[2], b[3], durum), tags=("bos" if mus else "dolu",))

    def kekle():
        ad, yaz, tur = tr_upper(e_ka.get()), tr_upper(e_ky.get()), tr_upper(e_kt.get())
        if not ad or not yaz or not tur: messagebox.showwarning("Eksik", "Doldur!"); return
        kitap_ekle_sql(ad, yaz, tur)
        e_ka.delete(0,tk.END); e_ky.delete(0,tk.END); e_kt.delete(0,tk.END); kyukle()
        messagebox.showinfo("OK", "Kitap Eklendi")
    
    def ksil():
        sel = tree_k.selection()
        if not sel: return
        item = tree_k.item(sel[0])['values']
        if not kitap_musait_mi(item[0]): messagebox.showerror("Hata", "Emanette!"); return
        if messagebox.askyesno("Sil", "Silinsin mi?"):
            kitap_sil_sql(item[0]); kyukle()

    tk.Button(f1, text="KİTABI KAYDET", command=kekle, bg="#4CAF50", fg="white", font=("Segoe UI", 11, "bold"), height=2).pack(pady=20, fill="x")
    tk.Button(f2, text="SEÇİLİ KİTABI SİL", command=ksil, bg="#D32F2F", fg="white", font=("Segoe UI", 10, "bold")).pack(pady=5, fill="x")
    e_kara.bind("<KeyRelease>", lambda e: kyukle(tr_upper(e_kara.get()))); kyukle()

    # --- TAB 2: ÜYELER ---
    t2 = tk.Frame(notebook); notebook.add(t2, text=" 👤 ÜYE İŞLEMLERİ ")
    
    f3 = tk.Frame(t2, padx=20, pady=20); f3.pack(side="left", fill="y")
    tk.Label(f3, text="YENİ ÜYE EKLE", font=("Segoe UI", 14, "bold"), fg="#1565C0").pack(pady=(0,20))
    e_ua = ttk.Entry(f3, width=35, font=efont)
    e_ut = ttk.Entry(f3, width=35, font=efont, validate="key", validatecommand=(reg_digit, '%P'))
    e_um = ttk.Entry(f3, width=35, font=efont)
    e_upass = ttk.Entry(f3, width=35, font=efont, show="*")
    
    for txt, ent in [("Ad Soyad:", e_ua), ("Telefon (05...):", e_ut), ("Mail:", e_um), ("Şifre:", e_upass)]:
        tk.Label(f3, text=txt, font=lfont).pack(anchor="w"); ent.pack(pady=5)

    f4 = tk.Frame(t2); f4.pack(side="right", fill="both", expand=True, padx=20, pady=20)
    tk.Label(f4, text="Üye Ara:", font=lfont).pack(anchor="w")
    e_uara = ttk.Entry(f4, font=efont); e_uara.pack(fill="x", pady=5)
    placeholder_ekle(e_uara, "Üye Ara...")

    tree_u = ttk.Treeview(f4, columns=("ID","Ad","Tel","Mail"), show="headings")
    tree_u.column("ID", width=50, minwidth=50, anchor="center", stretch=False)
    tree_u.column("Ad", width=300, minwidth=300, anchor="w", stretch=False)
    tree_u.column("Tel", width=150, minwidth=150, anchor="center", stretch=False)
    tree_u.column("Mail", width=300, minwidth=300, anchor="w", stretch=False)
    
    for c in ("ID","Ad","Tel","Mail"): tree_u.heading(c, text=c)
    tree_u.pack(fill="both", expand=True)
    kilitle(tree_u)

    def uyukle(filtre=""):
        tree_u.delete(*tree_u.get_children())
        if filtre == "ÜYE ARA...": filtre = ""
        for r in uyeleri_getir_sql():
            if filtre in tr_upper(r[1]): tree_u.insert("", "end", values=(r[0], r[1], r[2], r[3]))

    def uekle():
        ad, tel, mail, pas = tr_upper(e_ua.get().strip()), e_ut.get().strip(), e_um.get().strip(), e_upass.get()
        if not ad or not tel or not mail or not pas: messagebox.showwarning("Eksik", "Tüm alanları doldurun!"); return
        if len(tel) != 11 or not tel.startswith("0"): messagebox.showerror("Hata", "Telefon 11 hane olmalı ve 0 ile başlamalı!"); return
        if "@" not in mail: messagebox.showerror("Hata", "Geçersiz Mail Adresi!"); return

        if uye_kayit_ol_sql(ad, tel, mail, pas):
            e_ua.delete(0,tk.END); e_ut.delete(0,tk.END); e_um.delete(0,tk.END); e_upass.delete(0,tk.END)
            messagebox.showinfo("OK", "Üye Başarıyla Eklendi"); uyukle()
    
    def usil():
        sel = tree_u.selection()
        if not sel: return
        uid = tree_u.item(sel[0])['values'][0]
        if uye_uzerinde_kitap_var_mi(uid): messagebox.showerror("Hata", "Bu üyenin üzerinde kitap var!"); return
        if messagebox.askyesno("Sil", "Silinsin mi?"): uye_sil_sql(uid); uyukle()

    tk.Button(f3, text="ÜYEYİ KAYDET", command=uekle, bg="#4CAF50", fg="white", font=("Segoe UI", 11, "bold"), height=2).pack(pady=20, fill="x")
    tk.Button(f4, text="SEÇİLİ ÜYEYİ SİL", command=usil, bg="#D32F2F", fg="white", font=("Segoe UI", 10, "bold")).pack(pady=5, fill="x")
    e_uara.bind("<KeyRelease>", lambda e: uyukle(tr_upper(e_uara.get()))); uyukle()

    # --- TAB 3: ÖDÜNÇ ---
    t3 = tk.Frame(notebook); notebook.add(t3, text=" 🔄 ÖDÜNÇ / İADE ")
    
    p1 = tk.Frame(t3, padx=10, pady=10); p1.pack(side="left", fill="both", expand=True)
    p2 = tk.Frame(t3, padx=10, pady=10); p2.pack(side="left", fill="both", expand=True)
    p3 = tk.Frame(t3, padx=10, pady=10); p3.pack(side="left", fill="both", expand=True)
    
    tk.Label(p1, text="1. KİTAP SEÇ", font=("Segoe UI", 12, "bold")).pack()
    ek = ttk.Entry(p1); ek.pack(fill="x")
    placeholder_ekle(ek, "Kitap İsmi Giriniz...")
    
    tk_list = ttk.Treeview(p1, columns=("ID","Ad","D"), show="headings")
    tk_list.column("ID", width=30, minwidth=30, anchor="center", stretch=False)
    tk_list.column("Ad", width=200, minwidth=200, anchor="w", stretch=False)
    tk_list.column("D", width=80, minwidth=80, anchor="center", stretch=False)
    
    tk_list.heading("ID",text="ID"); tk_list.heading("Ad",text="Kitap"); tk_list.heading("D",text="Durum")
    tk_list.pack(fill="both", expand=True)
    tk_list.tag_configure("red", foreground="red")
    kilitle(tk_list)
    
    tk.Label(p2, text="2. ÜYE SEÇ", font=("Segoe UI", 12, "bold")).pack()
    eu = ttk.Entry(p2); eu.pack(fill="x")
    placeholder_ekle(eu, "Üye İsmi Giriniz...")
    
    tu_list = ttk.Treeview(p2, columns=("ID","Ad","Mail"), show="headings")
    tu_list.column("ID", width=30, minwidth=30, anchor="center", stretch=False)
    tu_list.column("Ad", width=150, minwidth=150, anchor="w", stretch=False)
    tu_list.column("Mail", width=180, minwidth=180, anchor="w", stretch=False)
    
    tu_list.heading("ID",text="ID"); tu_list.heading("Ad",text="Ad Soyad"); tu_list.heading("Mail",text="Mail")
    tu_list.pack(fill="both", expand=True)
    kilitle(tu_list)

    tk.Label(p3, text="3. İŞLEM & TAKİP", font=("Segoe UI", 12, "bold")).pack()
    to_list = ttk.Treeview(p3, columns=("ID","Kitap","Üye","Tarih_Durum"), show="headings")
    to_list.column("ID", width=30, minwidth=30, anchor="center", stretch=False)
    to_list.column("Kitap", width=150, minwidth=150, anchor="w", stretch=False)
    to_list.column("Üye", width=150, minwidth=150, anchor="w", stretch=False)
    to_list.column("Tarih_Durum", width=250, minwidth=250, anchor="w", stretch=False)
    
    to_list.heading("ID",text="ID"); to_list.heading("Kitap",text="Kitap"); to_list.heading("Üye",text="Üye"); to_list.heading("Tarih_Durum",text="Durum")
    to_list.pack(fill="both", expand=True)
    kilitle(to_list)

    def oyukle():
        tk_list.delete(*tk_list.get_children())
        arama_k = tr_upper(ek.get())
        if arama_k == "KİTAP İSMİ GİRİNİZ...": arama_k = ""
        for b in kitaplari_getir_sql():
            if arama_k in tr_upper(b[1]):
                mus = kitap_musait_mi(b[0])
                drm = "RAFTA" if mus else "EMANETTE"
                tag = "" if mus else "red"
                tk_list.insert("", "end", values=(b[0], b[1], drm), tags=(tag,))
        
        tu_list.delete(*tu_list.get_children())
        arama_u = tr_upper(eu.get())
        if arama_u == "ÜYE İSMİ GİRİNİZ...": arama_u = ""
        for u in uyeleri_getir_sql():
            if arama_u in tr_upper(u[1]): 
                tu_list.insert("", "end", values=(u[0], u[1], u[3]))
                
        to_list.delete(*to_list.get_children())
        for r in odunc_listesi_getir_sql(): 
            try:
                alis = datetime.strptime(r[3], "%d.%m.%Y"); fark = (datetime.now() - alis).days; kalan = ODUNC_SURESI - fark
                durum_str = f"{r[3]} ({kalan} gün kaldı)" if kalan >= 0 else f"{r[3]} ({abs(kalan)} gün GECİKTİ!)"
            except: durum_str = r[3]
            to_list.insert("", "end", values=(r[0], r[1], f"{r[2]} ({r[4]})", durum_str))

    def ver():
        sel_k, sel_u = tk_list.selection(), tu_list.selection()
        if not sel_k or not sel_u: messagebox.showwarning("Hata", "Lütfen bir Kitap ve bir Üye seçin!"); return
        kid = tk_list.item(sel_k[0])['values'][0]; uid = tu_list.item(sel_u[0])['values'][0]
        if not kitap_musait_mi(kid): messagebox.showerror("Hata", "Bu kitap zaten EMANETTE!"); return
        odunc_ver_sql(kid, uid, datetime.now().strftime("%d.%m.%Y")); oyukle(); messagebox.showinfo("OK", "Kitap Verildi")

    def al():
        sel = to_list.selection()
        if not sel: return
        oid = to_list.item(sel[0])['values'][0]
        iade_al_sql(oid); oyukle(); messagebox.showinfo("OK", "İade Alındı")

    ek.bind("<KeyRelease>", lambda e: oyukle()); eu.bind("<KeyRelease>", lambda e: oyukle())
    tk.Button(p3, text="ÖDÜNÇ VER", command=ver, bg="#4CAF50", fg="white", font=("Segoe UI", 10, "bold")).pack(fill="x", pady=5)
    tk.Button(p3, text="İADE AL (SİL)", command=al, bg="#FF9800", fg="white", font=("Segoe UI", 10, "bold")).pack(fill="x", pady=5)
    
    oyukle()
    
    tk.Button(adm_win, text="ÇIKIŞ YAP", command=lambda: [adm_win.destroy(), root.deiconify(), root.state('zoomed')], bg="#D32F2F", fg="white", font=("Segoe UI", 10, "bold")).pack(side="bottom", fill="x")


# ========================================================
#                 ANA GİRİŞ
# ========================================================
def giris_ekrani():
    global root
    root = tk.Tk(); root.title("Kütüphane Giriş"); tam_ekran_yap(root)
    
    main_frame = tk.Frame(root); main_frame.place(relx=0.5, rely=0.5, anchor="center")
    tk.Label(main_frame, text="📚", font=("Segoe UI", 80)).pack(pady=(0, 20))
    tk.Label(main_frame, text="KÜTÜPHANE OTOMASYONU", font=("Segoe UI", 24, "bold"), fg="#333").pack(pady=(0, 30))

    frm_tabs = tk.Frame(main_frame); frm_tabs.pack(fill="x", padx=10, pady=10)
    mode = "member"

    def switch(m):
        nonlocal mode; mode = m
        e_kadi.delete(0, tk.END); e_sifre.delete(0, tk.END)
        if m == "member":
            btn_uye.config(bg="#4CAF50", fg="white", relief="sunken")
            btn_adm.config(bg="#f0f0f0", fg="black", relief="raised")
            lbl_kadi.config(text="E-Posta Adresi:")
            btn_giris.config(text="ÜYE GİRİŞİ", bg="#4CAF50")
            lbl_kayit.pack(pady=10)
        else:
            btn_adm.config(bg="#D32F2F", fg="white", relief="sunken")
            btn_uye.config(bg="#f0f0f0", fg="black", relief="raised")
            lbl_kadi.config(text="Kullanıcı Adı:")
            btn_giris.config(text="ADMİN GİRİŞİ", bg="#D32F2F")
            lbl_kayit.pack_forget()

    btn_uye = tk.Button(frm_tabs, text="ÜYE", font=("Segoe UI", 12, "bold"), width=15, command=lambda: switch("member"))
    btn_uye.pack(side="left", padx=5)
    btn_adm = tk.Button(frm_tabs, text="ADMİN", font=("Segoe UI", 12, "bold"), width=15, command=lambda: switch("admin"))
    btn_adm.pack(side="left", padx=5)

    frm_input = tk.Frame(main_frame, pady=20); frm_input.pack(fill="x")
    lbl_kadi = tk.Label(frm_input, text="E-Posta Adresi:", font=("Segoe UI", 12))
    lbl_kadi.pack(anchor="w")
    e_kadi = ttk.Entry(frm_input, font=("Segoe UI", 14), width=35); e_kadi.pack(pady=(5, 15))
    tk.Label(frm_input, text="Şifre:", font=("Segoe UI", 12)).pack(anchor="w")
    e_sifre = ttk.Entry(frm_input, show="*", font=("Segoe UI", 14), width=35); e_sifre.pack(pady=(5, 25))

    def login():
        k, s = e_kadi.get().strip(), e_sifre.get()
        if not k or not s: messagebox.showwarning("Uyarı", "Alanları doldurunuz!"); return
        bilgi = giris_kontrol_sql(k, s, mode)
        if bilgi:
            if mode == "member": uye_paneli_ac(bilgi)
            else: admin_paneli_ac()
        else:
            messagebox.showerror("Hata", "Bilgiler yanlış veya kullanıcı bulunamadı!")

    btn_giris = tk.Button(frm_input, text="GİRİŞ YAP", command=login, font=("Segoe UI", 12, "bold"), fg="white", height=2)
    btn_giris.pack(fill="x")

    lbl_kayit = tk.Label(main_frame, text="Hesabın yok mu? Kayıt Ol", fg="#1976D2", cursor="hand2", font=("Segoe UI", 10, "underline"))
    lbl_kayit.pack()
    
    def open_kayit(e):
        kp = tk.Toplevel(); kp.title("Kayıt Ol"); tam_ekran_yap(kp)
        center_frame = tk.Frame(kp); center_frame.place(relx=0.5, rely=0.5, anchor="center")
        reg_digit = kp.register(telefon_kontrol)

        tk.Label(center_frame, text="YENİ ÜYE KAYDI", font=("Segoe UI", 20, "bold"), fg="#1976D2").pack(pady=30)
        lfont=("Segoe UI", 12); efont=("Segoe UI", 12)
        
        tk.Label(center_frame, text="Ad Soyad:", font=lfont).pack(anchor="w"); e1=ttk.Entry(center_frame, font=efont, width=30); e1.pack(pady=5)
        tk.Label(center_frame, text="Telefon (05...):", font=lfont).pack(anchor="w")
        e2=ttk.Entry(center_frame, font=efont, width=30, validate="key", validatecommand=(reg_digit, '%P')); e2.pack(pady=5)
        tk.Label(center_frame, text="Mail:", font=lfont).pack(anchor="w"); e3=ttk.Entry(center_frame, font=efont, width=30); e3.pack(pady=5)
        tk.Label(center_frame, text="Şifre:", font=lfont).pack(anchor="w"); e4=ttk.Entry(center_frame, show="*", font=efont, width=30); e4.pack(pady=5)
        
        def save():
            ad, tel, mail, pas = tr_upper(e1.get().strip()), e2.get().strip(), e3.get().strip(), e4.get()
            if not ad or not tel or not mail or not pas: messagebox.showwarning("Eksik","Tüm alanları doldurun!"); return
            if len(tel)!=11 or not tel.startswith("0"): messagebox.showerror("Hata", "Tel 11 hane olmalı ve 0 ile başlamalı"); return
            if "@" not in mail: messagebox.showerror("Hata", "Geçersiz Mail"); return
            if uye_kayit_ol_sql(ad,tel,mail,pas): 
                messagebox.showinfo("OK", "Kaydedildi"); kp.destroy(); root.deiconify(); 
                try:root.state('zoomed')
                except:pass
            
        tk.Button(center_frame, text="KAYDI TAMAMLA", command=save, bg="#4CAF50", fg="white", font=("Segoe UI", 12, "bold"), width=20).pack(pady=30)
        
        def back():
            kp.destroy(); root.deiconify()
            try:root.state('zoomed')
            except:pass
        tk.Button(kp, text="GERİ DÖN", command=back, relief="flat", bg="#ddd").pack(side="top", anchor="nw", padx=10, pady=10)

    lbl_kayit.bind("<Button-1>", open_kayit)
    
    lbl_forgot = tk.Label(main_frame, text="Şifremi Unuttum", fg="#666", cursor="hand2", font=("Segoe UI", 9))
    lbl_forgot.pack(pady=5)
    lbl_forgot.bind("<Button-1>", lambda e: messagebox.showinfo("Bilgi", "Lütfen kütüphane yöneticisi ile iletişime geçiniz."))

    tk.Button(main_frame, text="Misafir Olarak Devam Et", command=misafir_ekrani, relief="flat", fg="#666", font=("Segoe UI", 10)).pack(pady=20)

    switch("member")
    root.mainloop()