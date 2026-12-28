# Zainab Ijaz: career portfolio

A responsive portfolio website for the data analyst pathway, made for the Web Technologies individual project. Plain HTML, CSS and JavaScript, with no framework and no build step.

## Open it

Double-click `index.html`. To test it the way a server delivers it, including `404.html`, run this in the folder that contains `zainab-portfolio`:

```
python -m http.server 8000
```

Then visit http://localhost:8000/zainab-portfolio/.

## Live site

https://zainabijazhussain-22.github.io/zainab-portfolio/

The site is published with GitHub Pages: **Settings**, **Pages**, branch `main`, folder `/ (root)`.

`404.html` uses links that start with `/zainab-portfolio/`, because GitHub shows that page for any wrong address. If the repository gets another name, change that part of the links.

## Files

All files sit in one folder, so they can be uploaded to GitHub in one step.

| File | Contents |
|---|---|
| `index.html` | Home and all main sections |
| `case-*.html` | One page for each case study |
| `404.html` | Not-found page |
| `style.css` | All styles, in numbered sections; colours are at the top |
| `main.js` | Menu, active section, filters, contact form |
| `hero.js`, `demos.js`, `data.js` | Home picture, demos and their data |
| `tictactoe_ai_pro.py`, `test_ai.py` | Tic-tac-toe AI |
| `main.py`, `compare.py`, `webcam_test.py`, `haarcascade_*.xml`, `alarm.wav` | Drowsiness detection |
| `analyse.py`, `test_analyse.py`, `pakistan-electricity.csv` | Electricity mix |
| `train.py`, `test_train.py`, `student-mat.csv` | Grade risk |
| `csvcheck.cpp`, `tests.cpp`, `messy.csv` | CSV checker |
| `1-` to `4-*.md` | Proposal, requirements, design plan, testing report |

## Add content

- **Project:** copy an `<article class="card">` in `index.html`, set `data-category` and `data-tech`, then copy a `case-*.html` page.
- **Journal entry:** copy a `<details>` block inside `.journal`.
- **Skill:** copy a `<div class="skill">` block.
- **Resume:** replace `Zainab-Ijaz-Resume.pdf` and keep the same file name.

## Run the projects

```
pip install pandas matplotlib scikit-learn "opencv-python<5" pygame
python tictactoe_ai_pro.py
python main.py
python analyse.py
python -m unittest test_analyse
python train.py
python -m unittest test_train
g++ -std=c++17 -Wall -Wextra -o csvcheck csvcheck.cpp && ./csvcheck messy.csv
g++ -std=c++17 -Wall -Wextra -o tests tests.cpp && ./tests
```

## Credits

- Project repositories by Zainab Ijaz: [tic-tac-toe-ai](https://github.com/zainabijazhussain-22/tic-tac-toe-ai) and [Drowsiness](https://github.com/zainabijazhussain-22/Drowsiness). Copies are included here.
- AI assistance: the website, the electricity, grade risk and CSV checker projects, `test_ai.py` and these documents were built with Claude, by Anthropic.
- Face and eye cascade files: OpenCV project, licence inside each file.
- Electricity data: Our World in Data energy dataset, from Ember and the Energy Institute, CC BY 4.0. https://github.com/owid/energy-data
- Student data: Cortez, P. (2008). Student Performance. UCI Machine Learning Repository, CC BY 4.0. https://doi.org/10.24432/C5TG7T
- Fonts: Red Hat Display and Red Hat Text, SIL Open Font License (`OFL-LICENSE.txt`).
