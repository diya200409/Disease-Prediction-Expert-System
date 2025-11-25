"""
Tkinter Medical Expert System UI
File: main.py

This file contains a polished Tkinter UI for the ExpertSystem/Rule classes you provided.
Features:
 - Preloaded disease rules (subset for brevity)
 - Scrollable, searchable symptom checklist (select multiple symptoms)
 - Text entry to add custom symptom
 - Diagnose button shows Exact or Potential diagnoses with emojis
 - Highlights matches and shows suggested next actions
 - Export results to a text file
 - Clean layout using ttk and custom fonts

Requires: Python 3.8+, Pillow (optional for icons)
Install pillow (optional): pip install pillow

Run: python main.py

Author: ChatGPT (GPT-5 Thinking mini)
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import tkinter.font as tkfont
from dataclasses import dataclass, field
from typing import Set, List
import json

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False


# -------------------------- Core Expert System --------------------------
@dataclass
class Rule:
    disease: str
    symptoms: Set[str] = field(default_factory=set)


class ExpertSystem:
    def __init__(self):
        self.rules: List[Rule] = []

    def add_rule(self, rule: Rule):
        self.rules.append(rule)

    def diagnose(self, symptoms: Set[str]):
        symptoms = set(s.lower().strip() for s in symptoms if s)
        potential_diseases = []
        exact_diagnosis = None

        for rule in self.rules:
            rule_symptoms = set(s.lower().strip() for s in rule.symptoms)
            # exact
            if symptoms == rule_symptoms and symptoms:
                exact_diagnosis = rule.disease
                break
            # subset
            if symptoms and symptoms.issubset(rule_symptoms):
                potential_diseases.append((rule.disease, len(rule_symptoms)))

        # Sort potential by closeness (#matching symptoms / rule size small -> more specific)
        if potential_diseases:
            potential_diseases.sort(key=lambda x: x[1])
            potential_only = [p[0] for p in potential_diseases]
        else:
            potential_only = []

        return exact_diagnosis, potential_only


# -------------------------- Preload Rules --------------------------
def load_default_rules(es: ExpertSystem):
    # For brevity include a representative subset - you can expand this list.
    RULES = [
        ("Irritable Bowel Syndrome (IBS)", ["abdominal pain", "bloating", "changes in bowel habits"]),
        ("Common Cold", ["runny nose", "sore throat", "cough", "congestion"]),
        ("Flu", ["fever", "headache", "body aches", "fatigue", "cough"]),
        ("COVID-19", ["fever", "cough", "fatigue", "loss of taste", "shortness of breath"]),
        ("Urinary Tract Infection (UTI)", ["painful urination", "frequent urge to urinate", "cloudy urine"]),
        ("Anemia", ["fatigue", "pale skin", "shortness of breath", "dizziness"]),
        ("Migraine", ["headache", "sensitivity to light", "nausea", "vomiting"]),
        ("Asthma", ["wheezing", "shortness of breath", "chest tightness"]),
        ("Gastritis", ["stomach pain", "nausea", "vomiting", "indigestion"]),
        ("Appendicitis", ["abdominal pain", "fever", "nausea", "vomiting"]),
        ("Pneumonia", ["fever", "chest pain", "cough", "shortness of breath"]),
        ("Bronchitis", ["cough", "fatigue", "shortness of breath", "chest discomfort"]),
    ]

    for disease, symptoms in RULES:
        es.add_rule(Rule(disease=disease, symptoms=set(symptoms)))


# -------------------------- Tkinter UI --------------------------
class ScrollableCheckList(ttk.Frame):
    """A scrollable list of checkbuttons with search."""

    def __init__(self, parent, items=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.items = items or []
        self.vars = {}

        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(self, textvariable=self.search_var)
        search_entry.pack(fill='x', padx=6, pady=(6, 4))
        search_entry.bind('<KeyRelease>', self._on_search)

        canvas = tk.Canvas(self, highlightthickness=0)
        self.frame_inner = ttk.Frame(canvas)
        vsb = ttk.Scrollbar(self, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)

        vsb.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        canvas.create_window((0, 0), window=self.frame_inner, anchor='nw')
        self.frame_inner.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))

        self._populate()

    def _populate(self):
        for widget in self.frame_inner.winfo_children():
            widget.destroy()
        self.vars.clear()
        for it in sorted(self.items):
            var = tk.BooleanVar(value=False)
            cb = ttk.Checkbutton(self.frame_inner, text=it, variable=var)
            cb.pack(anchor='w', padx=4, pady=2)
            self.vars[it] = var

    def _on_search(self, event=None):
        q = self.search_var.get().strip().lower()
        for text, var in self.vars.items():
            widget = var._master  # the checkbutton widget
            if q == '' or q in text.lower():
                widget.pack_configure(anchor='w', padx=4, pady=2)
            else:
                widget.pack_forget()

    def get_selected(self):
        return {text for text, var in self.vars.items() if var.get()}

    def add_item(self, item: str):
        item = item.strip()
        if not item:
            return
        if item in self.items:
            return
        self.items.append(item)
        self._populate()


class ExpertGUI(tk.Tk):
    def __init__(self, expert_system: ExpertSystem):
        super().__init__()
        self.title('Medical Expert System')
        self.geometry('980x620')
        self.minsize(860, 520)

        # Fonts and styles
        self._setup_style()
        self.es = expert_system

        # Split layout: left = symptoms, right = controls & results
        left = ttk.Frame(self)
        right = ttk.Frame(self)
        left.pack(side='left', fill='both', expand=True, padx=(12,6), pady=12)
        right.pack(side='right', fill='both', expand=True, padx=(6,12), pady=12)

        # Header on right
        header = ttk.Frame(right)
        header.pack(fill='x', pady=(0,8))
        title = ttk.Label(header, text='🔍 Medical Expert System', style='Title.TLabel')
        title.pack(side='left')

        subtitle = ttk.Label(header, text='Select symptoms (or type one) → click Diagnose', style='Subtitle.TLabel')
        subtitle.pack(side='right')

        # Symptom checklist
        symptom_list = sorted({s for rule in self.es.rules for s in rule.symptoms})
        self.checklist = ScrollableCheckList(left, items=symptom_list)
        self.checklist.pack(fill='both', expand=True)

        # Add custom symptom area
        add_frame = ttk.Frame(left)
        add_frame.pack(fill='x', pady=8)
        self.custom_symptom = tk.StringVar()
        ent = ttk.Entry(add_frame, textvariable=self.custom_symptom)
        ent.pack(side='left', fill='x', expand=True, padx=(4,6))
        add_btn = ttk.Button(add_frame, text='Add Symptom', command=self._add_symptom)
        add_btn.pack(side='left')

        # Controls on right
        controls = ttk.Frame(right)
        controls.pack(fill='x', pady=(4,8))

        # Diagnose button
        diag_btn = ttk.Button(controls, text='Diagnose', command=self._on_diagnose, style='Primary.TButton')
        diag_btn.pack(fill='x', pady=(0,6))

        # Clear selections
        clear_btn = ttk.Button(controls, text='Clear Selections', command=self._clear_selections)
        clear_btn.pack(fill='x', pady=(0,6))

        # Export results
        export_btn = ttk.Button(controls, text='Export Results', command=self._export_results)
        export_btn.pack(fill='x')

        # Results display
        res_frame = ttk.LabelFrame(right, text='Diagnosis Result', padding=(8,8))
        res_frame.pack(fill='both', expand=True, pady=(8,0))

        self.result_text = tk.Text(res_frame, wrap='word', height=12, state='disabled')
        self.result_text.pack(fill='both', expand=True)

        # Tips / Suggestions
        tips = ttk.Frame(right)
        tips.pack(fill='x', pady=(8,0))
        self.tips_label = ttk.Label(tips, text='💡 Tip: For emergency symptoms like severe chest pain or heavy bleeding — seek immediate medical attention!', wraplength=300)
        self.tips_label.pack()

    def _setup_style(self):
        style = ttk.Style(self)
        # Use clam for nicer base on many platforms
        style.theme_use('clam')

        # Title styles
        default_font = tkfont.nametofont('TkDefaultFont')
        default_font.configure(size=10)
        self.option_add('*Font', default_font)

        style.configure('Title.TLabel', font=('Segoe UI', 16, 'bold'))
        style.configure('Subtitle.TLabel', font=('Segoe UI', 9))
        style.configure('Primary.TButton', font=('Segoe UI', 11, 'bold'))

    def _add_symptom(self):
        s = self.custom_symptom.get().strip().lower()
        if not s:
            messagebox.showinfo('Info', 'Please type a symptom to add.')
            return
        # add to checklist
        self.checklist.add_item(s)
        self.custom_symptom.set('')
        messagebox.showinfo('Added', f"Symptom '{s}' added to the list. Select it and Diagnose.")

    def _get_selected_symptoms(self):
        return self.checklist.get_selected()

    def _clear_selections(self):
        for var in self.checklist.vars.values():
            var.set(False)
        self.result_text.configure(state='normal')
        self.result_text.delete('1.0', 'end')
        self.result_text.configure(state='disabled')

    def _on_diagnose(self):
        selected = self._get_selected_symptoms()
        if not selected:
            messagebox.showwarning('No symptoms', 'Please select or add at least one symptom to diagnose.')
            return

        exact, potentials = self.es.diagnose(selected)
        self._display_result(selected, exact, potentials)

    def _display_result(self, selected, exact, potentials):
        self.result_text.configure(state='normal')
        self.result_text.delete('1.0', 'end')

        header = f"Selected symptoms ({len(selected)}): {', '.join(sorted(selected))}\n\n"
        self.result_text.insert('end', header)

        if exact:
            self.result_text.insert('end', f"🚑 EXACT DIAGNOSIS: {exact}\n\n")
            self.result_text.insert('end', '✅ Recommendation: Consult a healthcare provider for confirmation and treatment.\n')
        elif potentials:
            self.result_text.insert('end', '🩺 POTENTIAL DIAGNOSES (ordered by relevance):\n')
            for i, p in enumerate(potentials[:8], start=1):
                self.result_text.insert('end', f"  {i}. {p}\n")
            self.result_text.insert('end', '\n⚠️ Note: These are potential matches based only on symptom overlap. Clinical tests and doctor evaluation are required.\n')
        else:
            self.result_text.insert('end', '❗ No diagnosis could be made based on the selected symptoms.\n')
            self.result_text.insert('end', "You may add more symptoms or consult a physician if symptoms are severe.\n")

        self.result_text.configure(state='disabled')

    def _export_results(self):
        content = self.result_text.get('1.0', 'end').strip()
        if not content:
            messagebox.showinfo('Nothing to export', 'No diagnosis result to export.')
            return
        fname = filedialog.asksaveasfilename(defaultextension='.txt', filetypes=[('Text files', '*.txt')])
        if not fname:
            return
        with open(fname, 'w', encoding='utf-8') as f:
            f.write(content)
        messagebox.showinfo('Saved', f'Results exported to:\n{fname}')


# -------------------------- Main --------------------------
def main():
    es = ExpertSystem()
    load_default_rules(es)
    app = ExpertGUI(es)
    app.mainloop()


if __name__ == '__main__':
    main()
