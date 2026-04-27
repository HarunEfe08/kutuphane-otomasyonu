import tkinter as tk

def tr_upper(metin):
    if not metin: return ""
    return metin.replace("i", "İ").upper()

def kilitle(tree):
    def engelle(event):
        if tree.identify_region(event.x, event.y) == "separator":
            return "break"
    tree.bind('<Button-1>', engelle)
    tree.bind('<Motion>', engelle)

def placeholder_ekle(entry, text):
    entry.insert(0, text)
    entry.config(foreground='grey')
    def on_focus_in(event):
        if entry.get() == text:
            entry.delete(0, tk.END); entry.config(foreground='black')
    def on_focus_out(event):
        if entry.get() == "":
            entry.insert(0, text); entry.config(foreground='grey')
    entry.bind("<FocusIn>", on_focus_in); entry.bind("<FocusOut>", on_focus_out)

def telefon_kontrol(P):
    if P == "": return True
    if len(P) > 11: return False
    return P.isdigit()

def tam_ekran_yap(pencere):
    pencere.update_idletasks()
    try: pencere.state('zoomed')
    except: 
        w, h = pencere.winfo_screenwidth(), pencere.winfo_screenheight()
        pencere.geometry(f"{w}x{h}+0+0")

def ortala(pencere, g=400, y=500):
    ws = pencere.winfo_screenwidth(); hs = pencere.winfo_screenheight()
    x = (ws/2) - (g/2); y = (hs/2) - (y/2)
    pencere.geometry('%dx%d+%d+%d' % (g, y, x, y))