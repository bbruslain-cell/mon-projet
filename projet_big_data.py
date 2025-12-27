import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os

class BeboAnalysePro:
    def __init__(self, root):
        self.root = root
        self.root.title("BEBO_ANALYSE_PRO v6.0")
        self.root.geometry("1400x900")
        self.root.configure(bg="#1a1a2e")
        
        self.df = None
        self.history = []
        self.current_fig = None 

        self.setup_ui()

    def setup_ui(self):
        # --- SIDEBAR ---
        self.sidebar = tk.Frame(self.root, width=300, bg="#16213e")
        self.sidebar.pack(side="left", fill="y")

        tk.Label(self.sidebar, text="BEBO ANALYSE PRO", fg="#e94560", bg="#16213e", 
                 font=("Verdana", 14, "bold"), pady=20).pack()

        # Boutons de commande
        self.creer_bouton("📂 Importer Fichier", self.charger_fichier, "#0f3460")
        self.creer_bouton("📁 Fusionner Dossier", self.fusionner_dossier, "#0f3460")
        self.creer_bouton("🧹 Nettoyage Auto", self.nettoyer_donnees, "#16213e")
       
        tk.Frame(self.sidebar, height=1, bg="#4e4e4e").pack(fill="x", padx=20, pady=10)

        # Configuration Graphique
        self.combo_type = self.creer_label_combo("Type de Graphique:", 
            ["Histogramme", "Nuage de points", "Boxplot", "Répartition (Pie)", "Corrélation"])
        
        # Initialisation avec "Aucun"
        self.combo_x = self.creer_label_combo("Axe X / Catégorie:")
        self.combo_x['values'] = ["Aucun"]
        self.combo_x.set("Aucun")

        self.combo_y = self.creer_label_combo("Axe Y / Valeur:")
        self.combo_y['values'] = ["Aucun"]
        self.combo_y.set("Aucun")

        tk.Button(self.sidebar, text="🚀 EXÉCUTER", command=self.generer_graphique, 
                  bg="#e94560", fg="white", font=("Arial", 10, "bold"), pady=12).pack(fill="x", padx=20, pady=20)
        
        self.creer_bouton("💾 Sauvegarder Graph", self.sauvegarder_graphique, "#2ecc71")

        # --- ZONE CENTRALE ---
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(side="right", fill="both", expand=True, padx=5, pady=5)

        self.tab_table = tk.Frame(self.notebook)
        self.tab_stats = tk.Frame(self.notebook, bg="#f8f9fa")
        self.tab_graph = tk.Frame(self.notebook, bg="white")

        self.notebook.add(self.tab_table, text=" 📄 Données ")
        self.notebook.add(self.tab_stats, text=" 📈 Statistiques ")
        self.notebook.add(self.tab_graph, text=" 📊 Graphique ")

        # Setup Table
        self.setup_table()
        
        # Setup Stats (Zone de texte)
        self.txt_stats = tk.Text(self.tab_stats, font=("Consolas", 10), bg="#ffffff", padx=15, pady=15)
        self.txt_stats.pack(fill="both", expand=True, padx=10, pady=10)

    def setup_table(self):
        sc_y = ttk.Scrollbar(self.tab_table, orient="vertical")
        sc_x = ttk.Scrollbar(self.tab_table, orient="horizontal")
        self.tree = ttk.Treeview(self.tab_table, yscrollcommand=sc_y.set, xscrollcommand=sc_x.set)
        sc_y.config(command=self.tree.yview)
        sc_x.config(command=self.tree.xview)
        sc_y.pack(side="right", fill="y")
        sc_x.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)

    def maj_interface(self):
        if self.df is None: return
        
        # Mise à jour des colonnes avec option "Aucun"
        cols_with_none = ["Aucun"] + list(self.df.columns)
        self.combo_x['values'] = cols_with_none
        self.combo_y['values'] = cols_with_none

        # Mise à jour de l'onglet DONNÉES
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = list(self.df.columns)
        self.tree["show"] = "headings"
        for col in self.df.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="w")
        for _, row in self.df.head(100).iterrows():
            self.tree.insert("", "end", values=[str(v) for v in row])
        
        # Mise à jour de l'onglet STATISTIQUES (Head & Tail inclus)
        self.txt_stats.delete("1.0", tk.END)
        self.txt_stats.insert(tk.END, f"BEBO PRO - RAPPORT D'ANALYSE\n{'='*40}\n\n")
        self.txt_stats.insert(tk.END, f"TAILLE DU JEU : {self.df.shape[0]} lignes x {self.df.shape[1]} colonnes\n\n")
        
        self.txt_stats.insert(tk.END, "--- 5 PREMIÈRES LIGNES ---\n")
        self.txt_stats.insert(tk.END, self.df.head(5).to_string() + "\n\n")
        
        self.txt_stats.insert(tk.END, "--- 5 DERNIÈRES LIGNES ---\n")
        self.txt_stats.insert(tk.END, self.df.tail(5).to_string() + "\n\n")
        
        self.txt_stats.insert(tk.END, "--- STATISTIQUES GÉNÉRALES ---\n")
        self.txt_stats.insert(tk.END, self.df.describe().to_string())

    def generer_graphique(self):
        if self.df is None: return
        cx, cy, ct = self.combo_x.get(), self.combo_y.get(), self.combo_type.get()
        
        for w in self.tab_graph.winfo_children(): w.destroy()
        
        # Vérification si les colonnes sont valides
        if cx == "Aucun" and ct != "Corrélation":
            messagebox.showwarning("Attention", "Veuillez choisir une colonne pour l'Axe X.")
            return

        self.current_fig, ax = plt.subplots(figsize=(8, 5))
        try:
            if ct == "Histogramme":
                sns.histplot(self.df[cx], kde=True, ax=ax, color="#e94560")
            elif ct == "Nuage de points" and cy != "Aucun":
                sns.scatterplot(data=self.df, x=cx, y=cy, ax=ax)
            elif ct == "Boxplot":
                sns.boxplot(y=self.df[cx], ax=ax, color="#2ecc71")
            elif ct == "Répartition (Pie)":
                counts = self.df[cx].value_counts()
                if len(counts) > 8:
                    counts = pd.concat([counts.head(8), pd.Series({'Autres': counts.iloc[8:].sum()})])
                counts.plot.pie(autopct='%1.1f%%', ax=ax, startangle=140)
                ax.set_ylabel('')
            elif ct == "Corrélation":
                sns.heatmap(self.df.select_dtypes(include=[np.number]).corr(), annot=True, cmap="coolwarm", ax=ax)
            
            canvas = FigureCanvasTkAgg(self.current_fig, master=self.tab_graph)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            self.notebook.select(self.tab_graph)
        except Exception as e:
            messagebox.showerror("Erreur Graphique", f"Détails : {e}")

    # --- LOGIQUE MÉTIER ---
    def save_state(self):
        if self.df is not None:
            self.history.append(self.df.copy())
            if len(self.history) > 10: self.history.pop(0)

    def undo(self):
        if self.history:
            self.df = self.history.pop()
            self.maj_interface()
            messagebox.showinfo("BEBO PRO", "Action annulée.")

    def charger_fichier(self):
        f = filedialog.askopenfilename(filetypes=[("Fichiers Supportés", "*.csv *.xlsx *.xls")])
        if f:
            try:
                self.df = pd.read_csv(f) if f.endswith('.csv') else pd.read_excel(f)
                self.history = []
                self.maj_interface()
            except Exception as e: messagebox.showerror("Erreur", str(e))

    def fusionner_dossier(self):
        d = filedialog.askdirectory()
        if d:
            self.save_state()
            try:
                files = [f for f in os.listdir(d) if f.endswith(('.csv', '.xlsx'))]
                self.df = pd.concat([pd.read_csv(os.path.join(d,f)) if f.endswith('.csv') else pd.read_excel(os.path.join(d,f)) for f in files])
                self.maj_interface()
            except Exception as e: messagebox.showerror("Fusion", f"Erreur : {e}")

    def nettoyer_donnees(self):
        if self.df is not None:
            self.save_state()
            self.df = self.df.drop_duplicates().fillna(0)
            self.maj_interface()

    def sauvegarder_graphique(self):
        if self.current_fig:
            f = filedialog.asksaveasfilename(defaultextension=".png")
            if f: self.current_fig.savefig(f, dpi=300)

    def creer_bouton(self, t, c, col):
        b = tk.Button(self.sidebar, text=t, command=c, bg=col, fg="white", relief="flat", pady=10, cursor="hand2")
        b.pack(fill="x", padx=20, pady=5)
        return b

    def creer_label_combo(self, t, v=[]):
        tk.Label(self.sidebar, text=t, fg="white", bg="#16213e", font=("Arial", 9)).pack(pady=(5,0))
        c = ttk.Combobox(self.sidebar, values=v, state="readonly")
        c.pack(padx=20, pady=5, fill="x")
        return c

if __name__ == "__main__":
    root = tk.Tk()
    app = BeboAnalysePro(root)
    root.mainloop()