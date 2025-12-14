from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def generate_invoice(order, items, filename):
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter

    y = height - 50

    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "Sweet Shop Invoice")
    y -= 40

    # Order details
    c.setFont("Helvetica", 12)
    c.drawString(50, y, f"Order ID: {order.id}")
    y -= 20
    c.drawString(50, y, f"Customer Name: {order.customer_name}")
    y -= 20
    c.drawString(50, y, f"Total Amount: ₹{order.total_amount}")
    y -= 30

    # Table header
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Item")
    c.drawString(200, y, "Qty")
    c.drawString(260, y, "Price")
    c.drawString(330, y, "Total")
    y -= 20
    c.line(50, y, 550, y)
    y -= 20

    # Table rows
    c.setFont("Helvetica", 12)
    for item in items:
        c.drawString(50, y, item["sweet_name"])
        c.drawString(200, y, str(item["quantity"]))
        c.drawString(260, y, f"₹{item['price_each']}")
        c.drawString(330, y, f"₹{item['total_price']}")
        y -= 20

        if y < 100:  # Start new page if required
            c.showPage()
            y = height - 50

    c.save()
