from __future__ import annotations

import re
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .database import DebtDatabase
from .time_utils import format_bangkok_jakarta_clock, today_bangkok_jakarta


THEMES = {
    "light": {
        "bg": "#f5f7fb",
        "surface": "#ffffff",
        "surface_alt": "#eef3f9",
        "text": "#182230",
        "muted": "#667085",
        "border": "#d9e2ec",
        "primary": "#2563eb",
        "primary_active": "#1d4ed8",
        "button": "#eef3f9",
        "button_active": "#e2e8f0",
        "danger_bg": "#fee2e2",
        "danger_active": "#fecaca",
        "danger": "#dc2626",
        "success": "#0f766e",
        "warning": "#b45309",
        "selection": "#dbeafe",
        "entry": "#ffffff",
    },
    "dark": {
        "bg": "#111827",
        "surface": "#1f2937",
        "surface_alt": "#2f3b4d",
        "text": "#f8fafc",
        "muted": "#b6c2d2",
        "border": "#3f4b5f",
        "primary": "#3b82f6",
        "primary_active": "#60a5fa",
        "button": "#334155",
        "button_active": "#475569",
        "danger_bg": "#4c1d1d",
        "danger_active": "#7f1d1d",
        "danger": "#fecaca",
        "success": "#5eead4",
        "warning": "#facc15",
        "selection": "#1e40af",
        "entry": "#172033",
    },
}


def format_rupiah(value: int) -> str:
    return "Rp " + f"{value:,}".replace(",", ".")


def parse_amount(value: str) -> int:
    cleaned = re.sub(r"[^0-9]", "", value)
    if not cleaned:
        raise ValueError("Jumlah wajib diisi.")
    amount = int(cleaned)
    if amount < 0:
        raise ValueError("Jumlah tidak boleh negatif.")
    return amount


def validate_date(value: str) -> str:
    try:
        parsed = datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("Tanggal wajib memakai format YYYY-MM-DD.") from exc
    return parsed.isoformat()


class UtangApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("UtangApp")
        self.geometry("1120x720")
        self.minsize(960, 620)

        self.db = DebtDatabase()
        self.selected_id: int | None = None
        self.clock_job: str | None = None

        self.dark_mode_var = tk.BooleanVar(value=False)
        self.kind_var = tk.StringVar(value="Utang")
        self.person_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.due_date_var = tk.StringVar(value=today_bangkok_jakarta())
        self.status_var = tk.StringVar(value="Belum Lunas")
        self.notes_var = tk.StringVar()

        self.search_var = tk.StringVar()
        self.filter_kind_var = tk.StringVar(value="Semua")
        self.filter_status_var = tk.StringVar(value="Semua")
        self.clock_var = tk.StringVar()
        self.feedback_var = tk.StringVar(value=f"Database: {self.db.db_path}")

        self.summary_labels: dict[str, ttk.Label] = {}
        self.configure(bg=self._colors["bg"])
        self._configure_style()
        self._build_layout()
        self._bind_events()
        self.update_clock()
        self.refresh()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    @property
    def _colors(self) -> dict[str, str]:
        return THEMES["dark" if self.dark_mode_var.get() else "light"]

    def _configure_style(self) -> None:
        colors = self._colors
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        default_font = ("Segoe UI", 10)
        heading_font = ("Segoe UI Semibold", 11)

        style.configure(".", font=default_font, background=colors["bg"], foreground=colors["text"])
        style.configure("TFrame", background=colors["bg"])
        style.configure("Surface.TFrame", background=colors["surface"])
        style.configure("Muted.TLabel", background=colors["bg"], foreground=colors["muted"])
        style.configure("Surface.TLabel", background=colors["surface"], foreground=colors["text"])
        style.configure("SurfaceMuted.TLabel", background=colors["surface"], foreground=colors["muted"])
        style.configure("Header.TLabel", background=colors["bg"], foreground=colors["text"], font=("Segoe UI Semibold", 24))
        style.configure("SubHeader.TLabel", background=colors["bg"], foreground=colors["muted"], font=("Segoe UI", 10))
        style.configure("Clock.TLabel", background=colors["bg"], foreground=colors["muted"], font=("Segoe UI Semibold", 10))
        style.configure("CardTitle.TLabel", background=colors["surface"], foreground=colors["muted"], font=("Segoe UI Semibold", 9))
        style.configure("CardValue.TLabel", background=colors["surface"], foreground=colors["text"], font=("Segoe UI Semibold", 18))
        style.configure("Status.TLabel", background=colors["surface_alt"], foreground=colors["muted"], padding=(10, 6))

        style.configure(
            "TEntry",
            fieldbackground=colors["entry"],
            foreground=colors["text"],
            bordercolor=colors["border"],
            lightcolor=colors["border"],
            darkcolor=colors["border"],
            padding=8,
        )
        style.configure(
            "TCombobox",
            fieldbackground=colors["entry"],
            background=colors["entry"],
            foreground=colors["text"],
            bordercolor=colors["border"],
            arrowcolor=colors["text"],
            padding=6,
        )

        style.configure(
            "Primary.TButton",
            background=colors["primary"],
            foreground="#ffffff",
            borderwidth=0,
            padding=(14, 9),
            font=heading_font,
        )
        style.map("Primary.TButton", background=[("active", colors["primary_active"]), ("pressed", colors["primary_active"])])
        style.configure("TButton", background=colors["button"], foreground=colors["text"], borderwidth=0, padding=(12, 8))
        style.map("TButton", background=[("active", colors["button_active"]), ("pressed", colors["button_active"])])
        style.configure("Danger.TButton", background=colors["danger_bg"], foreground=colors["danger"], borderwidth=0, padding=(12, 8))
        style.map("Danger.TButton", background=[("active", colors["danger_active"])])

        style.configure(
            "Treeview",
            background=colors["surface"],
            fieldbackground=colors["surface"],
            foreground=colors["text"],
            rowheight=34,
            bordercolor=colors["border"],
            borderwidth=0,
        )
        style.configure("Treeview.Heading", background=colors["surface_alt"], foreground=colors["text"], font=heading_font, padding=8)
        style.map("Treeview", background=[("selected", colors["selection"])], foreground=[("selected", colors["text"])])

    def _build_layout(self) -> None:
        root = ttk.Frame(self, padding=24)
        root.pack(fill=tk.BOTH, expand=True)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(2, weight=1)

        self._build_header(root)
        self._build_summary(root)
        self._build_content(root)
        self._build_status(root)

    def _build_header(self, parent: ttk.Frame) -> None:
        header = ttk.Frame(parent)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.columnconfigure(0, weight=1)

        ttk.Label(header, text="UtangApp", style="Header.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="Catat utang dan piutang tanpa spreadsheet berantakan.",
            style="SubHeader.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        header_tools = ttk.Frame(header)
        header_tools.grid(row=0, column=1, rowspan=2, sticky="e")
        ttk.Label(header_tools, textvariable=self.clock_var, style="Clock.TLabel").grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="e",
            pady=(0, 8),
        )
        self.theme_button = ttk.Button(header_tools, text="Mode Gelap", command=self.toggle_theme)
        self.theme_button.grid(row=1, column=0, padx=(0, 10))
        ttk.Button(header_tools, text="Export CSV", command=self.export_csv).grid(row=1, column=1)

    def _build_summary(self, parent: ttk.Frame) -> None:
        cards = ttk.Frame(parent)
        cards.grid(row=1, column=0, sticky="ew", pady=(0, 18))
        for column in range(4):
            cards.columnconfigure(column, weight=1, uniform="cards")

        definitions = [
            ("utang_open", "Total Utang", "Rp 0"),
            ("piutang_open", "Total Piutang", "Rp 0"),
            ("open_count", "Belum Lunas", "0 catatan"),
            ("due_count", "Jatuh Tempo", "0 catatan"),
        ]

        for column, (key, title, initial_value) in enumerate(definitions):
            card = ttk.Frame(cards, style="Surface.TFrame", padding=16)
            card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 10, 0))
            ttk.Label(card, text=title.upper(), style="CardTitle.TLabel").pack(anchor="w")
            label = ttk.Label(card, text=initial_value, style="CardValue.TLabel")
            label.pack(anchor="w", pady=(7, 0))
            self.summary_labels[key] = label

    def _build_content(self, parent: ttk.Frame) -> None:
        content = ttk.Frame(parent)
        content.grid(row=2, column=0, sticky="nsew")
        content.columnconfigure(0, weight=0)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        self._build_form(content)
        self._build_table(content)

    def _build_form(self, parent: ttk.Frame) -> None:
        form = ttk.Frame(parent, style="Surface.TFrame", padding=18)
        form.grid(row=0, column=0, sticky="ns", padx=(0, 18))
        form.columnconfigure(0, weight=1)

        ttk.Label(form, text="Detail Catatan", style="Surface.TLabel", font=("Segoe UI Semibold", 14)).grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, 14),
        )

        self._labeled_combobox(form, "Tipe", self.kind_var, ["Utang", "Piutang"], 1)
        self._labeled_entry(form, "Nama", self.person_var, 3)
        self._labeled_entry(form, "Jumlah", self.amount_var, 5)
        self._labeled_entry(form, "Jatuh Tempo", self.due_date_var, 7)
        self._labeled_combobox(form, "Status", self.status_var, ["Belum Lunas", "Lunas"], 9)
        self._labeled_entry(form, "Catatan", self.notes_var, 11)

        actions = ttk.Frame(form, style="Surface.TFrame")
        actions.grid(row=13, column=0, sticky="ew", pady=(18, 0))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)

        ttk.Button(actions, text="Simpan", style="Primary.TButton", command=self.save_record).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 8),
        )
        ttk.Button(actions, text="Baru", command=self.clear_form).grid(row=0, column=1, sticky="ew")
        ttk.Button(form, text="Tandai Lunas / Belum", command=self.toggle_selected).grid(
            row=14,
            column=0,
            sticky="ew",
            pady=(10, 0),
        )
        ttk.Button(form, text="Hapus", style="Danger.TButton", command=self.delete_selected).grid(
            row=15,
            column=0,
            sticky="ew",
            pady=(10, 0),
        )

        hint = ttk.Label(
            form,
            text="Format tanggal: YYYY-MM-DD",
            style="SurfaceMuted.TLabel",
        )
        hint.grid(row=16, column=0, sticky="w", pady=(18, 0))

    def _labeled_entry(self, parent: ttk.Frame, label: str, variable: tk.StringVar, row: int) -> None:
        ttk.Label(parent, text=label, style="Surface.TLabel").grid(row=row, column=0, sticky="w", pady=(8, 4))
        ttk.Entry(parent, textvariable=variable, width=30).grid(row=row + 1, column=0, sticky="ew")

    def _labeled_combobox(
        self,
        parent: ttk.Frame,
        label: str,
        variable: tk.StringVar,
        values: list[str],
        row: int,
    ) -> None:
        ttk.Label(parent, text=label, style="Surface.TLabel").grid(row=row, column=0, sticky="w", pady=(8, 4))
        combo = ttk.Combobox(parent, textvariable=variable, values=values, state="readonly", width=28)
        combo.grid(row=row + 1, column=0, sticky="ew")

    def _build_table(self, parent: ttk.Frame) -> None:
        table_area = ttk.Frame(parent, style="Surface.TFrame", padding=18)
        table_area.grid(row=0, column=1, sticky="nsew")
        table_area.columnconfigure(0, weight=1)
        table_area.rowconfigure(2, weight=1)

        filters = ttk.Frame(table_area, style="Surface.TFrame")
        filters.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        filters.columnconfigure(0, weight=1)

        search = ttk.Entry(filters, textvariable=self.search_var)
        search.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        search.insert(0, "")

        ttk.Combobox(
            filters,
            textvariable=self.filter_kind_var,
            values=["Semua", "Utang", "Piutang"],
            state="readonly",
            width=12,
        ).grid(row=0, column=1, padx=(0, 10))
        ttk.Combobox(
            filters,
            textvariable=self.filter_status_var,
            values=["Semua", "Belum Lunas", "Lunas"],
            state="readonly",
            width=14,
        ).grid(row=0, column=2)

        ttk.Label(
            table_area,
            text="Daftar Catatan",
            style="Surface.TLabel",
            font=("Segoe UI Semibold", 14),
        ).grid(row=1, column=0, sticky="w", pady=(0, 10))

        tree_frame = ttk.Frame(table_area, style="Surface.TFrame")
        tree_frame.grid(row=2, column=0, sticky="nsew")
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        columns = ("id", "kind", "person", "amount", "due_date", "status", "notes")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree["displaycolumns"] = ("kind", "person", "amount", "due_date", "status", "notes")

        headings = {
            "kind": "Tipe",
            "person": "Nama",
            "amount": "Jumlah",
            "due_date": "Jatuh Tempo",
            "status": "Status",
            "notes": "Catatan",
        }
        widths = {
            "kind": 90,
            "person": 170,
            "amount": 130,
            "due_date": 120,
            "status": 120,
            "notes": 260,
        }
        for column, text in headings.items():
            self.tree.heading(column, text=text)
            self.tree.column(column, width=widths[column], minwidth=80, anchor=tk.W)
        self.tree.column("id", width=0, minwidth=0, stretch=False)

        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        colors = self._colors
        self.tree.tag_configure("overdue", foreground=colors["warning"])
        self.tree.tag_configure("paid", foreground=colors["success"])

    def _build_status(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, textvariable=self.feedback_var, style="Muted.TLabel").grid(
            row=3,
            column=0,
            sticky="ew",
            pady=(14, 0),
        )

    def _bind_events(self) -> None:
        self.search_var.trace_add("write", lambda *_: self.refresh())
        self.filter_kind_var.trace_add("write", lambda *_: self.refresh())
        self.filter_status_var.trace_add("write", lambda *_: self.refresh())
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        self.tree.bind("<Double-1>", lambda _event: self.toggle_selected())

    def update_clock(self) -> None:
        self.clock_var.set(format_bangkok_jakarta_clock())
        self.clock_job = self.after(1000, self.update_clock)

    def toggle_theme(self) -> None:
        self.dark_mode_var.set(not self.dark_mode_var.get())
        self.apply_theme()

    def apply_theme(self) -> None:
        colors = self._colors
        self.configure(bg=colors["bg"])
        self._configure_style()
        self.theme_button.configure(text="Mode Terang" if self.dark_mode_var.get() else "Mode Gelap")
        self.tree.tag_configure("overdue", foreground=colors["warning"])
        self.tree.tag_configure("paid", foreground=colors["success"])
        self.refresh()

    def refresh(self) -> None:
        records = self.db.list_records(
            query=self.search_var.get(),
            kind=self.filter_kind_var.get(),
            status=self.filter_status_var.get(),
        )
        for item in self.tree.get_children():
            self.tree.delete(item)

        today = today_bangkok_jakarta()
        for record in records:
            tags: tuple[str, ...] = ()
            if record.status == "Lunas":
                tags = ("paid",)
            elif record.due_date <= today:
                tags = ("overdue",)
            self.tree.insert(
                "",
                tk.END,
                iid=str(record.id),
                values=(
                    record.id,
                    record.kind,
                    record.person,
                    format_rupiah(record.amount),
                    record.due_date,
                    record.status,
                    record.notes,
                ),
                tags=tags,
            )
        self._refresh_summary()

    def _refresh_summary(self) -> None:
        summary = self.db.get_summary()
        self.summary_labels["utang_open"].configure(text=format_rupiah(summary["utang_open"]))
        self.summary_labels["piutang_open"].configure(text=format_rupiah(summary["piutang_open"]))
        self.summary_labels["open_count"].configure(text=f"{summary['open_count']} catatan")
        self.summary_labels["due_count"].configure(text=f"{summary['due_count']} catatan")

    def on_tree_select(self, _event: tk.Event[tk.Widget] | None = None) -> None:
        selection = self.tree.selection()
        if not selection:
            return
        record_id = int(selection[0])
        records = self.db.list_records()
        record = next((item for item in records if item.id == record_id), None)
        if record is None:
            return
        self.selected_id = record.id
        self.kind_var.set(record.kind)
        self.person_var.set(record.person)
        self.amount_var.set(str(record.amount))
        self.due_date_var.set(record.due_date)
        self.status_var.set(record.status)
        self.notes_var.set(record.notes)
        self.feedback_var.set(f"Mengedit catatan #{record.id}")

    def save_record(self) -> None:
        try:
            person = self.person_var.get().strip()
            if not person:
                raise ValueError("Nama wajib diisi.")
            amount = parse_amount(self.amount_var.get())
            due_date = validate_date(self.due_date_var.get())
            kind = self.kind_var.get()
            status = self.status_var.get()
            notes = self.notes_var.get().strip()
        except ValueError as exc:
            messagebox.showwarning("Data belum lengkap", str(exc))
            return

        if self.selected_id is None:
            record_id = self.db.add_record(
                kind=kind,
                person=person,
                amount=amount,
                due_date=due_date,
                status=status,
                notes=notes,
            )
            self.feedback_var.set(f"Catatan #{record_id} ditambahkan.")
        else:
            self.db.update_record(
                self.selected_id,
                kind=kind,
                person=person,
                amount=amount,
                due_date=due_date,
                status=status,
                notes=notes,
            )
            self.feedback_var.set(f"Catatan #{self.selected_id} diperbarui.")

        self.clear_form(keep_feedback=True)
        self.refresh()

    def clear_form(self, keep_feedback: bool = False) -> None:
        self.selected_id = None
        self.tree.selection_remove(self.tree.selection())
        self.kind_var.set("Utang")
        self.person_var.set("")
        self.amount_var.set("")
        self.due_date_var.set(today_bangkok_jakarta())
        self.status_var.set("Belum Lunas")
        self.notes_var.set("")
        if not keep_feedback:
            self.feedback_var.set(f"Database: {self.db.db_path}")

    def _selected_record_id(self) -> int | None:
        selection = self.tree.selection()
        if selection:
            return int(selection[0])
        return self.selected_id

    def toggle_selected(self) -> None:
        record_id = self._selected_record_id()
        if record_id is None:
            messagebox.showinfo("Pilih catatan", "Pilih satu catatan terlebih dahulu.")
            return
        self.db.toggle_status(record_id)
        self.feedback_var.set(f"Status catatan #{record_id} diubah.")
        self.clear_form(keep_feedback=True)
        self.refresh()

    def delete_selected(self) -> None:
        record_id = self._selected_record_id()
        if record_id is None:
            messagebox.showinfo("Pilih catatan", "Pilih satu catatan terlebih dahulu.")
            return
        confirmed = messagebox.askyesno("Hapus catatan", f"Hapus catatan #{record_id}?")
        if not confirmed:
            return
        self.db.delete_record(record_id)
        self.feedback_var.set(f"Catatan #{record_id} dihapus.")
        self.clear_form(keep_feedback=True)
        self.refresh()

    def export_csv(self) -> None:
        records = self.db.list_records(
            query=self.search_var.get(),
            kind=self.filter_kind_var.get(),
            status=self.filter_status_var.get(),
        )
        if not records:
            messagebox.showinfo("Export CSV", "Tidak ada data untuk diexport.")
            return

        target = filedialog.asksaveasfilename(
            title="Simpan CSV",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
            initialfile=f"utang-{today_bangkok_jakarta()}.csv",
        )
        if not target:
            return
        self.db.export_csv(Path(target), records)
        self.feedback_var.set(f"CSV tersimpan: {target}")

    def on_close(self) -> None:
        if self.clock_job is not None:
            try:
                self.after_cancel(self.clock_job)
            except tk.TclError:
                pass
        self.db.close()
        self.destroy()
