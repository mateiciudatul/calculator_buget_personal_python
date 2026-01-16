import json
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk, messagebox


# --- LOGICA DE BACKEND ---

def incarca_date():
    try:
        with open("buget.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def salveaza_date(buget):
    with open("buget.json", "w") as f:
        json.dump(buget, f, indent=4)


# --- CLASA PRINCIPALĂ A INTERFEȚEI (GUI) ---

class BudgetApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculator Buget Personal")
        self.root.geometry("600x500")

        self.buget = incarca_date()

        # Stil general
        self.style = ttk.Style()
        self.style.configure("TButton", padding=5, font=("Arial", 10))

        self.creeaza_interfata()
        self.actualizeaza_tabel()

    def creeaza_interfata(self):
        # --- Introducere date ---
        frame_input = ttk.LabelFrame(self.root, text=" Adăugare Tranzacție ")
        frame_input.pack(pady=10, padx=10, fill="x")

        ttk.Label(frame_input, text="Sumă:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_suma = ttk.Entry(frame_input)
        self.entry_suma.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame_input, text="Categorie:").grid(row=0, column=2, padx=5, pady=5)
        self.entry_categorie = ttk.Entry(frame_input)
        self.entry_categorie.grid(row=0, column=3, padx=5, pady=5)

        self.tip_var = tk.StringVar(value="Venit")
        ttk.Radiobutton(frame_input, text="Venit", variable=self.tip_var, value="Venit").grid(row=1, column=0)
        ttk.Radiobutton(frame_input, text="Cheltuială", variable=self.tip_var, value="Cheltuiala").grid(row=1, column=1)

        btn_adauga = ttk.Button(frame_input, text="Adaugă", command=self.gui_adauga_tranzactie)
        btn_adauga.grid(row=1, column=2, columnspan=2, pady=5, sticky="ew")

        # --- TABEL DATE ---
        self.tree = ttk.Treeview(self.root, columns=("Tip", "Categorie", "Suma"), show='headings', height=8)
        self.tree.heading("Tip", text="Tip")
        self.tree.heading("Categorie", text="Categorie")
        self.tree.heading("Suma", text="Sumă")
        self.tree.pack(pady=10, padx=10, fill="both", expand=True)

        # --- Butoane Acțiuni ---
        frame_actiuni = ttk.Frame(self.root)
        frame_actiuni.pack(pady=10)

        ttk.Button(frame_actiuni, text="Șterge Ultima", command=self.gui_sterge_ultima).grid(row=0, column=0, padx=5)
        ttk.Button(frame_actiuni, text="Vezi Raport", command=self.gui_genereaza_raport).grid(row=0, column=1, padx=5)
        ttk.Button(frame_actiuni, text="Vezi Grafice", command=self.gui_afiseaza_grafic).grid(row=0, column=2, padx=5)
        ttk.Button(frame_actiuni, text="Reset Tot", command=self.gui_reset).grid(row=0, column=3, padx=5)
        ttk.Button(frame_actiuni, text="Salvează & Ieși", command=self.gui_exit).grid(row=0, column=4, padx=5)

    # --- FUNCȚIONALITĂȚI ---

    def gui_adauga_tranzactie(self):
        try:
            suma = float(self.entry_suma.get())
            categorie = self.entry_categorie.get().capitalize()
            tip = self.tip_var.get()

            if not categorie:
                raise ValueError("Lipsește categoria")

            self.buget.append({"tip": tip, "categorie": categorie, "suma": suma})
            self.actualizeaza_tabel()
            self.entry_suma.delete(0, tk.END)
            self.entry_categorie.delete(0, tk.END)
        except ValueError:
            messagebox.showerror("Eroare", "Te rugăm să introduci o sumă validă și o categorie.")

    def actualizeaza_tabel(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for t in self.buget:
            self.tree.insert("", tk.END, values=(t['tip'], t['categorie'], f"{t['suma']:.2f}"))

    def gui_sterge_ultima(self):
        if self.buget:
            self.buget.pop()
            self.actualizeaza_tabel()
        else:
            messagebox.showwarning("Atenție", "Nu există tranzacții de șters.")

    def gui_genereaza_raport(self):
        venituri = sum(t['suma'] for t in self.buget if t['tip'] == 'Venit')
        cheltuieli = sum(t['suma'] for t in self.buget if t['tip'] == 'Cheltuiala')
        economii = venituri - cheltuieli

        raport = f"Venituri Totale: {venituri:.2f}\n"
        raport += f"Cheltuieli Totale: {cheltuieli:.2f}\n"
        raport += f"Economii: {economii:.2f}\n"

        if venituri > 0:
            procent = (cheltuieli / venituri) * 100
            raport += f"Rata cheltuieli: {procent:.1f}%"

        messagebox.showinfo("Raport Financiar", raport)

    def gui_afiseaza_grafic(self):
        if not self.buget:
            messagebox.showwarning("Atenție", "Nu sunt date pentru grafic.")
            return

        # Deshide o fereastră nouă pentru selecție grafic
        win = tk.Toplevel(self.root)
        win.title("Alege Grafic")

        ttk.Button(win, text="Venituri vs Cheltuieli", command=lambda: self.plot_bar(win)).pack(pady=5, padx=20)
        ttk.Button(win, text="Distribuție Categorii", command=lambda: self.plot_pie(win)).pack(pady=5, padx=20)

    def plot_bar(self, win):
        venituri = sum(t['suma'] for t in self.buget if t['tip'] == 'Venit')
        cheltuieli = sum(t['suma'] for t in self.buget if t['tip'] == 'Cheltuiala')
        plt.figure("Comparație")
        plt.bar(['Venituri', 'Cheltuieli'], [venituri, cheltuieli], color=['green', 'red'])
        plt.show()

    def plot_pie(self, win):
        categorii = {}
        for t in self.buget:
            if t['tip'] == 'Cheltuiala':
                categorii[t['categorie']] = categorii.get(t['categorie'], 0) + t['suma']
        if categorii:
            plt.figure("Distribuție")
            plt.pie(categorii.values(), labels=categorii.keys(), autopct='%1.1f%%')
            plt.show()
        else:
            messagebox.showinfo("Info", "Nu există cheltuieli.")

    def gui_reset(self):
        if messagebox.askyesno("Confirmare", "Ștergi toate datele?"):
            self.buget = []
            self.actualizeaza_tabel()

    def gui_exit(self):
        salveaza_date(self.buget)
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = BudgetApp(root)
    root.mainloop()