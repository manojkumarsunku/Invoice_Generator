import streamlit as st
import pandas as pd
import sqlite3
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from datetime import date
import json

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Invoice Generator",
    page_icon="🧾",
    layout="wide"
)

# ---------------- DATABASE ----------------

def get_connection():
    return sqlite3.connect("invoices.db")

def create_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_no TEXT,
            customer TEXT,
            email TEXT,
            total REAL,
            invoice_date TEXT,
            items TEXT
        )
    """)

    conn.commit()
    conn.close()

create_table()

# ---------------- APPLICATION HEADER ----------------

st.title("🧾 Invoice Generator")
st.caption("Professional Invoice Management System")
st.divider()

# ---------------- COMPANY DETAILS ----------------

st.header("🏢 Company Details")

company = st.text_input("Company Name", "MANOJ TECHNOLOGIES")
company_email = st.text_input("Company Email")

# ---------------- CUSTOMER DETAILS ----------------

st.header("👤 Customer Details")

customer = st.text_input("Customer Name")
email = st.text_input("Customer Email")
invoice_no = st.text_input("Invoice Number", "INV-001")

# ---------------- PRODUCT DETAILS ----------------

st.header("📦 Product Details")

if "products" not in st.session_state:
    st.session_state.products = [
        {"Product": "", "Quantity": 1, "Price": 0.0}
    ]

for i, product in enumerate(st.session_state.products):

    col1, col2, col3 = st.columns(3)

    with col1:
        product["Product"] = st.text_input(
            "Product",
            value=product["Product"],
            key=f"name_{i}"
        )

    with col2:
        product["Quantity"] = st.number_input(
            "Quantity",
            min_value=1,
            value=product["Quantity"],
            key=f"qty_{i}"
        )

    with col3:
        product["Price"] = st.number_input(
            "Price (Rs.)",
            min_value=0.0,
            value=product["Price"],
            key=f"price_{i}"
        )

if st.button("➕ Add Product"):
    st.session_state.products.append(
        {"Product": "", "Quantity": 1, "Price": 0.0}
    )
    st.rerun()

# ---------------- CALCULATIONS ----------------

subtotal = sum(
    p["Quantity"] * p["Price"]
    for p in st.session_state.products
)

gst = st.number_input(
    "GST (%)",
    min_value=0.0,
    value=18.0
)

tax = subtotal * gst / 100
total = subtotal + tax

# ---------------- INVOICE SUMMARY ----------------

st.divider()
st.header("💰 Invoice Summary")

col1, col2, col3 = st.columns(3)

col1.metric("Subtotal", f"Rs. {subtotal:,.2f}")
col2.metric("GST", f"Rs. {tax:,.2f}")
col3.metric("Grand Total", f"Rs. {total:,.2f}")

# ---------------- PDF GENERATION ----------------

st.divider()

if st.button("Generate Professional PDF", type="primary"):

    if not customer.strip():
        st.error("Please enter customer name.")

    elif not invoice_no.strip():
        st.error("Please enter invoice number.")

    elif not any(p["Product"].strip() for p in st.session_state.products):
        st.error("Please add at least one product.")

    else:
        buffer = BytesIO()

        pdf = canvas.Canvas(buffer, pagesize=A4)

        width, height = A4

        blue = colors.HexColor("#174A7E")
        light_blue = colors.HexColor("#EAF2F8")
        dark = colors.HexColor("#263238")
        grey = colors.HexColor("#667085")

        # White background
        pdf.setFillColor(colors.white)
        pdf.rect(0, 0, width, height, fill=1, stroke=0)

        # Company header
        pdf.setFillColor(blue)
        pdf.rect(
            0, height - 125,
            width, 125,
            fill=1, stroke=0
        )

        pdf.setFillColor(colors.white)
        pdf.setFont("Helvetica-Bold", 24)
        pdf.drawString(45, height - 55, company[:35])

        pdf.setFont("Helvetica", 10)
        pdf.drawString(45, height - 78, company_email[:45])

        pdf.setFont("Helvetica-Bold", 15)
        pdf.drawRightString(width - 45, height - 105, "INVOICE")

        # Customer information
        y = height - 165

        pdf.setFillColor(blue)
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(45, y, "BILL TO")

        pdf.setFillColor(dark)
        pdf.setFont("Helvetica", 10)

        pdf.drawString(45, y - 22, f"Customer: {customer[:40]}")
        pdf.drawString(45, y - 40, f"Email: {email[:45]}")

        pdf.drawString(350, y, f"Invoice No: {invoice_no[:20]}")
        pdf.drawString(350, y - 22, f"Date: {date.today()}")

        # Table header
        table_y = y - 85

        def draw_table_header():
            pdf.setFillColor(blue)
            pdf.roundRect(
                40, table_y - 25,
                width - 80, 30,
                5, fill=1, stroke=0
            )

            pdf.setFillColor(colors.white)
            pdf.setFont("Helvetica-Bold", 10)

            pdf.drawString(50, table_y - 15, "PRODUCT")
            pdf.drawString(280, table_y - 15, "QTY")
            pdf.drawString(350, table_y - 15, "PRICE")
            pdf.drawString(450, table_y - 15, "AMOUNT")

        draw_table_header()

        row_y = table_y - 45

        for p in st.session_state.products:

            if p["Product"].strip():

                if row_y < 100:
                    pdf.showPage()
                    row_y = height - 70
                    table_y = row_y + 35
                    draw_table_header()
                    row_y = table_y - 45

                amount = p["Quantity"] * p["Price"]

                pdf.setStrokeColor(
                    colors.HexColor("#D6DEE8")
                )

                pdf.line(
                    45, row_y - 8,
                    width - 45, row_y - 8
                )

                pdf.setFillColor(dark)
                pdf.setFont("Helvetica", 10)

                pdf.drawString(50, row_y, p["Product"][:30])
                pdf.drawString(280, row_y, str(p["Quantity"]))
                pdf.drawString(350, row_y, f"{p['Price']:,.2f}")
                pdf.drawString(450, row_y, f"{amount:,.2f}")

                row_y -= 28

        # Totals
        row_y -= 20

        pdf.setFillColor(dark)
        pdf.setFont("Helvetica", 11)

        pdf.drawRightString(
            width - 55,
            row_y,
            f"Subtotal: Rs. {subtotal:,.2f}"
        )

        row_y -= 25

        pdf.drawRightString(
            width - 55,
            row_y,
            f"GST ({gst}%): Rs. {tax:,.2f}"
        )

        row_y -= 40

        # Grand total highlight
        pdf.setFillColor(light_blue)

        pdf.roundRect(
            310, row_y - 15,
            240, 42,
            6, fill=1, stroke=0
        )

        pdf.setFillColor(blue)
        pdf.setFont("Helvetica-Bold", 14)

        pdf.drawRightString(
            width - 55,
            row_y,
            f"TOTAL: Rs. {total:,.2f}"
        )

        # Professional border
        pdf.setStrokeColor(blue)
        pdf.setLineWidth(1.2)

        pdf.roundRect(
            30, 30,
            width - 60, height - 60,
            8, fill=0, stroke=1
        )

        # Footer
        pdf.setFillColor(grey)
        pdf.setFont("Helvetica-Oblique", 9)

        pdf.drawCentredString(
            width / 2,
            48,
            "Thank you for your business!"
        )

        pdf.save()
        buffer.seek(0)

        # Save invoice in database
        conn = get_connection()

        conn.execute(
            """
            INSERT INTO invoices
            (invoice_no, customer, email, total, invoice_date, items)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                invoice_no,
                customer,
                email,
                total,
                str(date.today()),
                json.dumps(st.session_state.products)
            )
        )

        conn.commit()
        conn.close()

        st.success("Invoice generated and saved successfully!")

        st.download_button(
            "⬇️ Download Professional Invoice PDF",
            data=buffer.getvalue(),
            file_name=f"{invoice_no}.pdf",
            mime="application/pdf"
        )

