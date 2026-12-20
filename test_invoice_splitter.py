import unittest
from datetime import date
from decimal import Decimal

from invoice_splitter import Invoice


class TestInvoiceSplitter(unittest.TestCase):
    def setUp(self):
        self.invoice = Invoice("INV-1001", "Sample Trading Co",
                               issued_on=date(2026, 12, 1), tax_mode="gst")
        self.invoice.add_item("ERP subscription", 1, "10000", "18")
        self.invoice.add_item("Implementation hours", 4, "1500", "18")

    def test_totals(self):
        self.assertEqual(self.invoice.subtotal, Decimal("16000.00"))
        self.assertEqual(self.invoice.tax_total, Decimal("2880.00"))
        self.assertEqual(self.invoice.total, Decimal("18880.00"))

    def test_gst_split_adds_back_exactly(self):
        split = self.invoice.tax_split()
        self.assertEqual(split["CGST"] + split["SGST"],
                         self.invoice.tax_total)
        self.assertEqual(split["CGST"], Decimal("1440.00"))

    def test_odd_paisa_split_still_balances(self):
        invoice = Invoice("INV-2", "X", tax_mode="gst")
        invoice.add_item("Odd amount", 1, "99.99", "5")
        split = invoice.tax_split()
        self.assertEqual(split["CGST"] + split["SGST"], invoice.tax_total)

    def test_vat_mode_single_line(self):
        invoice = Invoice("INV-3", "X", tax_mode="vat")
        invoice.add_item("Service", 1, "1000", "15")
        self.assertEqual(invoice.tax_split(), {"VAT": Decimal("150.00")})

    def test_partial_then_paid_status(self):
        self.invoice.record_payment("10000")
        self.assertEqual(self.invoice.status(date(2026, 12, 10)), "partial")
        self.invoice.record_payment("8880")
        self.assertEqual(self.invoice.status(date(2026, 12, 10)), "paid")
        self.assertIsNone(self.invoice.reminder(date(2026, 12, 20)))

    def test_overdue_and_reminder(self):
        self.assertEqual(self.invoice.status(date(2026, 12, 20)), "overdue")
        self.assertIn("overdue", self.invoice.reminder(date(2026, 12, 20)))

    def test_overpayment_rejected(self):
        with self.assertRaises(ValueError):
            self.invoice.record_payment("99999")


if __name__ == "__main__":
    unittest.main()
