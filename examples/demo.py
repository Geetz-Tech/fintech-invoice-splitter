"""Demo: one GST invoice (India) and one VAT invoice (GCC)."""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from invoice_splitter import Invoice

gst = Invoice("INV-1001", "Sample Trading Co",
              issued_on=date(2026, 12, 1), tax_mode="gst")
gst.add_item("ERP subscription", 1, "10000", "18")
gst.add_item("Implementation hours", 4, "1500", "18")
print("GST invoice", gst.number)
print("  subtotal", gst.subtotal, "| tax", gst.tax_split(),
      "| total", gst.total)
gst.record_payment("10000")
print("  after part payment:", gst.status(date(2026, 12, 10)),
      "| balance", gst.balance)
print("  reminder on 20 Dec:", gst.reminder(date(2026, 12, 20)))

vat = Invoice("INV-2001", "Sample Retail LLC",
              issued_on=date(2026, 12, 1), tax_mode="vat")
vat.add_item("POS software", 2, "2500", "15")
print("\nVAT invoice", vat.number)
print("  subtotal", vat.subtotal, "| tax", vat.tax_split(),
      "| total", vat.total)
