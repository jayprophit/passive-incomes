# Staybook

Keep the records for one stay together, from the first charge to the last key returned.

**[Download Staybook.zip](https://github.com/jayprophit/passive-incomes/raw/refs/heads/main/products/staybook/Staybook.zip)** · **[Open the ten-page Staybook.pdf](Staybook.pdf)**

Unzip the folder and open **index.html** in a JavaScript-enabled browser. Choose **Try example**. For paper or a PDF reader, use the five blank worksheets at the front of the PDF and compare your entries with the five worked pages at the back. The PDF has fillable fields. Use the browser for calculations.

## Try the Quay-4 example

| Sheet | What to check | Single edition |
|---|---|---|
| Charges | The stay runs from 27 February to 3 March 2028. Three nights in February cost £90. The two in March cost £56.13. | [OP-212](../OP-212/README.md) |
| Condition | The hall looks unchanged. The desk handle needs review. The shelf still needs checking. | [OP-213](../OP-213/README.md) |
| Keys | H1 returned the tag and one of two fobs. One fob remains out. | [OP-214](../OP-214/README.md) |
| Incidents | The clock entry is closed. T2 has a review due on 4 March for the handle. | [OP-215](../OP-215/README.md) |
| Statement | The £146.13 charge less a £100 payment and £6.13 credit leaves £40. | [OP-216](../OP-216/README.md) |

Change the departure date to 4 March. The new charge is £174.19. The original statement stays at £40 and both sheets flag the mismatch. Check the difference, then choose **Undo last change**.

## Keep your own file

1. Choose **New file**. Apply a neutral reference and a two-decimal currency before entering amounts. Currency codes only label the figures.
2. On **Charges**, enter the agreed basis, dates and rate. Departure is excluded. Monthly stays are split by calendar month and each part is rounded separately. Weekly rates are divided by seven and the stay total is rounded once. Half pennies round up.
3. Select **Copy to statement** for a one-time copy. A matching reference opens the existing entry. The warning compares the date, kind and amount for matching references. Check removed or renamed records yourself.
4. Choose **Save JSON** before closing. Use **Open JSON** in the same edition to resume. Print or export CSV for the selected sheet. Each edition has its own project format, so start with the combined edition if you want all five sheets.
5. For optional local version history, run `python3 server.py` in the extracted folder and open the address printed in the terminal. The [technical notes](../../scripts/staybook/README.md) describe storage and recovery.

Each sheet accepts up to 150 entries. Keep projects under 2 MiB. Use reference codes and short observations. Files and snapshots are unencrypted. Omit addresses, access codes, guest identities and medical details.

These prototypes support routine recordkeeping. They cannot determine liability, interpret contracts, fulfil reporting obligations or collect payment. Test with fictional entries in your own viewer first. The [evidence](../evidence/batch-staybook-native-tests.json) covers the supplied PDFs. Physical print, real devices, independent acceptance and buyer demand remain open.
