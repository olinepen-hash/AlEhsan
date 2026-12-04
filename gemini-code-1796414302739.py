# -*- coding: utf-8 -*-
import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

DATA_FILE = Path("hospital_tkinter_data.json")


def default_data() -> dict:
    return {
        "beds": [
            {"id": "IPD-1", "unit": "إقامة داخلية", "status": "متاح", "patient": ""},
            {"id": "IPD-2", "unit": "إقامة داخلية", "status": "متاح", "patient": ""},
            {"id": "ICU-1", "unit": "رعاية مركزة ICU", "status": "متاح", "patient": ""},
            {"id": "NICU-1", "unit": "حضانات NICU", "status": "متاح", "patient": ""},
        ],
        "doctors": [
            {"id": 1, "name": "د. أحمد منصور", "spec": "باطنة وقلب", "rate": 40.0, "settled": False},
            {"id": 2, "name": "د. سارة إبراهيم", "spec": "نساء وتوليد", "rate": 45.0, "settled": False},
            {"id": 3, "name": "د. كريم عادل", "spec": "طوارئ وعظام", "rate": 35.0, "settled": False},
        ],
        "visits": [
            {
                "id": 101,
                "patient": "محمود حسن",
                "dept": "عيادة الباطنة والقلب",
                "doctor": "د. أحمد منصور",
                "note": "متابعة ضغط ورسم قلب",
                "fee": 450.0,
                "done": False,
            }
        ],
        "stock": [
            {"id": 1, "name": "أوجمنتين 1 جم", "qty": 40, "min": 15, "price": 85.0},
            {"id": 2, "name": "محلول ملحي 500 مل", "qty": 12, "min": 20, "price": 30.0},
            {"id": 3, "name": "خيوط جراحية Vicryl", "qty": 25, "min": 10, "price": 140.0},
        ],
        "invoices": [
            {
                "id": "INV-1001",
                "patient": "محمود حسن",
                "desc": "عيادة الباطنة والقلب - متابعة ضغط ورسم قلب",
                "doctor": "د. أحمد منصور",
                "amount": 450.0,
                "paid": True,
            }
        ],
    }


def load_data() -> dict:
    base = default_data()
    if DATA_FILE.exists():
        loaded = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        for key, val in base.items():
            if key not in loaded or not isinstance(loaded[key], type(val)):
                loaded[key] = val
        return loaded
    return base


def save_data(data: dict) -> None:
    DATA_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


class HospitalTkApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("نظام إدارة مستشفى الإحسان — Tkinter (UTF-8)")
        self.root.geometry("980x620")
        self.data = load_data()

        notebook = ttk.Notebook(root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.beds_tab = ttk.Frame(notebook)
        self.visits_tab = ttk.Frame(notebook)
        self.stock_tab = ttk.Frame(notebook)
        self.billing_tab = ttk.Frame(notebook)
        self.doctors_tab = ttk.Frame(notebook)

        notebook.add(self.beds_tab, text="الأسرة")
        notebook.add(self.visits_tab, text="العيادات")
        notebook.add(self.stock_tab, text="المخازن")
        notebook.add(self.billing_tab, text="الفواتير")
        notebook.add(self.doctors_tab, text="نسب الأطباء")

        self.build_beds_tab()
        self.build_visits_tab()
        self.build_stock_tab()
        self.build_billing_tab()
        self.build_doctors_tab()
        self.refresh_all()

    # 1. تبويب الأسرة
    def build_beds_tab(self):
        self.beds_tree = ttk.Treeview(
            self.beds_tab,
            columns=("id", "unit", "status", "patient"),
            show="headings",
            height=12,
        )
        self.beds_tree.heading("id", text="الكود")
        self.beds_tree.heading("unit", text="القسم")
        self.beds_tree.heading("status", text="الحالة")
        self.beds_tree.heading("patient", text="المريض")
        self.beds_tree.pack(fill="both", expand=True, padx=10, pady=10)

        controls = ttk.Frame(self.beds_tab)
        controls.pack(fill="x", padx=10, pady=6)

        self.bed_patient_var = tk.StringVar()
        ttk.Label(controls, text="اسم المريض:").pack(side="left", padx=4)
        ttk.Entry(controls, textvariable=self.bed_patient_var, width=28).pack(side="left", padx=4)
        ttk.Button(controls, text="تسكين / تحديث", command=self.assign_bed).pack(side="left", padx=4)
        ttk.Button(controls, text="إتاحة السرير", command=self.free_bed).pack(side="left", padx=4)

    def assign_bed(self):
        sel = self.beds_tree.selection()
        if not sel:
            messagebox.showwarning("تنبيه", "اختر سريرًا أولًا.")
            return
        name = self.bed_patient_var.get().strip()
        if not name:
            messagebox.showwarning("تنبيه", "أدخل اسم المريض لتسكينه.")
            return
        idx = self.beds_tree.index(sel[0])
        self.data["beds"][idx]["patient"] = name
        self.data["beds"][idx]["status"] = "مشغول"
        save_data(self.data)
        self.bed_patient_var.set("")
        self.refresh_beds()

    def free_bed(self):
        sel = self.beds_tree.selection()
        if not sel:
            messagebox.showwarning("تنبيه", "اختر سريرًا أولًا.")
            return
        idx = self.beds_tree.index(sel[0])
        self.data["beds"][idx]["patient"] = ""
        self.data["beds"][idx]["status"] = "متاح"
        save_data(self.data)
        self.refresh_beds()

    def refresh_beds(self):
        self.beds_tree.delete(*self.beds_tree.get_children())
        for b in self.data["beds"]:
            self.beds_tree.insert("", "end", values=(b["id"], b["unit"], b["status"], b["patient"]))

    # 2. تبويب العيادات
    def build_visits_tab(self):
        form = ttk.Frame(self.visits_tab)
        form.pack(fill="x", padx=10, pady=8)

        self.v_patient_var = tk.StringVar()
        self.v_dept_var = tk.StringVar(value="عيادة الباطنة والقلب")
        self.v_doctor_var = tk.StringVar()
        self.v_note_var = tk.StringVar()
        self.v_fee_var = tk.StringVar()

        ttk.Entry(form, textvariable=self.v_patient_var, width=16).pack(side="left", padx=3)
        ttk.Combobox(
            form,
            textvariable=self.v_dept_var,
            values=[
                "عيادة الباطنة والقلب",
                "عيادة النساء والتوليد",
                "عيادة الجراحة العامة",
                "عيادة الأسنان",
                "الطوارئ (24 ساعة)",
            ],
            width=20,
            state="readonly",
        ).pack(side="left", padx=3)
        self.v_doctor_combo = ttk.Combobox(form, textvariable=self.v_doctor_var, width=18, state="readonly")
        self.v_doctor_combo.pack(side="left", padx=3)
        ttk.Entry(form, textvariable=self.v_note_var, width=20).pack(side="left", padx=3)
        ttk.Entry(form, textvariable=self.v_fee_var, width=10).pack(side="left", padx=3)
        ttk.Button(form, text="إضافة كشف وفاتورة", command=self.add_visit).pack(side="left", padx=4)

        self.visits_tree = ttk.Treeview(
            self.visits_tab,
            columns=("patient", "dept", "doctor", "note", "fee", "status"),
            show="headings",
            height=13,
        )
        for col, title in [
            ("patient", "المريض"),
            ("dept", "العيادة"),
            ("doctor", "الطبيب"),
            ("note", "التشخيص / الإجراء"),
            ("fee", "القيمة"),
            ("status", "الحالة"),
        ]:
            self.visits_tree.heading(col, text=title)
        self.visits_tree.pack(fill="both", expand=True, padx=10, pady=6)

        ttk.Button(self.visits_tab, text="تبديل حالة الكشف", command=self.toggle_visit_status).pack(
            pady=4
        )

    def add_visit(self):
        patient = self.v_patient_var.get().strip()
        dept = self.v_dept_var.get().strip()
        doctor = self.v_doctor_var.get().strip()
        note = self.v_note_var.get().strip() or "كشف طبي"
        try:
            fee = float(self.v_fee_var.get().strip() or "0")
        except ValueError:
            messagebox.showwarning("تنبيه", "أدخل قيمة كشف صحيحة.")
            return

        if not patient or not doctor or fee <= 0:
            messagebox.showwarning("تنبيه", "أدخل اسم المريض واختر الطبيب وقيمة الكشف.")
            return

        self.data["visits"].insert(
            0,
            {
                "id": len(self.data["visits"]) + 101,
                "patient": patient,
                "dept": dept,
                "doctor": doctor,
                "note": note,
                "fee": fee,
                "done": False,
            },
        )
        self.data["invoices"].insert(
            0,
            {
                "id": f"INV-{1001 + len(self.data['invoices'])}",
                "patient": patient,
                "desc": f"{dept} - {note}",
                "doctor": doctor,
                "amount": fee,
                "paid": False,
            },
        )
        save_data(self.data)
        self.v_patient_var.set("")
        self.v_note_var.set("")
        self.v_fee_var.set("")
        self.refresh_visits()
        self.refresh_billing()
        self.refresh_doctors()

    def toggle_visit_status(self):
        sel = self.visits_tree.selection()
        if not sel:
            return
        idx = self.visits_tree.index(sel[0])
        self.data["visits"][idx]["done"] = not self.data["visits"][idx]["done"]
        save_data(self.data)
        self.refresh_visits()

    def refresh_visits(self):
        doc_names = [d["name"] for d in self.data["doctors"]]
        self.v_doctor_combo["values"] = doc_names
        if doc_names and self.v_doctor_var.get() not in doc_names:
            self.v_doctor_var.set(doc_names[0])

        self.visits_tree.delete(*self.visits_tree.get_children())
        for v in self.data["visits"]:
            st = "مكتمل" if v["done"] else "قيد التنفيذ"
            self.visits_tree.insert(
                "",
                "end",
                values=(v["patient"], v["dept"], v["doctor"], v["note"], f"{v['fee']:,.0f} ج.م", st),
            )

    # 3. تبويب المخازن
    def build_stock_tab(self):
        form = ttk.Frame(self.stock_tab)
        form.pack(fill="x", padx=10, pady=8)

        self.s_name_var = tk.StringVar()
        self.s_qty_var = tk.StringVar()
        self.s_min_var = tk.StringVar(value="10")
        self.s_price_var = tk.StringVar()

        ttk.Entry(form, textvariable=self.s_name_var, width=24).pack(side="left", padx=3)
        ttk.Entry(form, textvariable=self.s_qty_var, width=10).pack(side="left", padx=3)
        ttk.Entry(form, textvariable=self.s_min_var, width=10).pack(side="left", padx=3)
        ttk.Entry(form, textvariable=self.s_price_var, width=12).pack(side="left", padx=3)
        ttk.Button(form, text="إضافة صنف", command=self.add_stock_item).pack(side="left", padx=4)

        self.stock_tree = ttk.Treeview(
            self.stock_tab,
            columns=("name", "qty", "min", "price", "total", "status"),
            show="headings",
            height=13,
        )
        for col, title in [
            ("name", "الصنف"),
            ("qty", "الرصيد"),
            ("min", "الحد الأدنى"),
            ("price", "سعر الوحدة"),
            ("total", "الإجمالي"),
            ("status", "الحالة"),
        ]:
            self.stock_tree.heading(col, text=title)
        self.stock_tree.pack(fill="both", expand=True, padx=10, pady=6)

        actions = ttk.Frame(self.stock_tab)
        actions.pack(fill="x", padx=10, pady=4)
        ttk.Button(actions, text="صرف وحدة (-1)", command=lambda: self.adjust_stock(-1)).pack(
            side="left", padx=4
        )
        ttk.Button(actions, text="إضافة 5 وحدات (+5)", command=lambda: self.adjust_stock(5)).pack(
            side="left", padx=4
        )

    def add_stock_item(self):
        name = self.s_name_var.get().strip()
        try:
            qty = int(self.s_qty_var.get().strip())
            min_qty = int(self.s_min_var.get().strip())
            price = float(self.s_price_var.get().strip())
        except ValueError:
            messagebox.showwarning("تنبيه", "أدخل أرقامًا صحيحة للكمية والحد الأدنى والسعر.")
            return

        if not name:
            messagebox.showwarning("تنبيه", "أدخل اسم الصنف.")
            return

        self.data["stock"].append(
            {"id": len(self.data["stock"]) + 1, "name": name, "qty": qty, "min": min_qty, "price": price}
        )
        save_data(self.data)
        self.s_name_var.set("")
        self.s_qty_var.set("")
        self.s_price_var.set("")
        self.refresh_stock()

    def adjust_stock(self, delta: int):
        sel = self.stock_tree.selection()
        if not sel:
            return
        idx = self.stock_tree.index(sel[0])
        item = self.data["stock"][idx]
        if item["qty"] + delta < 0:
            messagebox.showwarning("تنبيه", "الرصيد غير كافٍ للصرف.")
            return
        item["qty"] += delta
        save_data(self.data)
        self.refresh_stock()

    def refresh_stock(self):
        self.stock_tree.delete(*self.stock_tree.get_children())
        for item in self.data["stock"]:
            total = item["qty"] * item["price"]
            st = "منخفض الرصيد" if item["qty"] <= item["min"] else "سليم"
            self.stock_tree.insert(
                "",
                "end",
                values=(
                    item["name"],
                    item["qty"],
                    item["min"],
                    f"{item['price']:,.0f} ج.م",
                    f"{total:,.0f} ج.م",
                    st,
                ),
            )

    # 4. تبويب الفواتير
    def build_billing_tab(self):
        form = ttk.Frame(self.billing_tab)
        form.pack(fill="x", padx=10, pady=8)

        self.i_patient_var = tk.StringVar()
        self.i_desc_var = tk.StringVar()
        self.i_doctor_var = tk.StringVar()
        self.i_amount_var = tk.StringVar()

        ttk.Entry(form, textvariable=self.i_patient_var, width=18).pack(side="left", padx=3)
        ttk.Entry(form, textvariable=self.i_desc_var, width=24).pack(side="left", padx=3)
        self.i_doctor_combo = ttk.Combobox(form, textvariable=self.i_doctor_var, width=18, state="readonly")
        self.i_doctor_combo.pack(side="left", padx=3)
        ttk.Entry(form, textvariable=self.i_amount_var, width=12).pack(side="left", padx=3)
        ttk.Button(form, text="إصدار فاتورة", command=self.add_invoice).pack(side="left", padx=4)

        self.inv_tree = ttk.Treeview(
            self.billing_tab,
            columns=("id", "patient", "desc", "doctor", "amount", "paid"),
            show="headings",
            height=13,
        )
        for col, title in [
            ("id", "الرقم"),
            ("patient", "المريض"),
            ("desc", "البيان"),
            ("doctor", "الطبيب"),
            ("amount", "القيمة"),
            ("paid", "الحالة"),
        ]:
            self.inv_tree.heading(col, text=title)
        self.inv_tree.pack(fill="both", expand=True, padx=10, pady=6)

        ttk.Button(self.billing_tab, text="تبديل حالة السداد", command=self.toggle_invoice_paid).pack(
            pady=4
        )

    def add_invoice(self):
        patient = self.i_patient_var.get().strip()
        desc = self.i_desc_var.get().strip()
        doctor = self.i_doctor_var.get().strip()
        try:
            amount = float(self.i_amount_var.get().strip())
        except ValueError:
            messagebox.showwarning("تنبيه", "أدخل قيمة فاتورة صحيحة.")
            return

        if not patient or not desc or amount <= 0:
            messagebox.showwarning("تنبيه", "أكمل بيانات الفاتورة.")
            return

        self.data["invoices"].insert(
            0,
            {
                "id": f"INV-{1001 + len(self.data['invoices'])}",
                "patient": patient,
                "desc": desc,
                "doctor": doctor,
                "amount": amount,
                "paid": False,
            },
        )
        save_data(self.data)
        self.i_patient_var.set("")
        self.i_desc_var.set("")
        self.i_amount_var.set("")
        self.refresh_billing()
        self.refresh_doctors()

    def toggle_invoice_paid(self):
        sel = self.inv_tree.selection()
        if not sel:
            return
        idx = self.inv_tree.index(sel[0])
        self.data["invoices"][idx]["paid"] = not self.data["invoices"][idx]["paid"]
        save_data(self.data)
        self.refresh_billing()

    def refresh_billing(self):
        doc_values = [""] + [d["name"] for d in self.data["doctors"]]
        self.i_doctor_combo["values"] = doc_values

        self.inv_tree.delete(*self.inv_tree.get_children())
        for inv in self.data["invoices"]:
            st = "مدفوعة" if inv["paid"] else "غير مدفوعة"
            self.inv_tree.insert(
                "",
                "end",
                values=(
                    inv["id"],
                    inv["patient"],
                    inv["desc"],
                    inv.get("doctor") or "—",
                    f"{inv['amount']:,.0f} ج.م",
                    st,
                ),
            )

    # 5. تبويب نسب الأطباء
    def build_doctors_tab(self):
        form = ttk.Frame(self.doctors_tab)
        form.pack(fill="x", padx=10, pady=8)

        self.d_name_var = tk.StringVar()
        self.d_spec_var = tk.StringVar()
        self.d_rate_var = tk.StringVar()

        ttk.Entry(form, textvariable=self.d_name_var, width=22).pack(side="left", padx=3)
        ttk.Entry(form, textvariable=self.d_spec_var, width=20).pack(side="left", padx=3)
        ttk.Entry(form, textvariable=self.d_rate_var, width=12).pack(side="left", padx=3)
        ttk.Button(form, text="إضافة طبيب", command=self.add_doctor).pack(side="left", padx=4)

        self.doc_tree = ttk.Treeview(
            self.doctors_tab,
            columns=("name", "spec", "rate", "rev", "share", "settled"),
            show="headings",
            height=13,
        )
        for col, title in [
            ("name", "الطبيب"),
            ("spec", "التخصص"),
            ("rate", "النسبة (%)"),
            ("rev", "الإيرادات"),
            ("share", "المستحق"),
            ("settled", "التسوية"),
        ]:
            self.doc_tree.heading(col, text=title)
        self.doc_tree.pack(fill="both", expand=True, padx=10, pady=6)

        ttk.Button(self.doctors_tab, text="تبديل حالة التسوية", command=self.toggle_doctor_settled).pack(
            pady=4
        )

    def add_doctor(self):
        name = self.d_name_var.get().strip()
        spec = self.d_spec_var.get().strip()
        try:
            rate = float(self.d_rate_var.get().strip())
        except ValueError:
            messagebox.showwarning("تنبيه", "أدخل نسبة صحيحة.")
            return

        if not name or not spec:
            messagebox.showwarning("تنبيه", "أدخل اسم الطبيب والتخصص.")
            return

        self.data["doctors"].append(
            {
                "id": len(self.data["doctors"]) + 1,
                "name": name,
                "spec": spec,
                "rate": rate,
                "settled": False,
            }
        )
        save_data(self.data)
        self.d_name_var.set("")
        self.d_spec_var.set("")
        self.d_rate_var.set("")
        self.refresh_doctors()
        self.refresh_visits()
        self.refresh_billing()

    def toggle_doctor_settled(self):
        sel = self.doc_tree.selection()
        if not sel:
            return