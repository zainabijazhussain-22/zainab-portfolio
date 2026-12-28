# Design plan

## Sitemap
```
Home (index.html)
├── About   ├── Career   ├── Skills   ├── Experience   ├── Education
├── Projects
│   ├── case-drowsiness.html
│   ├── case-tic-tac-toe.html
│   ├── case-electricity.html
│   ├── case-grade-risk.html
│   └── case-csv-checker.html
├── Roadmap   ├── Resume (PDF)   ├── Journal   └── Contact
404.html
```

## Wireframes
These were drawn after the layout was finished. They do not replace the student's own early sketches.

![Desktop home page](wireframe-desktop.png)

![Mobile home page and case study](wireframe-mobile-case.png)

## Colours
The first version was black and dark blue. It was changed to a light scheme because the dark one felt too heavy.

| Name | Value | Use |
|---|---|---|
| White | `#ffffff` | Main background |
| Soft grey | `#f4f7f6` | Alternate sections |
| Pale teal | `#dceeec` | Full-width bands |
| Teal | `#0f6b70` | Buttons, links, charts |
| Coral | `#e2725b` | The one thing to notice in a chart |
| Ink | `#1d2b33` | Headings |

## Typography
Red Hat Display for headings and Red Hat Text for reading. Both are stored in the project, so no request goes to another website.

## Responsive approach
- Above 1160 px: full navigation.
- 1160 px and below: menu button.
- 900 px and below: the home picture moves under the text, and cards stack.
- 700 px and below: every two-column area and table becomes one column.
