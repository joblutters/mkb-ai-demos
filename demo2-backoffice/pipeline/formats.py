"""Dutch display formats for amounts and dates."""


def amount_display(value):
    """Decimal('1250') -> '€ 1.250,00'."""
    text = f"{value:,.2f}"  # '1,250.00'
    return "€ " + text.replace(",", "X").replace(".", ",").replace("X", ".")


def amount_plain(value):
    """Decimal('1250') -> '1250,00' (for the booking line and the CSV export)."""
    return f"{value:.2f}".replace(".", ",")


def date_display(iso):
    """'2026-11-12' -> '12-11-2026'."""
    year, month, day = iso.split("-")
    return f"{day}-{month}-{year}"