# ---------------- INVOICE HISTORY ----------------

st.divider()
st.header("📚 Invoice History")

conn = get_connection()

invoices = pd.read_sql_query(
    "SELECT * FROM invoices ORDER BY id DESC",
    conn
)

conn.close()

if not invoices.empty:

    search = st.text_input(
        "🔍 Search by customer name or invoice number"
    )

    filtered = invoices[
        invoices["customer"].str.contains(
            search, case=False, na=False
        )
        |
        invoices["invoice_no"].str.contains(
            search, case=False, na=False
        )
    ]

    st.dataframe(
        filtered[
            [
                "id",
                "invoice_no",
                "customer",
                "email",
                "total",
                "invoice_date"
            ]
        ],
        use_container_width=True
    )

    # Delete invoice
    st.subheader("🗑️ Delete Invoice")

    invoice_ids = filtered["id"].tolist()

    if invoice_ids:

        selected_id = st.selectbox(
            "Select invoice ID to delete",
            invoice_ids
        )

        if st.button("Delete Selected Invoice"):

            conn = get_connection()

            conn.execute(
                "DELETE FROM invoices WHERE id = ?",
                (selected_id,)
            )

            conn.commit()
            conn.close()

            st.success("Invoice deleted successfully!")
            st.rerun()

    else:
        st.info("No matching invoices found.")

else:
    st.info("No invoices saved yet. Generate your first invoice!")

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Developed using Python, Streamlit, SQLite and ReportLab"
)