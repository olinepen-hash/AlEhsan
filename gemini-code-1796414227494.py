# -*- coding: utf-8 -*-
import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

DATA_FILE = Path("hospital_tkinter_data.json")


def load_data() -> dict:
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return {
        "beds": [
            {"id": "IPD-1", "unit": "إقامة داخلية", "status": "متاح", "patient": ""},
            {"id": "ICU-1", "unit": "رعاية مركزة ICU", "status": "متاح", "patient": ""},
            {"id": "NICU-1", "unit": "حضانات NICU", "status": "متاح", "patient": ""},
        ],
        "invoices": [],
    }


def save_data(data: dict) -> None:
    DATA_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


class HospitalTkApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("نظام إدارة مستشفى الإحسان — Tkinter")
        self.root.geometry("820x520")
        self.data = load_data()

        notebook = ttk.Notebook(root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.beds_tab = ttk.Frame(notebook)
        self.billing_tab = ttk.Frame(notebook)
        notebook.add(self.beds_tab, text="الأسرة")
        notebook.add(self.billing_tab, text="الفواتير")

        self.build_beds_tab()
        self.build_billing_tab()

    def build_beds_tab(self):
        self.beds_tree = ttk.Treeview(
            self.beds_tab, columns=("unit", "status", "patient"), show="headings", height=10
        )
        self.beds_tree.heading("unit", text="القسم")
        self.beds_tree.heading("status", text="الحالة")
        self.beds_tree.heading("patient", text="المريض")
        self.beds_tree.pack(fill="x", padx=10, pady=10)

        patient_var = tk.StringVar()
        ttk.Entry(self.beds_tab, textvariable=patient_var, width=30).pack(pady=4)

        def assign_bed():
            selected = self.beds_tree.selection()
            if not selected:
                messagebox.showwarning("تنبيه", "اختر سريرًا أولًا.")
                return
            idx = self.beds_tree.index(selected[0])
            name = patient_var.get().strip()
            self.data["beds"][idx]["patient"] = name
            self.data["beds"][idx]["status"] = "مشغول" if name else "متاح"
            save_data(self.data)
            patient_var.set("")
            self.refresh_beds()

        ttk.Button(self.beds_tab, text="تحديث حالة السرير", command=assign_bed).pack(pady=6)
        self.refresh_beds()

    def refresh_beds(self):
        for row in self.beds_tree.get_children():
            self.beds_tree.delete(row)
        for bed in self.data["beds"]:
            self.beds_tree.insert("", "end", values=(bed["unit"], bed["status"], bed["patient"]))

    def build_billing_tab(self):
        form = ttk.Frame(self.billing_tab)
        form.pack(fill="x", padx=10, pady=10)

        p_var = tk.StringVar()
        a_var = tk.StringVar()
        ttk.Entry(form, textvariable=p_var, width=25).pack(side="left", padx=4)
        ttk.Entry(form, textvariable=a_var, width=15).pack(side="left", padx=4)

        self.inv_list = tk.Listbox(self.billing_tab, height=12)
        self.inv_list.pack(fill="both", expand=True, padx=10, pady=6)

        def add_inv():
            patient = p_var.get().strip()
            amount = a_var.get().strip()
            if not patient or not amount:
                messagebox.showwarning("تنبيه", "أدخل اسم المريض وقيمة الفاتورة.")
                return
            self.data["invoices"].append({"patient": patient, "amount": amount})
            save_data(self.data)
            p_var.set("")
            a_var.set("")
            self.refresh_invoices()

        ttk.Button(form, text="إضافة فاتورة", command=add_inv).pack(side="left", padx=4)
        self.refresh_invoices()

    def refresh_invoices(self):
        self.inv_list.delete(0, "end")
        for inv in self.data["invoices"]:
            self.inv_list.insert("end", f"{inv['patient']} — {inv['amount']} ج.م")


if __name__ == "__main__":
    root = tk.Tk()
    app = HospitalTkApp(root)
    root.mainloop()