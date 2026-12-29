# Shiftbook

Record a shift, check what you expect to earn and keep your own copy of the figures. This prototype is for one worker using one currency, GBP.

## Start with a practice shift

1. Extract the ZIP and open **Shiftbook.html** in a browser that runs local HTML. Choose **Try example** to explore fictional shifts. **Exit example** discards those edits and returns to your own book.
2. Choose **Add shift**. Enter a short site label. Avoid names, addresses and other personal details. Choose Worked or Planned deliberately.
3. For a practice calculation, enter 19:00 to 07:00, a 30-minute unpaid break, £18 per hour and 150% after 8 hours. The estimate should show **11 h 30 m paid, 3 h 30 m overtime and £238.50 gross**. Cancel to discard it.
4. Save a real shift only in your own private copy. Use the pencil to correct a shift or mark a plan as worked. The app blocks overlapping shifts and treats an earlier finish as next day. The day or night label does not change the rate.
5. Use **Export CSV** for the displayed shifts or **Reports** for one of 13 summaries or comparisons. The report menu defaults to all dates. Planned pay is separate from worked pay. A comparison never changes the ledger.
6. Use **Backups → Download JSON** to keep all shifts. Confirm that the file opens and store it privately. The CSV reports cannot restore the book.

## Storage choices

The browser copy uses local storage if available. Browser privacy settings, clearing data or moving the HTML file can make stored entries unavailable. When the page says **This session**, download a backup before closing it. Some mobile file previews cannot run scripts. Open the file in a suitable browser where possible. Physical mobile devices still need testing.

For a separate local database, run `python3 server.py` from the extracted directory on a device with Python 3.10 or later. Open the printed address on that device. Stop with Ctrl+C. This mode keeps an SQLite file under .shiftbook in your home folder. Browser and database modes are separate. Transfer entries with a JSON backup. Restore checks the entire file before asking to replace your book. Back up the destination first.

This service is for a trusted single-user computer. It listens on 127.0.0.1. Do not expose it over a network or use it on a shared host. It has no multi-user access control or at-rest encryption. Another local process can reach it. A stale write is rejected in database mode. If you see a conflict, reload and re-enter the change after checking the latest version. Keep one editing tab open in browser mode.

## Calculation rules

A shift belongs to its start date. Weeks start on Monday. Quarters start in January, April, July and October. Four-month periods start in January, May and September. Years are calendar years. The chart rounds its labels to tenths of an hour. The log shows minutes.

The break reduces paid minutes before the per-shift threshold is applied. The overtime percentage is the whole rate. Set 100% for flat pay. The example uses 8 × £18 plus 3.5 × £27. Gross rounds once per shift to the nearest penny with ties rounded up. Fuel spend stays separate from gross pay. Record it only once per purchase. Distance is in tenths of a mile.

Use the agreed rate and threshold for each shift. Thresholds use 15-minute steps. The tool uses wall-clock time and cannot adjust for clock changes, weekly overtime rules, payroll deductions, holiday pay, tax or statutory entitlements. Check the record against your own agreement. Equal times, 24-hour shifts and overlapping bookings are unsupported.

## Reproduce a report without the browser

Run **python3 reports.py 181 example.json** to see two shifts totalling £382.50 across the New Year in the Monday-start week of 28 December 2026. The following week has £187 planned. Run **python3 reports.py** to list report numbers. Replace example.json with a private JSON backup to analyse your own shifts. Use **python3 reports.py 176 example.json --rate 20** to compare an alternative £20 hourly rate.

The 3,000-shift, 2 MB backup limit applies to both modes. Version 1 uses integer minutes, pence, hundredths of the base rate and tenths of a mile. The sample shows the exact fields. Only synthetic data is supplied. The licence is in LICENSE.txt.
