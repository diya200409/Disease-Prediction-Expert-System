import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# -------------------------
# Expert system logic
# -------------------------
class Rule:
    def __init__(self, disease, symptoms):
        self.disease = disease
        self.symptoms = set(symptoms)

class ExpertSystem:
    def __init__(self):
        self.rules = []

    def add_rule(self, rule):
        self.rules.append(rule)

    def diagnose(self, symptoms):
        symptoms_set = set(symptoms)
        potential_diseases = []
        exact_diagnosis = None

        for rule in self.rules:
            # exact match
            if symptoms_set == rule.symptoms:
                exact_diagnosis = rule.disease
            # subset -> potential
            elif symptoms_set and symptoms_set.issubset(rule.symptoms):
                potential_diseases.append(rule.disease)

        if exact_diagnosis:
            return ("exact", exact_diagnosis)
        if potential_diseases:
            # remove duplicates and keep order
            uniq = []
            for d in potential_diseases:
                if d not in uniq:
                    uniq.append(d)
            return ("potential", uniq)
        return ("none", None)

# -------------------------
# Preload rules (trimmed for example; you can add more)
# -------------------------
def load_default_rules(system):
    system.add_rule(Rule("Irritable Bowel Syndrome (IBS)", ["abdominal pain", "bloating", "changes in bowel habits"]))
    system.add_rule(Rule("Osteoarthritis", ["joint pain", "stiffness", "swelling", "decreased range of motion"]))
    system.add_rule(Rule("Rheumatoid Arthritis", ["joint pain", "swelling", "morning stiffness", "fatigue"]))
    system.add_rule(Rule("Flu", ["fever", "headache", "body aches", "fatigue", "cough"]))
    system.add_rule(Rule("Common Cold", ["runny nose", "sore throat", "cough", "congestion"]))
    system.add_rule(Rule("Migraine", ["headache", "sensitivity to light", "nausea", "vomiting"]))
    system.add_rule(Rule("Urinary Tract Infection (UTI)", ["painful urination", "frequent urge to urinate", "cloudy urine"]))
    system.add_rule(Rule("Diabetes", ["excessive thirst", "frequent urination", "fatigue"]))
    system.add_rule(Rule("COVID-19", ["fever", "cough", "fatigue", "loss of taste", "shortness of breath"]))
    system.add_rule(Rule("Pneumonia", ["fever", "chest pain", "cough", "shortness of breath"]))
    # ... add the rest as you like

