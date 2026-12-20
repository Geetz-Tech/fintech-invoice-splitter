# FinTech Invoice Splitter

**Invoices must match to the paisa. Floats can't promise that.**

A small Python invoice engine: line items, GST split (CGST + SGST) for India or single-line VAT for the GCC, partial payments, overdue detection and reminder messages. All money in `Decimal`, rounded half-up, the way accountants expect.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-7%20passing-brightgreen)](#tests)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## The problem

`0.1 + 0.2` is not `0.3` in floating point. On an invoice, that tiny error becomes a one-paisa mismatch, a rejected filing, or a support call from a customer whose accountant noticed.

Tax makes it worse: India's GST splits into CGST + SGST halves that must add back to the exact total tax — including the odd paisa.

| Trap | What goes wrong |
|---|---|
| Float money | Totals off by a paisa, randomly |
| Splitting tax halves independently | CGST + SGST ≠ total tax |
| Stored invoice status | Goes stale the moment a payment lands |
| Silent overpayment | Extra money vanishes into the invoice |

## Features

| Feature | Detail |
|---|---|
| Decimal money | Half-up rounding, exact to the paisa |
| GST mode | CGST + SGST split that always balances, odd paisa included |
| VAT mode | Single VAT line, GCC-style |
| Payment tracking | Partial payments, balance, overpayment rejected |
| Derived status | paid / partial / unpaid / overdue from balance + due date |
| Reminders | Due-soon and overdue messages, ready to send |
| Zero dependencies | Pure Python standard library |

## Quick start

```python
from datetime import date
from invoice_splitter import Invoice

invoice = Invoice("INV-1001", "Sample Trading Co",
                  issued_on=date(2026, 12, 1), tax_mode="gst")
invoice.add_item("ERP subscription", 1, "10000", "18")
invoice.add_item("Implementation hours", 4, "1500", "18")

print(invoice.subtotal)     # 16000.00
print(invoice.tax_split())  # {'CGST': Decimal('1440.00'), 'SGST': Decimal('1440.00')}
print(invoice.total)        # 18880.00

invoice.record_payment("10000")
print(invoice.status(date(2026, 12, 10)))   # partial
print(invoice.reminder(date(2026, 12, 20)))
# Invoice INV-1001 is 4 day(s) overdue. Balance due: 8880.00
```

Run the demo (GST + VAT):

```bash
python3 examples/demo.py
```

```
GST invoice INV-1001
  subtotal 16000.00 | tax {'CGST': Decimal('1440.00'), 'SGST': Decimal('1440.00')} | total 18880.00
  after part payment: partial | balance 8880.00
  reminder on 20 Dec: Invoice INV-1001 is 4 day(s) overdue. Balance due: 8880.00

VAT invoice INV-2001
  subtotal 5000.00 | tax {'VAT': Decimal('750.00')} | total 5750.00
```

## Design decisions

- **Decimal everywhere, never float.** Money is exact or it is wrong.
- **Remainder-aware tax split:** one half is rounded, the other takes the remainder, so the lines always sum to the total tax.
- **Status is derived, never stored.** Balance + due date are the truth; status is just a view of them.
- **Overpayment is rejected.** Extra money is a credit note, not a bigger payment.

More thinking in [notes.md](notes.md).

## Project structure

```
fintech-invoice-splitter/
├── invoice_splitter.py        # line items, tax split, payments, reminders
├── test_invoice_splitter.py   # unit tests
├── examples/
│   └── demo.py                # GST + VAT demo
├── notes.md                   # design notes
└── README.md
```

## Tests

```bash
python3 -m unittest -v
```

7 tests: totals, GST/VAT splits, odd-paisa balancing, partial → paid flow, overdue reminders, overpayment rejection.

## Roadmap

- [ ] Amount in words for printed invoices
- [ ] Credit notes and refunds
- [ ] Multi-currency with exchange-rate snapshot per invoice
- [ ] FastAPI service version with PDF generation

## About

I build ERP, fintech and AI workflow systems for businesses in India and the GCC — including e-invoicing work where these exact details decide whether an invoice is accepted. This repo is a small, clean slice of that world.

**Geetha K S** · Founder @ Kripra's Digital AI · CTO @ Krishvi International
[GitHub](https://github.com/Geetz-Tech) · [Kripra's Digital AI](https://kriprasdigitalai.com)

## License

MIT — see [LICENSE](LICENSE).
