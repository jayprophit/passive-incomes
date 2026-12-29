# Shiftbook · contractor hours and earnings

[Download the complete package](../products/OP-190/OP-190_Shiftbook_v0.1.0.zip) · [Single HTML file](../products/OP-190/app/Shiftbook.html) · [Instructions](../products/OP-190/app/GUIDE.md)

One worker can record shifts, keep plans separate from earnings and take a copy of their figures. The browser needs no account or internet connection after download. Use **Try example** for a disposable practice book. The **Reports** menu includes all 13 reports. Each also has a Python command for people who process exports in batches.

## A check you can do by hand

A shift starts at 19:00 on 31 December and finishes at 07:00 the next day. After a 30-minute unpaid break, 11½ hours are paid. At £18 an hour with time and a half after eight paid hours, the calculation is £144 + £94.50 = **£238.50**. The full shift goes into December.

In the [example backup](../products/OP-190/app/example.json), the next worked shift adds £144. The Monday-start week spans the year boundary and shows £382.50. A further £187 is planned for the following week. Fuel spend of £32 is recorded separately.

## Choose a report

| Component | Question it answers |
|---|---|
| [OP-176 · Compare rates](../products/OP-176/README.md) | How much would a change in hourly rate affect each worked shift? |
| [OP-177 · Shift lengths](../products/OP-177/README.md) | At the same start time, when would 10 and 12 hours finish and what would each pay? |
| [OP-178 · Site allocation](../products/OP-178/README.md) | Which sites account for the hours and gross pay? |
| [OP-179 · Day and night](../products/OP-179/README.md) | How do the two shift types compare? |
| [OP-180 · Overtime](../products/OP-180/README.md) | How much of gross pay is the premium above flat time? |
| [OP-181 · Weekly](../products/OP-181/README.md) | What did I work in each Monday-start week? |
| [OP-182 · Monthly](../products/OP-182/README.md) | How does each calendar month compare? |
| [OP-183 · Quarterly](../products/OP-183/README.md) | Which quarter contains each shift? |
| [OP-184 · Four months](../products/OP-184/README.md) | How do January–April, May–August and September–December compare? |
| [OP-185 · Annual](../products/OP-185/README.md) | What was recorded in each calendar year? |
| [OP-188 · Mileage](../products/OP-188/README.md) | How far did I travel on worked shifts? |
| [OP-189 · Fuel](../products/OP-189/README.md) | Which shifts have a fuel purchase and what is the running spend? |
| [OP-197 · Plans](../products/OP-197/README.md) | What is scheduled, how much time is between bookings and what might each pay? |

## Engineering and evidence

The [OP-190 package](../products/OP-190/README.md) owns the common implementation. Each report ZIP has a focused command, sample backup, expected CSV, shared library and licence. This is one app with 13 components. Existing [timesheet](../products/OP-001/README.md) and [vehicle](../products/OP-101/README.md) workbooks are unchanged. The [contractor manager](../products/OP-045/README.md) handles wider administration. There is no automatic synchronisation between products.

| Layer | Implemented scope | Open checks |
|---|---|---|
| Browser | Self-contained HTML, shift editor, day/night labels, planned shifts, period charts, printable view, CSV and JSON | Physical phone and tablet workflows, WebKit, Firefox, assistive technology |
| Calculations | Integer pence and minutes, per-shift threshold, one rounding step, Monday and calendar periods | Independent reproduction using agreed real working patterns |
| Storage | Separate browser and optional SQLite modes, restore validation, stale-write check | Browser-specific file persistence, interrupted backup and real device recovery |
| Local API | Python standard library, loopback, session header, same-origin writes, revision check | Single trusted local user only. No hosted service or multi-user access. |
| Distribution | Pinned ZIPs, source, examples, MIT licence and reproducible tests | Independent rights review, customer fit, support and actual fulfilment |

From the repository root, run the following checks.

~~~sh
python3 scripts/build_shiftbook.py --check
python3 -m unittest discover -s tests -p 'test_shiftbook*.py' -v
~~~

The [package manifest](../products/evidence/batch-shift013-manifest.json) pins every shipped file. [Calculation and service tests](../tests/test_shiftbook.py) exercise the command line, browser calculation functions in Node, local HTTP requests, SQLite persistence and invalid inputs. The [Chrome test](../tests/test_shiftbook_ui.py) runs the packaged page with fictional data in three window sizes. A skipped browser check gives no device evidence.

## Proposed first paid service

The public files stay free. [OFFER-OP-190](../commercial/offer-candidates.csv) proposes a **£15 one-off guided setup**. This is a price to test. Help one contractor map an agreed shift pattern, pick the right report and practise a private backup. Leave their data on their own device. Exclude payroll, tax and bespoke development.

Before listing the service, demonstrate the example with five contractors who agree to participate. Ask them to enter a day shift, correct an overnight shift, find the gross pay for a week, save a backup and restore it in a blank copy. Record the device, task failures, time taken, whether they would pay £15 for help and what they currently use. Keep personal information out of this public repository. Review support time, distribution rights and the fulfilment process before authorising an offer. No customers, purchases or earnings are claimed.
