
import tkinter as tk
from tkinter import ttk, messagebox
from db import connect_db


class CategoryWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Category Management")
        self.root.geometry("900x550")
        self.selected_id = None

        form = ttk.LabelFrame(root, text="Category Information")
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Category Name").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        ttk.Label(form, text="Description").grid(row=1, column=0, padx=5, pady=5, sticky="e")

        self.category_name = ttk.Entry(form, width=40)
        self.description = ttk.Entry(form, width=40)

        self.category_name.grid(row=0, column=1, padx=5, pady=5)
        self.description.grid(row=1, column=1, padx=5, pady=5)

        btn_frame = ttk.Frame(root)
        btn_frame.pack(fill="x", padx=10)

        ttk.Button(btn_frame, text="Add", command=self.add_category).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Update", command=self.update_category).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete", command=self.delete_category).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Clear", command=self.clear_fields).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Search", command=self.search_category).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Refresh", command=self.show_categories).pack(side="left", padx=5)

        self.table = ttk.Treeview(
            root,
            columns=("id", "name", "description"),
            show="headings"
        )

        self.table.heading("id", text="ID")
        self.table.heading("name", text="Category Name")
        self.table.heading("description", text="Description")

        self.table.column("id", width=70)
        self.table.column("name", width=250)
        self.table.column("description", width=500)

        self.table.pack(fill="both", expand=True, padx=10, pady=10)

        self.table.bind("<<TreeviewSelect>>", self.select_category)

        self.show_categories()

    def db(self):
        conn = connect_db()
        if conn is None:
            raise RuntimeError("Database connection failed.")
        return conn

    def clear_fields(self):
        self.selected_id = None
        self.category_name.delete(0, tk.END)
        self.description.delete(0, tk.END)

    def show_categories(self):
        conn = self.db()
        cur = conn.cursor()
        cur.execute("SELECT CategoryID, CategoryName, Description FROM Category ORDER BY CategoryID")
        rows = cur.fetchall()
        conn.close()

        self.table.delete(*self.table.get_children())

        for row in rows:
            self.table.insert("", tk.END, values=row)

    def add_category(self):
        if self.category_name.get().strip() == "":
            messagebox.showerror("Error", "Category name is required.")
            return

        conn = self.db()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO Category(CategoryName, Description) VALUES(%s,%s)",
            (self.category_name.get(), self.description.get())
        )

        conn.commit()
        conn.close()

        self.clear_fields()
        self.show_categories()

        messagebox.showinfo("Success", "Category added successfully.")

    def select_category(self, event=None):
        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(selected[0], "values")

        self.clear_fields()

        self.selected_id = values[0]

        self.category_name.insert(0, values[1])
        self.description.insert(0, values[2])

    def update_category(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Select a category first.")
            return

        conn = self.db()
        cur = conn.cursor()

        cur.execute(
            """
            UPDATE Category
            SET CategoryName=%s,
                Description=%s
            WHERE CategoryID=%s
            """,
            (
                self.category_name.get(),
                self.description.get(),
                self.selected_id
            )
        )

        conn.commit()
        conn.close()

        self.show_categories()

        messagebox.showinfo("Success", "Category updated successfully.")

    def delete_category(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Select a category first.")
            return

        if not messagebox.askyesno("Confirm", "Delete this category?"):
            return

        conn = self.db()
        cur = conn.cursor()

        cur.execute(
            "DELETE FROM Category WHERE CategoryID=%s",
            (self.selected_id,)
        )

        conn.commit()
        conn.close()

        self.clear_fields()
        self.show_categories()

        messagebox.showinfo("Success", "Category deleted successfully.")

    def search_category(self):
        conn = self.db()
        cur = conn.cursor()

        cur.execute(
            """
            SELECT CategoryID, CategoryName, Description
            FROM Category
            WHERE CategoryName LIKE %s
            """,
            ("%" + self.category_name.get() + "%",)
        )

        rows = cur.fetchall()
        conn.close()

        self.table.delete(*self.table.get_children())

        for row in rows:
            self.table.insert("", tk.END, values=row)


if __name__ == "__main__":
    root = tk.Tk()
    CategoryWindow(root)
    root.mainloop()
