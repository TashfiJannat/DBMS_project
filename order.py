
import tkinter as tk
from tkinter import ttk,messagebox
from datetime import date
from db import connect_db

class OrderWindow:
    def __init__(self,root):
        self.root=root
        self.root.title("Order Management")
        self.root.geometry("1000x600")
        frm=ttk.LabelFrame(root,text="New Order"); frm.pack(fill="x",padx=10,pady=10)
        ttk.Label(frm,text="Customer").grid(row=0,column=0,padx=5,pady=5)
        ttk.Label(frm,text="Book").grid(row=1,column=0,padx=5,pady=5)
        ttk.Label(frm,text="Quantity").grid(row=2,column=0,padx=5,pady=5)
        self.customer=ttk.Combobox(frm,state="readonly",width=35)
        self.book=ttk.Combobox(frm,state="readonly",width=35)
        self.qty=ttk.Entry(frm,width=10)
        self.customer.grid(row=0,column=1); self.book.grid(row=1,column=1); self.qty.grid(row=2,column=1)
        ttk.Button(frm,text="Place Order",command=self.place).grid(row=3,column=0,pady=10)
        ttk.Button(frm,text="Refresh",command=self.show).grid(row=3,column=1)
        self.table=ttk.Treeview(root,columns=("id","customer","book","qty","total","date"),show="headings")
        for c,h,w in [("id","ID",60),("customer","Customer",180),("book","Book",220),("qty","Qty",60),("total","Total",90),("date","Date",120)]:
            self.table.heading(c,text=h); self.table.column(c,width=w)
        self.table.pack(fill="both",expand=True,padx=10,pady=10)
        self.load(); self.show()
    def db(self): return connect_db()
    def load(self):
        con=self.db();cur=con.cursor()
        cur.execute("SELECT Name FROM Customer"); self.customer["values"]=[r[0] for r in cur.fetchall()]
        cur.execute("SELECT Title FROM Book"); self.book["values"]=[r[0] for r in cur.fetchall()]
        con.close()
    def gid(self,table,idc,namec,val):
        con=self.db();cur=con.cursor();cur.execute(f"SELECT {idc} FROM {table} WHERE {namec}=%s",(val,));r=cur.fetchone();con.close();return r[0]
    def place(self):
        try:q=int(self.qty.get())
        except: messagebox.showerror("Error","Invalid quantity");return
        con=self.db();cur=con.cursor()
        cur.execute("SELECT BookID,Price,Stock FROM Book WHERE Title=%s",(self.book.get(),));b=cur.fetchone()
        if not b: return
        bid,price,stock=b
        if q>stock: messagebox.showerror("Error","Insufficient stock");con.close();return
        cid=self.gid("Customer","CustomerID","Name",self.customer.get())
        total=price*q
        cur.execute("INSERT INTO Orders(CustomerID,OrderDate,TotalAmount) VALUES(%s,%s,%s)",(cid,date.today(),total))
        oid=cur.lastrowid
        cur.execute("INSERT INTO OrderDetails(OrderID,BookID,Quantity,UnitPrice) VALUES(%s,%s,%s,%s)",(oid,bid,q,price))
        cur.execute("UPDATE Book SET Stock=Stock-%s WHERE BookID=%s",(q,bid))
        con.commit();con.close()
        messagebox.showinfo("Success","Order placed");self.show()
    def show(self):
        con=self.db();cur=con.cursor()
        cur.execute("""SELECT o.OrderID,c.Name,b.Title,od.Quantity,o.TotalAmount,o.OrderDate
        FROM Orders o
        JOIN Customer c ON o.CustomerID=c.CustomerID
        JOIN OrderDetails od ON o.OrderID=od.OrderID
        JOIN Book b ON od.BookID=b.BookID
        ORDER BY o.OrderID DESC""")
        rows=cur.fetchall();con.close()
        self.table.delete(*self.table.get_children())
        for r in rows:self.table.insert("",tk.END,values=r)
if __name__=="__main__":
    r=tk.Tk();OrderWindow(r);r.mainloop()