# -------------------------
# Tkinter UI
# -------------------------
class ExpertSystemUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Medical Expert System (Tkinter)")
        self.root.geometry("820x520")
        self.root.resizable(False, False)

        # underlying expert system
        self.system = ExpertSystem()
        load_default_rules(self.system)

        # Top label
        header = ttk.Label(root, text="Medical Expert System", font=("Segoe UI", 16, "bold"))
        header.pack(pady=8)

        # main frames
        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

        left = ttk.Frame(main_frame, width=320)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0,12))

        right = ttk.Frame(main_frame)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # -------- LEFT: symptom input & list ----------
        # Entry + add button
        entry_frame = ttk.LabelFrame(left, text="Enter Symptoms")
        entry_frame.pack(fill=tk.X, pady=6)

        self.symptom_var = tk.StringVar()
        symptom_entry = ttk.Entry(entry_frame, textvariable=self.symptom_var)
        symptom_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6,4), pady=8)
        symptom_entry.bind("<Return>", lambda e: self.add_symptom())

        add_btn = ttk.Button(entry_frame, text="Add", command=self.add_symptom)
        add_btn.pack(side=tk.LEFT, padx=(0,6), pady=8)

        # Symptom listbox
        list_frame = ttk.LabelFrame(left, text="Current Symptoms")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=6)

        self.symptom_listbox = tk.Listbox(list_frame, height=18, selectmode=tk.SINGLE)
        self.symptom_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(6,0), pady=6)

        list_scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.symptom_listbox.yview)
        list_scroll.pack(side=tk.LEFT, fill=tk.Y, padx=(0,6), pady=6)
        self.symptom_listbox.config(yscrollcommand=list_scroll.set)

        # action buttons under listbox
        btns_frame = ttk.Frame(left)
        btns_frame.pack(fill=tk.X, pady=6)

        remove_btn = ttk.Button(btns_frame, text="Remove Selected", command=self.remove_selected)
        remove_btn.pack(side=tk.LEFT, padx=4)

        clear_btn = ttk.Button(btns_frame, text="Clear All", command=self.clear_all)
        clear_btn.pack(side=tk.LEFT, padx=4)

        # quick suggestions (optional)
        suggestions_frame = ttk.LabelFrame(left, text="Quick Suggestions")
        suggestions_frame.pack(fill=tk.X, pady=6)

        suggestions = [
            "fever", "cough", "fatigue", "headache", "abdominal pain",
            "joint pain", "shortness of breath", "nausea", "vomiting", "runny nose"
        ]
        self.suggestion_var = tk.StringVar(value=suggestions)
        suggestions_list = tk.Listbox(suggestions_frame, listvariable=self.suggestion_var, height=6)
        suggestions_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6, pady=6)
        suggestions_list.bind("<Double-Button-1>", lambda e: self.add_suggestion(suggestions_list))

        # -------- RIGHT: diagnosis output ----------
        diag_frame = ttk.LabelFrame(right, text="Diagnosis")
        diag_frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        # Buttons on top
        top_btns = ttk.Frame(diag_frame)
        top_btns.pack(fill=tk.X, padx=6, pady=(6,0))

        diag_btn = ttk.Button(top_btns, text="Diagnose", command=self.diagnose)
        diag_btn.pack(side=tk.LEFT)

        copy_btn = ttk.Button(top_btns, text="Copy Result", command=self.copy_result)
        copy_btn.pack(side=tk.LEFT, padx=6)

        save_btn = ttk.Button(top_btns, text="Save Result", command=self.save_result)
        save_btn.pack(side=tk.LEFT)

        # Result text area
        self.result_text = scrolledtext.ScrolledText(diag_frame, wrap=tk.WORD, height=18, state=tk.NORMAL)
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)
        self.result_text.insert(tk.END, "Enter symptoms on the left, press Diagnose.\n")
        self.result_text.configure(state=tk.DISABLED)

        # status bar
        self.status_var = tk.StringVar(value="Ready")
        status = ttk.Label(root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status.pack(fill=tk.X, side=tk.BOTTOM)

    # -------------- UI helper methods ----------------
    def add_symptom(self):
        s = self.symptom_var.get().strip().lower()
        if not s:
            messagebox.showinfo("Input required", "Please enter a symptom.")
            return
        # avoid duplicates
        current = [self.symptom_listbox.get(i) for i in range(self.symptom_listbox.size())]
        if s in current:
            messagebox.showinfo("Duplicate", f"'{s}' already added.")
            self.symptom_var.set("")
            return
        self.symptom_listbox.insert(tk.END, s)
        self.symptom_var.set("")
        self.status_var.set(f"Added symptom: {s}")

    def add_suggestion(self, suggestions_listbox):
        sel = suggestions_listbox.curselection()
        if not sel:
            return
        s = suggestions_listbox.get(sel[0]).strip().lower()
        self.symptom_var.set(s)
        self.add_symptom()

    def remove_selected(self):
        sel = self.symptom_listbox.curselection()
        if not sel:
            messagebox.showinfo("Select", "Please select a symptom to remove.")
            return
        idx = sel[0]
        val = self.symptom_listbox.get(idx)
        self.symptom_listbox.delete(idx)
        self.status_var.set(f"Removed symptom: {val}")

    def clear_all(self):
        if messagebox.askyesno("Confirm", "Clear all entered symptoms?"):
            self.symptom_listbox.delete(0, tk.END)
            self.status_var.set("Cleared symptoms")

    def get_entered_symptoms(self):
        return [self.symptom_listbox.get(i) for i in range(self.symptom_listbox.size())]

    def diagnose(self):
        symptoms = self.get_entered_symptoms()
        if not symptoms:
            messagebox.showinfo("No symptoms", "Please enter at least one symptom before diagnosing.")
            return
        result_type, payload = self.system.diagnose(symptoms)
        self.result_text.configure(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)

        if result_type == "exact":
            self.result_text.insert(tk.END, f"🚑 Exact Diagnosis: {payload}\n\n")
            self.result_text.insert(tk.END, "Notes: This is an exact match to a rule. Please consult a medical professional.\n")
            self.status_var.set("Exact diagnosis found")
        elif result_type == "potential":
            self.result_text.insert(tk.END, "🩺 Potential Diagnoses:\n")
            for d in payload:
                self.result_text.insert(tk.END, f" - {d}\n")
            self.result_text.insert(tk.END, "\nNotes: These diseases contain the entered symptoms (partial match). See a doctor for definitive diagnosis.\n")
            self.status_var.set("Potential diagnoses found")
        else:
            self.result_text.insert(tk.END, "❗ No diagnosis could be made based on the provided symptoms.\n")
            self.status_var.set("No diagnosis")

        self.result_text.configure(state=tk.DISABLED)

    def copy_result(self):
        self.root.clipboard_clear()
        txt = self.result_text.get("1.0", tk.END).strip()
        if not txt:
            messagebox.showinfo("No result", "There is no diagnosis to copy.")
            return
        self.root.clipboard_append(txt)
        self.status_var.set("Result copied to clipboard")

    def save_result(self):
        txt = self.result_text.get("1.0", tk.END).strip()
        if not txt:
            messagebox.showinfo("No result", "No diagnosis to save.")
            return
        try:
            with open("diagnosis_result.txt", "w", encoding="utf-8") as f:
                f.write(txt)
            messagebox.showinfo("Saved", "Result saved to diagnosis_result.txt")
            self.status_var.set("Result saved to diagnosis_result.txt")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save file: {e}")
            self.status_var.set("Save failed")

# -------------------------
# Run the app
# -------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = ExpertSystemUI(root)
    root.mainloop()
