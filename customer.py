
import tkinter as tk
from tkinter import ttk, messagebox
from db import connect_db

class CustomerWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Customer Management")
        self.root.geometry("950x600")
        self.selected_id = None

        form = ttk.LabelFrame(root, text="Customer Information")
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Name").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        ttk.Label(form, text="Email").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        ttk.Label(form, text="Phone").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        ttk.Label(form, text="Address").grid(row=3, column=0, padx=5, pady=5, sticky="e")

        self.name = ttk.Entry(form, width=40)
        self.email = ttk.Entry(form, width=40)
        self.phone = ttk.Entry(form, width=40)
        self.address = ttk.Entry(form, width=40)

        self.name.grid(row=0, column=1, padx=5, pady=5)
        self.email.grid(row=1, column=1, padx=5, pady=5)
        self.phone.grid(row=2, column=1, padx=5, pady=5)
        self.address.grid(row=3, column=1, padx=5, pady=5)

        btns = ttk.Frame(root)
        btns.pack(fill="x", padx=10)

        ttk.Button(btns, text="Add", command=self.add_customer).pack(side="left", padx=5)
        ttk.Button(btns, text="Update", command=self.update_customer).pack(side="left", padx=5)
        ttk.Button(btns, text="Delete", command=self.delete_customer).pack(side="left", padx=5)
        ttk.Button(btns, text="Clear", command=self.clear_fields).pack(side="left", padx=5)
        ttk.Button(btns, text="Search", command=self.search_customer).pack(side="left", padx=5)
        ttk.Button(btns, text="Refresh", command=self.show_customer).pack(side="left", padx=5)

        self.table = ttk.Treeview(root, columns=("id","name","email","phone","address"), show="headings")
        for col, txt, w in [
            ("id","ID",60),("name","Name",180),("email","Email",220),
            ("phone","Phone",120),("address","Address",250)
        ]:
            self.table.heading(col, text=txt)
            self.table.column(col, width=w)
        self.table.pack(fill="both", expand=True, padx=10, pady=10)
        self.table.bind("<<TreeviewSelect>>", self.get_data)

        self.show_customer()

    def db(self):
        conn = connect_db()
        if conn is None:
            raise RuntimeError("Database connection failed.")
        return conn

    def clear_fields(self):
        self.selected_id = None
        for e in (self.name, self.email, self.phone, self.address):
            e.delete(0, tk.END)

    def show_customer(self):
        conn = self.db()
        cur = conn.cursor()
        cur.execute("SELECT CustomerID, Name, Email, Phone, Address FROM Customer ORDER BY CustomerID")
        rows = cur.fetchall()
        conn.close()
        self.table.delete(*self.table.get_children())
        for row in rows:
            self.table.insert("", tk.END, values=row)

    def add_customer(self):
        if not self.name.get().strip():
            messagebox.showerror("Error", "Name is required.")
            return
        conn = self.db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO Customer(Name,Email,Phone,Address) VALUES(%s,%s,%s,%s)",
            (self.name.get(), self.email.get(), self.phone.get(), self.address.get())
        )
        conn.commit()
        conn.close()
        self.clear_fields()
        self.show_customer()
        messagebox.showinfo("Success", "Customer added.")

    def get_data(self, event=None):
        sel = self.table.selection()
        if not sel:
            return
        vals = self.table.item(sel[0], "values")
        self.selected_id = vals[0]
        self.clear_fields()
        self.selected_id = vals[0]
        self.name.insert(0, vals[1])
        self.email.insert(0, vals[2])
        self.phone.insert(0, vals[3])
        self.address.insert(0, vals[4])

    def update_customer(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Select a customer.")
            return
        conn = self.db()
        cur = conn.cursor()
        cur.execute(
            """UPDATE Customer
               SET Name=%s, Email=%s, Phone=%s, Address=%s
               WHERE CustomerID=%s""",
            (self.name.get(), self.email.get(), self.phone.get(),
             self.address.get(), self.selected_id)
        )
        conn.commit()
        conn.close()
        self.show_customer()
        messagebox.showinfo("Success", "Customer updated.")

    def delete_customer(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Select a customer.")
            return
        if not messagebox.askyesno("Confirm", "Delete this customer?"):
            return
        conn = self.db()
        cur = conn.cursor()
        cur.execute("DELETE FROM Customer WHERE CustomerID=%s", (self.selected_id,))
        conn.commit()
        conn.close()
        self.clear_fields()
        self.show_customer()
        messagebox.showinfo("Success", "Customer deleted.")

    def search_customer(self):
        key = self.name.get().strip()
        conn = self.db()
        cur = conn.cursor()
        cur.execute(
            "SELECT CustomerID, Name, Email, Phone, Address FROM Customer WHERE Name LIKE %s",
            ("%" + key + "%",)
        )
        rows = cur.fetchall()
        conn.close()
        self.table.delete(*self.table.get_children())
        for row in rows:
            self.table.insert("", tk.END, values=row)

if __name__ == "__main__":
    root = tk.Tk()
    CustomerWindow(root)
    root.mainloop()
