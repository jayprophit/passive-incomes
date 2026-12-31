# Site Desk

Check the next shift’s work from one file. The supervisor edition shows job progress, open reports and hired units together. Training and service reminders have their own registers.

**[Download OP-198_Site_Desk.zip](https://github.com/jayprophit/passive-incomes/raw/refs/heads/main/products/OP-198/OP-198_Site_Desk.zip)** · **[Open Site_Desk.pdf](../products/OP-198/Site_Desk.pdf)**

Extract the ZIP and open the top-level **index.html** in a browser that runs JavaScript. If your device opens a file preview, the four A4 forms can also be used in a compatible PDF reader. Enter totals manually on the forms. They do not update the browser file.

## Follow a handover

Choose **Try example**. The fictional review date is 15 February 2027.

| Register | What to look for | One change to try |
|---|---|---|
| [Jobs](../products/OP-201/README.md) | J-41 has 12 of 20 bays complete, two open reports and three hired units out. H-1 is overdue. | Edit the completed count to 15. Check for 75% and five remaining. |
| [Reports](../products/OP-196/README.md) | R-1 is overdue. R-2 is due today. | Close R-1 on 15 February and record the outcome. J-41 should show one open report. |
| [Training](../products/OP-202/README.md) | P7 has two completions for one course. Only the latest one contributes a reminder. | Set the review date to 8 January 2027. The older completion becomes current. |
| [Service](../products/OP-203/README.md) | A-7 has two review dates, one for each task. | Set the review date to 22 February 2027. One task is overdue and one is due today. |

Use **Save JSON**, open the page in a fresh tab and choose **Open JSON**. Compare the restored changes before closing the original tab. Choose **New file** to leave the example. The review date affects reminders. Job percentages always show the latest counts entered.

## Bring across existing records

The combined edition includes the [Site Diary](../products/OP-195/README.md) and [Equipment Hire Board](../products/OP-307/README.md) ZIPs in **components**. Keep those original files as your source. The registers read JSON backups only when you choose a file.

1. In Site Diary, use the job reference as the site code and save JSON. Under **Reports**, choose **Start from diary**. Review the date, job and note, then add a report code, owner and follow-up date. The handover takes priority over the progress note. A draft over 500 characters is rejected intact.
2. In Equipment Hire Board, use the same job reference and save JSON. Under **Jobs**, choose **Load hire board**. Each upload replaces the previous hire snapshot. Refresh it after any return or correction. Items count from their issue date up to, and excluding, the day of return. Planned and cancelled hires are omitted.
3. Review unmatched references. Changing or deleting a job keeps related reports and hire records intact. Only matching codes contribute to the job totals. A job being marked finished does not close reports or return items.

For a practice run, the folder **practice** has an example file from each format. Keep fictional records separate from your own. A project can hold up to 150 entries per register and one snapshot of up to 200 hire records. Each standalone app uses its own backup format.

## Storage and limits

Use neutral staff, job and asset codes. Omit names, addresses and confidential details. Downloads are unencrypted. There is no automatic saving or remote service. **Export CSV** and **Print view** use the active filter. The headline counts cover the entire register. The local archive is optional.

On a private computer with Python 3.10 or later run `python3 server.py --port 0` from the extracted folder, or `py -3 server.py --port 0` on Windows. Open the printed address. Choose **Save snapshot**, reload the page and open the saved copy. Stop the server with Ctrl+C. Keep a separate JSON backup. The local service has no accounts or encryption.

These tools organise records. Use your organisation’s approved procedures for reporting, evidence checks, maintenance decisions and authorisations. Reminders come from dates you supply. No messages are sent.

[Build and test notes](../scripts/sitedesk/README.md) · [Package and component hashes](../products/evidence/batch-sitedesk-manifest.json) · [PDF checks](../products/evidence/batch-sitedesk-native-tests.json)
