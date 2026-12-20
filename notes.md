# Notes

Things I was careful about:

1. Decimal everywhere, never float. Invoices must match to the paisa,
   and float cannot promise that.
2. CGST/SGST split: half rounded, remainder to the other half, so
   the two lines always add back to the exact total tax. Splitting
   each half independently is how one-paisa mismatches are born.
3. Status is derived from balance + due date, never stored. A stored
   status goes stale the moment a payment lands.
4. Overpayment is rejected instead of quietly accepted. If a customer
   pays extra, that is a credit note, not a bigger payment.

Next: amount-in-words for printed invoices, and credit notes.
