
import tkinter as tk
from tkinter import ttk,messagebox
from db import connect_db

class PublisherWindow:
    def __init__(self,root):
        self.root=root
        self.root.title("Publisher Management")
        self.root.geometry("950x580")
        self.selected_id=None

        frm=ttk.LabelFrame(root,text="Publisher Information")
        frm.pack(fill="x",padx=10,pady=10)

        labels=["Publisher Name","Email","Phone"]
        for i,l in enumerate(labels):
            ttk.Label(frm,text=l).grid(row=i,column=0,padx=5,pady=5,sticky="e")

        self.name=ttk.Entry(frm,width=40)
        self.email=ttk.Entry(frm,width=40)
        self.phone=ttk.Entry(frm,width=40)

        self.name.grid(row=0,column=1,padx=5,pady=5)
        self.email.grid(row=1,column=1,padx=5,pady=5)
        self.phone.grid(row=2,column=1,padx=5,pady=5)

        btn=ttk.Frame(root)
        btn.pack(fill="x",padx=10)

        ttk.Button(btn,text="Add",command=self.add).pack(side="left",padx=5)
        ttk.Button(btn,text="Update",command=self.update).pack(side="left",padx=5)
        ttk.Button(btn,text="Delete",command=self.delete).pack(side="left",padx=5)
        ttk.Button(btn,text="Clear",command=self.clear).pack(side="left",padx=5)
        ttk.Button(btn,text="Search",command=self.search).pack(side="left",padx=5)
        ttk.Button(btn,text="Refresh",command=self.show).pack(side="left",padx=5)

        self.table=ttk.Treeview(root,columns=("id","name","email","phone"),show="headings")
        cols=[("id","ID",60),("name","Publisher",250),("email","Email",280),("phone","Phone",150)]
        for c,t,w in cols:
            self.table.heading(c,text=t)
            self.table.column(c,width=w)
        self.table.pack(fill="both",expand=True,padx=10,pady=10)
        self.table.bind("<<TreeviewSelect>>",self.select)
        self.show()

    def db(self):
        conn=connect_db()
        if conn is None:
            raise RuntimeError("Database connection failed.")
        return conn

    def clear(self):
        self.selected_id=None
        for e in (self.name,self.email,self.phone):
            e.delete(0,tk.END)

    def show(self):
        conn=self.db(); cur=conn.cursor()
        cur.execute("SELECT PublisherID,PublisherName,Email,Phone FROM Publisher ORDER BY PublisherID")
        rows=cur.fetchall(); conn.close()
        self.table.delete(*self.table.get_children())
        for r in rows:
            self.table.insert("",tk.END,values=r)

    def add(self):
        if not self.name.get().strip():
            messagebox.showerror("Error","Publisher name is required.")
            return
        conn=self.db(); cur=conn.cursor()
        cur.execute("INSERT INTO Publisher(PublisherName,Email,Phone) VALUES(%s,%s,%s)",
                    (self.name.get(),self.email.get(),self.phone.get()))
        conn.commit(); conn.close()
        self.clear(); self.show()
        messagebox.showinfo("Success","Publisher added.")

    def select(self,e=None):
        s=self.table.selection()
        if not s:return
        v=self.table.item(s[0],"values")
        self.clear()
        self.selected_id=v[0]
        self.name.insert(0,v[1]); self.email.insert(0,v[2]); self.phone.insert(0,v[3])

    def update(self):
        if not self.selected_id:
            messagebox.showwarning("Warning","Select a publisher.")
            return
        conn=self.db(); cur=conn.cursor()
        cur.execute("""UPDATE Publisher
                    SET PublisherName=%s,Email=%s,Phone=%s
                    WHERE PublisherID=%s""",
                    (self.name.get(),self.email.get(),self.phone.get(),self.selected_id))
        conn.commit(); conn.close()
        self.show()
        messagebox.showinfo("Success","Publisher updated.")

    def delete(self):
        if not self.selected_id:return
        if not messagebox.askyesno("Confirm","Delete this publisher?"): return
        conn=self.db(); cur=conn.cursor()
        cur.execute("DELETE FROM Publisher WHERE PublisherID=%s",(self.selected_id,))
        conn.commit(); conn.close()
        self.clear(); self.show()
        messagebox.showinfo("Success","Publisher deleted.")

    def search(self):
        conn=self.db(); cur=conn.cursor()
        cur.execute("""SELECT PublisherID,PublisherName,Email,Phone
                    FROM Publisher
                    WHERE PublisherName LIKE %s""",
                    ("%"+self.name.get()+"%",))
        rows=cur.fetchall(); conn.close()
        self.table.delete(*self.table.get_children())
        for r in rows:
            self.table.insert("",tk.END,values=r)

if __name__=="__main__":
    root=tk.Tk()
    PublisherWindow(root)
    root.mainloop()
