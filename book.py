
import tkinter as tk
from tkinter import ttk, messagebox
from db import connect_db

class BookWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Management")
        self.root.geometry("1100x600")
        self.selected_id=None

        form=ttk.LabelFrame(root,text="Book Information")
        form.pack(fill="x",padx=10,pady=10)

        labels=["Title","ISBN","Price","Stock","Author","Category","Publisher"]
        for i,l in enumerate(labels):
            ttk.Label(form,text=l).grid(row=i//2,column=(i%2)*2,padx=5,pady=5,sticky="e")

        self.title=ttk.Entry(form,width=35)
        self.isbn=ttk.Entry(form,width=35)
        self.price=ttk.Entry(form,width=35)
        self.stock=ttk.Entry(form,width=35)
        self.author=ttk.Combobox(form,width=32,state="readonly")
        self.category=ttk.Combobox(form,width=32,state="readonly")
        self.publisher=ttk.Combobox(form,width=32,state="readonly")

        widgets=[self.title,self.isbn,self.price,self.stock,self.author,self.category,self.publisher]
        pos=[(0,1),(0,3),(1,1),(1,3),(2,1),(2,3),(3,1)]
        for w,p in zip(widgets,pos):
            w.grid(row=p[0],column=p[1],padx=5,pady=5)

        bf=ttk.Frame(root); bf.pack(fill="x",padx=10)
        for t,c in [("Add",self.add),("Update",self.update),("Delete",self.delete),
                    ("Clear",self.clear),("Search",self.search),("Refresh",self.show)]:
            ttk.Button(bf,text=t,command=c).pack(side="left",padx=5)

        self.table=ttk.Treeview(root,columns=("id","title","isbn","price","stock","author","category","publisher"),show="headings")
        for c,h,w in [("id","ID",50),("title","Title",180),("isbn","ISBN",120),("price","Price",80),
                      ("stock","Stock",70),("author","Author",140),("category","Category",140),("publisher","Publisher",160)]:
            self.table.heading(c,text=h); self.table.column(c,width=w)
        self.table.pack(fill="both",expand=True,padx=10,pady=10)
        self.table.bind("<<TreeviewSelect>>",self.select)
        self.load_lists(); self.show()

    def db(self): return connect_db()

    def load_lists(self):
        conn=self.db(); cur=conn.cursor()
        cur.execute("SELECT AuthorName FROM Author"); self.author["values"]=[r[0] for r in cur.fetchall()]
        cur.execute("SELECT CategoryName FROM Category"); self.category["values"]=[r[0] for r in cur.fetchall()]
        cur.execute("SELECT PublisherName FROM Publisher"); self.publisher["values"]=[r[0] for r in cur.fetchall()]
        conn.close()

    def get_id(self,table,idcol,namecol,val):
        conn=self.db(); cur=conn.cursor()
        cur.execute(f"SELECT {idcol} FROM {table} WHERE {namecol}=%s",(val,))
        r=cur.fetchone(); conn.close()
        return r[0] if r else None

    def clear(self):
        self.selected_id=None
        for e in [self.title,self.isbn,self.price,self.stock]:
            e.delete(0,tk.END)
        self.author.set(""); self.category.set(""); self.publisher.set("")

    def show(self):
        conn=self.db(); cur=conn.cursor()
        cur.execute("""SELECT b.BookID,b.Title,b.ISBN,b.Price,b.Stock,
                    a.AuthorName,c.CategoryName,p.PublisherName
                    FROM Book b
                    LEFT JOIN Author a ON b.AuthorID=a.AuthorID
                    LEFT JOIN Category c ON b.CategoryID=c.CategoryID
                    LEFT JOIN Publisher p ON b.PublisherID=p.PublisherID
                    ORDER BY b.BookID""")
        rows=cur.fetchall(); conn.close()
        self.table.delete(*self.table.get_children())
        for r in rows:self.table.insert("",tk.END,values=r)

    def add(self):
        aid=self.get_id("Author","AuthorID","AuthorName",self.author.get())
        cid=self.get_id("Category","CategoryID","CategoryName",self.category.get())
        pid=self.get_id("Publisher","PublisherID","PublisherName",self.publisher.get())
        conn=self.db(); cur=conn.cursor()
        cur.execute("""INSERT INTO Book(Title,ISBN,Price,Stock,AuthorID,CategoryID,PublisherID)
                    VALUES(%s,%s,%s,%s,%s,%s,%s)""",
                    (self.title.get(),self.isbn.get(),self.price.get(),self.stock.get(),aid,cid,pid))
        conn.commit(); conn.close(); self.clear(); self.show()

    def select(self,e=None):
        s=self.table.selection()
        if not s:return
        v=self.table.item(s[0],"values")
        self.clear(); self.selected_id=v[0]
        self.title.insert(0,v[1]); self.isbn.insert(0,v[2]); self.price.insert(0,v[3]); self.stock.insert(0,v[4])
        self.author.set(v[5]); self.category.set(v[6]); self.publisher.set(v[7])

    def update(self):
        if not self.selected_id:return
        aid=self.get_id("Author","AuthorID","AuthorName",self.author.get())
        cid=self.get_id("Category","CategoryID","CategoryName",self.category.get())
        pid=self.get_id("Publisher","PublisherID","PublisherName",self.publisher.get())
        conn=self.db(); cur=conn.cursor()
        cur.execute("""UPDATE Book SET Title=%s,ISBN=%s,Price=%s,Stock=%s,
                    AuthorID=%s,CategoryID=%s,PublisherID=%s WHERE BookID=%s""",
                    (self.title.get(),self.isbn.get(),self.price.get(),self.stock.get(),aid,cid,pid,self.selected_id))
        conn.commit(); conn.close(); self.show()

    def delete(self):
        if not self.selected_id:return
        if not messagebox.askyesno("Confirm","Delete this book?"): return
        conn=self.db(); cur=conn.cursor()
        cur.execute("DELETE FROM Book WHERE BookID=%s",(self.selected_id,))
        conn.commit(); conn.close(); self.clear(); self.show()

    def search(self):
        conn=self.db(); cur=conn.cursor()
        cur.execute("""SELECT b.BookID,b.Title,b.ISBN,b.Price,b.Stock,
                    a.AuthorName,c.CategoryName,p.PublisherName
                    FROM Book b
                    LEFT JOIN Author a ON b.AuthorID=a.AuthorID
                    LEFT JOIN Category c ON b.CategoryID=c.CategoryID
                    LEFT JOIN Publisher p ON b.PublisherID=p.PublisherID
                    WHERE b.Title LIKE %s""",("%"+self.title.get()+"%",))
        rows=cur.fetchall(); conn.close()
        self.table.delete(*self.table.get_children())
        for r in rows:self.table.insert("",tk.END,values=r)

if __name__=="__main__":
    root=tk.Tk()
    BookWindow(root)
    root.mainloop()
