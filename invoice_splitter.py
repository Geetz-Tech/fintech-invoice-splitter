"""Invoice totals with tax split and payment tracking.

Money is where float goes to die: 0.1 + 0.2 is not 0.3, and an invoice
that is one paisa off creates a support call. Everything here uses
Decimal, rounds the way accountants expect (half-up), and splits tax
into the parts businesses actually file - CGST/SGST for India GST,
or a single VAT line for GCC-style invoices.
"""
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def money(value):
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass
class LineItem:
    description: str
    quantity: Decimal
    unit_price: Decimal
    tax_rate: Decimal          # percent, e.g. Decimal("18") for 18%

    @property
    def taxable(self):
        return money(self.quantity * self.unit_price)

    @property
    def tax(self):
        return money(self.taxable * self.tax_rate / Decimal("100"))


@dataclass
class Invoice:
    number: str
    customer: str
    items: list = field(default_factory=list)
    issued_on: date = field(default_factory=date.today)
    due_days: int = 15
    tax_mode: str = "gst"      # "gst" (CGST+SGST) or "vat" (single line)
    paid: Decimal = Decimal("0")

    def add_item(self, description, quantity, unit_price, tax_rate):
        self.items.append(LineItem(description, Decimal(str(quantity)),
                                   Decimal(str(unit_price)),
                                   Decimal(str(tax_rate))))
        return self

    @property
    def subtotal(self):
        return money(sum(i.taxable for i in self.items))

    @property
    def tax_total(self):
        return money(sum(i.tax for i in self.items))

    @property
    def total(self):
        return money(self.subtotal + self.tax_total)

    def tax_split(self):
        """Split tax into filing lines. Halves always add back exactly."""
        if self.tax_mode == "vat":
            return {"VAT": self.tax_total}
        half = money(self.tax_total / 2)
        # Odd paisa goes to SGST so CGST + SGST == total tax, always.
        return {"CGST": half, "SGST": money(self.tax_total - half)}

    @property
    def due_date(self):
        return self.issued_on + timedelta(days=self.due_days)

    @property
    def balance(self):
        return money(self.total - self.paid)

    def record_payment(self, amount):
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError("payment must be positive")
        if amount > self.balance:
            raise ValueError("payment exceeds invoice balance")
        self.paid = money(self.paid + amount)
        return self.balance

    def status(self, today=None):
        today = today or date.today()
        if self.balance == 0:
            return "paid"
        if today > self.due_date:
            return "overdue"
        return "partial" if self.paid > 0 else "unpaid"

    def reminder(self, today=None):
        """What to send the customer today, if anything."""
        today = today or date.today()
        state = self.status(today)
        if state == "paid":
            return None
        if state == "overdue":
            days = (today - self.due_date).days
            return (f"Invoice {self.number} is {days} day(s) overdue. "
                    f"Balance due: {self.balance}")
        if (self.due_date - today).days <= 3:
            return (f"Invoice {self.number} is due on {self.due_date}. "
                    f"Balance due: {self.balance}")
        return None


if __name__ == "__main__":
    invoice = Invoice("INV-1001", "Sample Trading Co",
                      issued_on=date(2026, 12, 1), tax_mode="gst")
    invoice.add_item("ERP subscription", 1, "10000", "18")
    invoice.add_item("Implementation hours", 4, "1500", "18")
    print("Subtotal:", invoice.subtotal)
    print("Tax split:", invoice.tax_split())
    print("Total:", invoice.total)
    invoice.record_payment("10000")
    print("Status:", invoice.status(date(2026, 12, 10)))
    print("Reminder:", invoice.reminder(date(2026, 12, 20)))
