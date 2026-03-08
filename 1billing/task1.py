import tkinter as tk
from tkinter import messagebox
from fpdf import FPDF
import pandas as pd
from datetime import datetime
root = tk.Tk()
root.title("Billing & Invoice Management System")
root.geometry("900x600")
customer_frame = tk.LabelFrame(root, text="Customer Details", padx=10, pady=10)
customer_frame.pack(fill="x", padx=10, pady=5)

tk.Label(customer_frame, text="Customer Name").grid(row=0, column=0)
tk.Label(customer_frame, text="Phone").grid(row=1, column=0)
tk.Label(customer_frame, text="Invoice No").grid(row=0, column=2)

name_var = tk.StringVar()
phone_var = tk.StringVar()
invoice_var = tk.StringVar(value=str(datetime.now().strftime("%Y%m%d%H%M%S")))

tk.Entry(customer_frame, textvariable=name_var).grid(row=0, column=1)
tk.Entry(customer_frame, textvariable=phone_var).grid(row=1, column=1)
tk.Entry(customer_frame, textvariable=invoice_var).grid(row=0, column=3)

# ----- Product Frame -----
product_frame = tk.LabelFrame(root, text="Products", padx=10, pady=10)
product_frame.pack(fill="x", padx=10, pady=5)

tk.Label(product_frame, text="Product Name").grid(row=0, column=0)
tk.Label(product_frame, text="Qty").grid(row=0, column=1)
tk.Label(product_frame, text="Price").grid(row=0, column=2)

product_var = tk.StringVar()
qty_var = tk.IntVar()
price_var = tk.DoubleVar()

tk.Entry(product_frame, textvariable=product_var).grid(row=1, column=0)
tk.Entry(product_frame, textvariable=qty_var).grid(row=1, column=1)
tk.Entry(product_frame, textvariable=price_var).grid(row=1, column=2)

product_list = []

# ----- Functions -----
gst_rate = 0.18  # 18% GST

def add_product():
    name = product_var.get()
    qty = qty_var.get()
    price = price_var.get()
    if name and qty > 0 and price > 0:
        product_list.append([name, qty, price])
        messagebox.showinfo("Added", f"{name} added successfully!")
        product_var.set("")
        qty_var.set(0)
        price_var.set(0)
    else:
        messagebox.showerror("Error", "Enter valid product details!")

def calculate_total():
    subtotal = sum(qty * price for _, qty, price in product_list)
    gst = subtotal * gst_rate
    total = subtotal + gst
    return subtotal, gst, total

def generate_pdf():
    if not product_list:
        messagebox.showerror("Error", "Add at least one product!")
        return

    subtotal, gst, total = calculate_total()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(200, 10, txt="Invoice", ln=True, align="C")
    
    pdf.set_font("Arial", "", 12)
    pdf.cell(100, 10, txt=f"Customer: {name_var.get()}", ln=True)
    pdf.cell(100, 10, txt=f"Phone: {phone_var.get()}", ln=True)
    pdf.cell(100, 10, txt=f"Invoice No: {invoice_var.get()}", ln=True)
    pdf.ln(10)
    
    pdf.cell(50, 10, "Product", 1)
    pdf.cell(30, 10, "Qty", 1)
    pdf.cell(30, 10, "Price", 1)
    pdf.cell(30, 10, "Total", 1)
    pdf.ln()

    for name, qty, price in product_list:
        pdf.cell(50, 10, name, 1)
        pdf.cell(30, 10, str(qty), 1)
        pdf.cell(30, 10, f"{price:.2f}", 1)
        pdf.cell(30, 10, f"{qty*price:.2f}", 1)
        pdf.ln()

    pdf.cell(110, 10, "Subtotal", 1)
    pdf.cell(30, 10, f"{subtotal:.2f}", 1)
    pdf.ln()
    pdf.cell(110, 10, f"GST ({int(gst_rate*100)}%)", 1)
    pdf.cell(30, 10, f"{gst:.2f}", 1)
    pdf.ln()
    pdf.cell(110, 10, "Total", 1)
    pdf.cell(30, 10, f"{total:.2f}", 1)

    file_name = f"Invoice_{invoice_var.get()}.pdf"
    pdf.output(file_name)
    messagebox.showinfo("Success", f"Invoice saved as {file_name}")

def save_invoice_record():
    subtotal, gst, total = calculate_total()
    df = pd.DataFrame([{
        "Invoice": invoice_var.get(),
        "Customer": name_var.get(),
        "Phone": phone_var.get(),
        "Subtotal": subtotal,
        "GST": gst,
        "Total": total,
        "Date": datetime.now().strftime("%Y-%m-%d")
    }])
    try:
        existing = pd.read_csv("sales.csv")
        df = pd.concat([existing, df], ignore_index=True)
    except FileNotFoundError:
        pass
    df.to_csv("sales.csv", index=False)
    messagebox.showinfo("Saved", "Invoice record saved!")

def generate_report():
    try:
        df = pd.read_csv("sales.csv")
        today = datetime.now().strftime("%Y-%m-%d")
        daily_sales = df[df['Date']==today]['Total'].sum()
        monthly_sales = df[df['Date'].str.startswith(today[:7])]['Total'].sum()
        messagebox.showinfo("Report", f"Today's Sales: {daily_sales}\nThis Month's Sales: {monthly_sales}")
    except FileNotFoundError:
        messagebox.showerror("Error", "No sales records found!")

# ----- Buttons -----
tk.Button(product_frame, text="Add Product", command=add_product).grid(row=1, column=3, padx=10)
tk.Button(root, text="Generate Invoice PDF", command=generate_pdf).pack(pady=10)
tk.Button(root, text="Save Invoice Record", command=save_invoice_record).pack(pady=5)
tk.Button(root, text="Generate Sales Report", command=generate_report).pack(pady=5)

root.mainloop()