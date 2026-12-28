# Testing report

**Date:** 28 December 2026
**Browsers:** Google Chrome 159 and Mozilla Firefox 162, on Linux, run by script
**Not tested:** Safari, a real phone, a screen reader, and the deployed address

## Test cases
| Area | Test | Chrome | Firefox |
|---|---|---|---|
| Layout | No sideways scrolling on all seven pages | Pass at 360, 768, 1280 px | Pass at 500, 768, 1280 px |
| Errors | No script errors or missing files on any page | Pass | Not run |
| Filters | One category, an empty combination, reset | Pass | Pass |
| Form | Empty form shows an error for each field, focus moves to the first | Pass | Error message pass |
| Form | Wrong email is rejected and typed text is kept | Pass | Not run |
| Form | Valid form prepares an email and does not claim it was sent | Pass | Pass |
| Menu | Opens on small screens | Pass, with keyboard | Pass, with pointer |
| Menu | Escape closes it | Pass | Not run |
| Navigation | Active section is marked, back to top works | Pass | Not run |
| Links | Every internal link and anchor resolves | Pass | Not run |
| Resume | The link returns a valid PDF | Pass | Not run |
| Images | Every image loads | Pass | Not run |
| Demos | Year explorer, risk calculator, CSV checker, tic-tac-toe, drowsiness simulator | Pass | Pass |
| Demos | Browser tic-tac-toe searches the same number of positions as the Python program | Pass | Pass |
| Security | HTML pasted into the CSV checker is shown as text | Pass | Not run |

External links were not opened by the script. Check LinkedIn and the reference links by hand.

## Accessibility
axe-core reports no violations on all seven pages at 360, 768 and 1280 px. Problems found and fixed during testing:
- Low contrast on table headings and status labels in the blue sections.
- One button on a pale section had dark text on teal.
- Code blocks that scroll could not be reached with the keyboard.

Animation is switched off when the visitor's system asks for reduced motion.

## Performance
Measured on a local server, so real connections will be slower.
- Home page files: 15 requests and about 250 KB before compression.
- Largest content shown after about 0.1 seconds.
- Layout shift: 0.

## Project code
| Project | Result |
|---|---|
| Tic-tac-toe AI | Every possible game played: 498 AI wins, 183 draws, 0 losses. One scoring bug found, listed in the case study |
| Drowsiness detection | Alarm starts on the 8th frame without an eye and stops when eyes return. Tested with prepared frames, not a live webcam |
| Pakistan electricity | 4 of 4 tests pass |
| Grade risk | 4 of 4 tests pass |
| CSV checker | 12 of 12 tests pass, no compiler warnings |

## Remaining limitations
- The contact form needs an email app on the visitor's device. The address is also shown as text.
- `404.html` works only when the repository is named `zainab-portfolio`. The README explains what to change otherwise.
- Automated checks find only some accessibility problems, so a keyboard walk-through by a person is still useful.
