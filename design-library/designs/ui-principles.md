# UI principles (cross-platform, accessible-by-default)

1. **Mobile-first, one column on phones** — content readable at 360 px; tables scroll horizontally; primary action within thumb reach; touch targets ≥ 44 px.
2. **One job per screen/section** — clear heading, short helper text, one primary action; secondary actions are visually quieter.
3. **Plain English** — headers say the outcome; avoid jargon and unexplained acronyms; show units (£, hours, %) clearly.
4. **Obvious inputs and outputs** — yellow input cells / blue calculated cells in workbooks; in apps, labels remain visible above fields and calculated statuses use text as well as colour.
5. **Trust and honesty** — show prototype/qualified status, version/date, scope and limits, refund/licence/support routes. Never fake testimonials, ratings or sales.
6. **Accessible contrast and focus** — dark text on light surface, light on dark, visible focus rings; semantic headings/labels; keyboard-operable buttons. Test with screen readers and zoom before claiming WCAG conformance.
7. **Light/dark/print** — support `prefers-color-scheme: dark`; printable views should use white background and black text; workbook templates should print legibly in greyscale.
8. **No unnecessary dependencies** — system fonts, inline CSS/JS, standard SVG; no external trackers, CDNs or web fonts. Pages and apps keep working offline where feasible.
9. **Consistent components** — use the tokens in `design-tokens.json`: spacing, radii, colours, typography, touch targets.
10. **Progressive enhancement** — core content and forms work in all modern browsers; PWA install and animations are enhancements, not requirements.
