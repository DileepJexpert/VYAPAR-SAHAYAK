"""Report formatting for WhatsApp messages."""

from src.core.bookkeeping import CreditReport, DailySummary


def format_amount(paisa: int) -> str:
    """Format paisa to readable rupees with Indian numbering."""
    rupees = paisa / 100
    if rupees == int(rupees):
        rupees = int(rupees)

    # Indian numbering system
    s = str(abs(rupees))
    if "." in s:
        integer_part, decimal_part = s.split(".")
    else:
        integer_part, decimal_part = s, None

    # Add commas: last 3 digits, then groups of 2
    if len(integer_part) > 3:
        last3 = integer_part[-3:]
        rest = integer_part[:-3]
        groups = []
        while rest:
            groups.append(rest[-2:])
            rest = rest[:-2]
        groups.reverse()
        integer_part = ",".join(groups) + "," + last3
    result = integer_part
    if decimal_part and decimal_part != "0" and decimal_part != "00":
        result += "." + decimal_part

    sign = "-" if rupees < 0 else ""
    return f"₹{sign}{result}"


async def format_daily_summary(summary: DailySummary) -> str:
    """Format DailySummary into WhatsApp-friendly text."""
    lines = [
        f"📊 Aaj ka hisaab — {summary.date}",
        "",
        f"💰 Bikri: {format_amount(summary.total_sales)}",
        f"🛒 Khareedari: {format_amount(summary.total_purchases)}",
        f"💵 Paisa aaya: {format_amount(summary.total_payments_in)}",
        f"💸 Paisa diya: {format_amount(summary.total_payments_out)}",
        f"📝 Kharcha: {format_amount(summary.total_expenses)}",
        "",
        f"📈 Aaj ka net: {'+' if summary.net_position >= 0 else ''}{format_amount(summary.net_position)}",
        f"📊 Total transactions: {summary.transaction_count}",
    ]

    if summary.top_credit_customers:
        lines.append("")
        lines.append("🔴 Sabse zyada udhar:")
        for c in summary.top_credit_customers[:5]:
            lines.append(f"  • {c['name']}: {format_amount(c['balance'])}")

    lines.append("")
    lines.append(f"Total udhar baaki: {format_amount(summary.total_outstanding)}")

    return "\n".join(lines)


async def format_credit_report(report: CreditReport) -> str:
    """Format credit report for WhatsApp."""
    lines = ["📋 Udhar Report", ""]

    if report.customers_who_owe:
        lines.append(f"🔴 Jo humein dena hai (Total: {format_amount(report.total_receivable)}):")
        for c in report.customers_who_owe:
            lines.append(f"  • {c['name']}: {format_amount(c['balance'])}")
    else:
        lines.append("✅ Kisi ka udhar nahi hai!")

    if report.suppliers_we_owe:
        lines.append("")
        lines.append(f"🔵 Jo humein dena hai (Total: {format_amount(report.total_payable)}):")
        for c in report.suppliers_we_owe:
            lines.append(f"  • {c['name']}: {format_amount(abs(c['balance']))}")

    return "\n".join(lines)


async def format_transaction_history(transactions: list, contact_name: str) -> str:
    """Format recent transactions with a contact."""
    if not transactions:
        return f"❌ {contact_name} ke saath koi transaction nahi mila."

    type_emoji = {
        "SALE": "💰", "PURCHASE": "🛒", "PAYMENT_IN": "💵",
        "PAYMENT_OUT": "💸", "EXPENSE": "📝",
    }
    type_hindi = {
        "SALE": "Bikri", "PURCHASE": "Khareedari", "PAYMENT_IN": "Paisa aaya",
        "PAYMENT_OUT": "Paisa diya", "EXPENSE": "Kharcha",
    }

    lines = [f"📜 {contact_name} ke transactions:", ""]
    for t in transactions:
        emoji = type_emoji.get(t.type, "📝")
        label = type_hindi.get(t.type, t.type)
        date_str = t.transaction_date.strftime("%d %b")
        lines.append(f"{emoji} {date_str} — {label}: {format_amount(t.amount)}")

    return "\n".join(lines)
