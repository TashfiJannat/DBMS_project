
import tkinter as tk
from tkinter import ttk,messagebox
from db import connect_db

class AuthorWindow:
    def __init__(self,root):
        self.root=root
        self.root.title("Author Management")
        self.root.geometry("850x550")
        self.selected_id=None

        frm=ttk.LabelFrame(root,text="Author Information")
        frm.pack(fill="x",padx=10,pady=10)

        ttk.Label(frm,text="Author Name").grid(row=0,column=0,padx=5,pady=5)
        ttk.Label(frm,text="Country").grid(row=1,column=0,padx=5,pady=5)

        self.name=ttk.Entry(frm,width=40)
        self.country=ttk.Entry(frm,width=40)
        self.name.grid(row=0,column=1,padx=5,pady=5)
        self.country.grid(row=1,column=1,padx=5,pady=5)

        b=ttk.Frame(root); b.pack(fill="x",padx=10)
        for t,c in [("Add",self.add),("Update",self.update),("Delete",self.delete),
                    ("Clear",self.clear),("Search",self.search),("Refresh",self.show)]:
            ttk.Button(b,text=t,command=c).pack(side="left",padx=5)

        self.table=ttk.Treeview(root,columns=("id","name","country"),show="headings")
        for col,txt,w in [("id","ID",60),("name","Author",250),("country","Country",200)]:
            self.table.heading(col,text=txt); self.table.column(col,width=w)
        self.table.pack(fill="both",expand=True,padx=10,pady=10)
        self.table.bind("<<TreeviewSelect>>",self.select)
        self.show()

    def db(self):
        return connect_db()

    def clear(self):
        self.selected_id=None
        self.name.delete(0,tk.END)
        self.country.delete(0,tk.END)

    def show(self):
        conn=self.db(); cur=conn.cursor()
        cur.execute("SELECT AuthorID,AuthorName,Country FROM Author ORDER BY AuthorID")
        rows=cur.fetchall(); conn.close()
        self.table.delete(*self.table.get_children())
        for r in rows: self.table.insert("",tk.END,values=r)

    def add(self):
        if not self.name.get().strip():
            messagebox.showerror("Error","Author name required"); return
        conn=self.db(); cur=conn.cursor()
        cur.execute("INSERT INTO Author(AuthorName,Country) VALUES(%s,%s)",
                    (self.name.get(),self.country.get()))
        conn.commit(); conn.close()
        self.clear(); self.show()

    def select(self,e=None):
        s=self.table.selection()
        if not s: return
        v=self.table.item(s[0],"values")
        self.clear(); self.selected_id=v[0]
        self.name.insert(0,v[1]); self.country.insert(0,v[2])

    def update(self):
        if not self.selected_id: return
        conn=self.db(); cur=conn.cursor()
        cur.execute("UPDATE Author SET AuthorName=%s,Country=%s WHERE AuthorID=%s",
                    (self.name.get(),self.country.get(),self.selected_id))
        conn.commit(); conn.close(); self.show()

    def delete(self):
        if not self.selected_id: return
        if not messagebox.askyesno("Confirm","Delete author?"): return
        conn=self.db(); cur=conn.cursor()
        cur.execute("DELETE FROM Author WHERE AuthorID=%s",(self.selected_id,))
        conn.commit(); conn.close(); self.clear(); self.show()

    def search(self):
        conn=self.db(); cur=conn.cursor()
        cur.execute("SELECT AuthorID,AuthorName,Country FROM Author WHERE AuthorName LIKE %s",
                    ("%"+self.name.get()+"%",))
        rows=cur.fetchall(); conn.close()
        self.table.delete(*self.table.get_children())
        for r in rows: self.table.insert("",tk.END,values=r)

if __name__=="__main__":
    root=tk.Tk()
    AuthorWindow(root)
    root.mainloop()
