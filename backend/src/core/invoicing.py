"""Invoice generation with GST support using fpdf2."""

import logging
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.reports import format_amount
from src.models import Business, Contact, Invoice

logger = logging.getLogger(__name__)


@dataclass
class InvoiceResult:
    invoice: Invoice
    pdf_path: str


def _amount_in_words(rupees: int) -> str:
    """Convert rupees to words (simple version)."""
    if rupees == 0:
        return "Zero Rupees Only"
    ones = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine",
            "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen",
            "Seventeen", "Eighteen", "Nineteen"]
    tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]

    def _convert(n):
        if n < 20:
            return ones[n]
        if n < 100:
            return tens[n // 10] + (" " + ones[n % 10] if n % 10 else "")
        if n < 1000:
            return ones[n // 100] + " Hundred" + (" " + _convert(n % 100) if n % 100 else "")
        if n < 100000:
            return _convert(n // 1000) + " Thousand" + (" " + _convert(n % 1000) if n % 1000 else "")
        if n < 10000000:
            return _convert(n // 100000) + " Lakh" + (" " + _convert(n % 100000) if n % 100000 else "")
        return _convert(n // 10000000) + " Crore" + (" " + _convert(n % 10000000) if n % 10000000 else "")

    return f"Rupees {_convert(rupees)} Only"


async def _get_next_invoice_number(business_id: UUID, db: AsyncSession) -> str:
    """Generate next invoice number: VS/{YYYY-MM}/{sequence}."""
    now = datetime.now(timezone.utc)
    prefix = f"VS/{now.strftime('%Y-%m')}"
    result = await db.execute(
        select(func.count(Invoice.id)).where(
            Invoice.business_id == business_id,
            Invoice.invoice_number.like(f"{prefix}%"),
        )
    )
    count = result.scalar() or 0
    return f"{prefix}/{count + 1:03d}"


async def create_invoice(
    business_id: UUID,
    contact_id: UUID | None,
    items: list[dict],
    db: AsyncSession,
) -> InvoiceResult:
    """Generate a GST-compliant invoice PDF."""
    from fpdf import FPDF

    # Get business info
    result = await db.execute(select(Business).where(Business.id == business_id))
    business = result.scalar_one()

    contact_name = ""
    contact_phone = ""
    if contact_id:
        result = await db.execute(select(Contact).where(Contact.id == contact_id))
        contact = result.scalar_one_or_none()
        if contact:
            contact_name = contact.name
            contact_phone = contact.phone_number or ""

    invoice_number = await _get_next_invoice_number(business_id, db)

    # Calculate totals
    subtotal = 0
    total_cgst = 0
    total_sgst = 0
    processed_items = []

    for item in items:
        qty = item.get("quantity", 1)
        unit_price = item.get("unit_price_rupees", 0)
        gst_rate = item.get("gst_rate", 0)
        item_amount = int(qty * unit_price * 100)  # paisa
        cgst = int(item_amount * gst_rate / 200)  # half of GST as CGST
        sgst = cgst  # same state assumed

        subtotal += item_amount
        total_cgst += cgst
        total_sgst += sgst
        processed_items.append({
            **item,
            "amount_paisa": item_amount,
            "cgst_paisa": cgst,
            "sgst_paisa": sgst,
        })

    total = subtotal + total_cgst + total_sgst

    # Generate PDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Header
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, business.business_name, ln=True, align="C")
    if business.gstin:
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, f"GSTIN: {business.gstin}", ln=True, align="C")
    if business.address:
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(0, 5, business.address, ln=True, align="C")
    pdf.ln(5)

    # Invoice info
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "TAX INVOICE", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(95, 6, f"Invoice No: {invoice_number}")
    pdf.cell(95, 6, f"Date: {datetime.now(timezone.utc).strftime('%d-%m-%Y')}", ln=True, align="R")
    pdf.ln(3)

    # Bill To
    if contact_name:
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 6, "Bill To:", ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, contact_name, ln=True)
        if contact_phone:
            pdf.cell(0, 6, f"Phone: {contact_phone}", ln=True)
    pdf.ln(5)

    # Item table header
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(10, 8, "#", border=1, fill=True, align="C")
    pdf.cell(55, 8, "Item", border=1, fill=True)
    pdf.cell(20, 8, "Qty", border=1, fill=True, align="C")
    pdf.cell(25, 8, "Rate", border=1, fill=True, align="R")
    pdf.cell(20, 8, "GST%", border=1, fill=True, align="C")
    pdf.cell(30, 8, "Amount", border=1, fill=True, align="R")
    pdf.cell(30, 8, "Tax", border=1, fill=True, align="R")
    pdf.ln()

    # Item rows
    pdf.set_font("Helvetica", "", 9)
    for i, item in enumerate(processed_items, 1):
        pdf.cell(10, 7, str(i), border=1, align="C")
        pdf.cell(55, 7, str(item.get("product_name", ""))[:30], border=1)
        qty_str = f"{item.get('quantity', 1)} {item.get('unit', '')}"
        pdf.cell(20, 7, qty_str, border=1, align="C")
        pdf.cell(25, 7, format_amount(int(item.get("unit_price_rupees", 0) * 100)), border=1, align="R")
        pdf.cell(20, 7, f"{item.get('gst_rate', 0)}%", border=1, align="C")
        pdf.cell(30, 7, format_amount(item["amount_paisa"]), border=1, align="R")
        pdf.cell(30, 7, format_amount(item["cgst_paisa"] + item["sgst_paisa"]), border=1, align="R")
        pdf.ln()

    pdf.ln(3)

    # Totals
    pdf.set_font("Helvetica", "", 10)
    x_label = 120
    x_val = 160
    pdf.set_x(x_label)
    pdf.cell(40, 6, "Subtotal:", align="R")
    pdf.cell(30, 6, format_amount(subtotal), align="R", ln=True)
    if total_cgst:
        pdf.set_x(x_label)
        pdf.cell(40, 6, "CGST:", align="R")
        pdf.cell(30, 6, format_amount(total_cgst), align="R", ln=True)
        pdf.set_x(x_label)
        pdf.cell(40, 6, "SGST:", align="R")
        pdf.cell(30, 6, format_amount(total_sgst), align="R", ln=True)

    pdf.set_font("Helvetica", "B", 11)
    pdf.set_x(x_label)
    pdf.cell(40, 8, "Total:", align="R")
    pdf.cell(30, 8, format_amount(total), align="R", ln=True)

    # Amount in words
    pdf.ln(3)
    pdf.set_font("Helvetica", "I", 9)
    pdf.cell(0, 6, _amount_in_words(total // 100), ln=True)

    # Save PDF
    pdf_path = tempfile.mktemp(suffix=".pdf", prefix=f"invoice_{invoice_number.replace('/', '_')}_")
    pdf.output(pdf_path)

    # Save to DB
    invoice = Invoice(
        business_id=business_id,
        contact_id=contact_id,
        invoice_number=invoice_number,
        subtotal=subtotal,
        cgst_amount=total_cgst,
        sgst_amount=total_sgst,
        total_amount=total,
        items=processed_items,
        pdf_path=pdf_path,
    )
    db.add(invoice)
    await db.flush()

    return InvoiceResult(invoice=invoice, pdf_path=pdf_path)
