import streamlit as st
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from datetime import date

st.set_page_config(
    page_title="Invoice Generator",
    page_icon="🧾",
    layout="centered"
)

st.title("🧾 Invoice Generator")
st.caption("Create professional business invoices")

st.divider()

# Company details
st.subheader("Company Details")
company = st.text_input("Company Name", "MY COMPANY")
company_email = st.text_input("Company Email")

# Customer details
st.subheader("Customer Details")
customer = st.text_input("Customer Name")
email = st.text_input("Customer Email")
invoice_no = st.text_input("Invoice Number", "INV-001")

# Product details
st.subheader("Product Details")

if "products" not in st.session_state:
    st.session_state.products = [
        {"Product": "", "Quantity": 1, "Price": 0.0}
    ]

for i, product in enumerate(st.session_state.products):
    col1, col2, col3 = st.columns(3)

    with col1:
        product["Product"] = st.text_input(
            "Product",
            product["Product"],
            key=f"name{i}"
        )

    with col2:
        product["Quantity"] = st.number_input(
            "Quantity",
            min_value=1,
            value=product["Quantity"],
            key=f"qty{i}"
        )

    with col3:
        product["Price"] = st.number_input(
            "Price (Rs.)",
            min_value=0.0,
            value=product["Price"],
            key=f"price{i}"
        )

if st.button("➕ Add Product"):
    st.session_state.products.append(
        {"Product": "", "Quantity": 1, "Price": 0.0}
    )
    st.rerun()

# Calculations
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

# Invoice summary
st.divider()
st.subheader("Invoice Summary")

st.write(f"Subtotal: Rs. {subtotal:,.2f}")
st.write(f"GST: Rs. {tax:,.2f}")

st.markdown(
    f"<h2 style='color:#174A7E'>Grand Total: Rs. {total:,.2f}</h2>",
    unsafe_allow_html=True
)

# PDF generation
if st.button("Generate Professional PDF", type="primary"):

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4

    blue = colors.HexColor("#174A7E")
    light_blue = colors.HexColor("#EAF2F8")
    dark = colors.HexColor("#263238")
    grey = colors.HexColor("#667085")

    # Page background
    pdf.setFillColor(colors.white)
    pdf.rect(0, 0, width, height, fill=1, stroke=0)

    # Blue company header
    pdf.setFillColor(blue)
    pdf.rect(0, height - 130, width, 130, fill=1, stroke=0)

    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 25)
    pdf.drawString(45, height - 55, company[:35])

    pdf.setFont("Helvetica", 10)
    pdf.drawString(45, height - 78, company_email[:50])
    pdf.setFont("Helvetica-Bold", 15)
    pdf.drawRightString(width - 45, height - 110, "INVOICE")

    # Customer information
    y = height - 165

    pdf.setFillColor(blue)
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(45, y, "BILL TO")

    pdf.setFillColor(dark)
    pdf.setFont("Helvetica", 10)
    pdf.drawString(45, y - 22, f"Customer: {customer[:40]}")
    pdf.drawString(45, y - 40, f"Email: {email[:45]}")

    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(350, y, f"Invoice No: {invoice_no[:20]}")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(350, y - 22, f"Date: {date.today()}")

    # Product table
    table_y = y - 85

    pdf.setFillColor(blue)
    pdf.roundRect(
        40, table_y - 25, width - 80, 30,
        5, fill=1, stroke=0
    )

    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 10)

    pdf.drawString(50, table_y - 15, "PRODUCT")
    pdf.drawString(280, table_y - 15, "QTY")
    pdf.drawString(350, table_y - 15, "PRICE")
    pdf.drawString(450, table_y - 15, "AMOUNT")

    row_y = table_y - 45

    for p in st.session_state.products:
        if p["Product"].strip():

            amount = p["Quantity"] * p["Price"]

            pdf.setStrokeColor(colors.HexColor("#D6DEE8"))
            pdf.line(45, row_y - 8, width - 45, row_y - 8)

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
        width - 55, row_y,
        f"Subtotal: Rs. {subtotal:,.2f}"
    )

    row_y -= 25
    pdf.drawRightString(
        width - 55, row_y,
        f"GST ({gst}%): Rs. {tax:,.2f}"
    )

    row_y -= 40

    # Highlighted grand total
    pdf.setFillColor(light_blue)
    pdf.roundRect(
        310, row_y - 15, 240, 42,
        6, fill=1, stroke=0
    )

    pdf.setFillColor(blue)
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawRightString(
        width - 55, row_y,
        f"TOTAL: Rs. {total:,.2f}"
    )

    # Professional border
    pdf.setStrokeColor(blue)
    pdf.setLineWidth(1.2)
    pdf.roundRect(
        30, 30, width - 60, height - 60,
        8, fill=0, stroke=1
    )

    # Footer
    pdf.setFillColor(grey)
    pdf.setFont("Helvetica-Oblique", 9)
    pdf.drawCentredString(
        width / 2, 48,
        "Thank you for your business!"
    )

    pdf.save()
    buffer.seek(0)

    st.success("Professional invoice generated!")

    st.download_button(
        "Download Professional Invoice PDF",
        data=buffer,
        file_name="professional_invoice.pdf",
        mime="application/pdf"
    )

st.divider()
st.caption("Developed using Python, Streamlit and ReportLab")