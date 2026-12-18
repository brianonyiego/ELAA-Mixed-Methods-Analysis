# ELAA Mixed-Methods Analysis

A Jupyter Notebook (`.ipynb`) that analyses the effect of **ELAA (English Language Activity-based Approach)** classroom activities on learner engagement and communicative behaviour in a Chinese senior high school. It combines a student Likert questionnaire (n = 20), open-ended student comments, and a semi-structured teacher interview, then triangulates the three sources.

Everything runs with the **Python standard library only**. All data is embedded in the notebook, and results print to the notebook output. No files are read or written.

---

## Table of Contents

- [Overview](#overview)
- [Research Design](#research-design)
- [What the Notebook Does](#what-the-notebook-does)
- [Key Findings](#key-findings)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Customising the Analysis](#customising-the-analysis)
- [Known Issues and Notes](#known-issues-and-notes)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

The notebook supports the data analysis section (Section 3.7) of a small-scale mixed-methods study. It addresses three research strands:

1. **Learner engagement** during ELAA-based activities
2. **Communicative behaviour** (speaking, asking questions, responding to peers)
3. **Perceptions and feasibility** of ELAA, from both students and the teacher

Because the sample is small, the analysis is **descriptive only**. No inferential tests are run.

---

## Research Design

| Component | Details |
|-----------|---------|
| Setting | Kou'an High School, Jiangsu Province, China (Grade 10) |
| Student questionnaire | 20 respondents; 18 Likert items (Q6 to Q23) plus 1 open-ended comment (Q24) |
| Teacher interview | Semi-structured, 24 question-answer pairs in 6 sections (A to F) |
| Likert scale | 1 = Strongly Disagree, 2 = Disagree, 3 = Not Sure, 4 = Agree, 5 = Strongly Agree |
| Coding approach | Deductive (from research questions) plus inductive (from the data) |

**Likert items grouped into constructs**

| Construct | Items | Example |
|-----------|-------|---------|
| Engagement | Q6 to Q11 | "I enjoy taking part in English classroom activities." |
| Communicative behaviour | Q12 to Q16 | "I ask questions in English during classroom activities." |
| Perceptions of ELAA | Q17 to Q23 | "ELAA activities reduce my fear of speaking English in class." |

---

## What the Notebook Does

| # | Step | Output |
|---|------|--------|
| 1 | Encode Likert responses as numbers | Mean, SD, agree %, disagree %, and frequency per item |
| 2 | Compute composite construct scores per student | Table of engagement, communicative behaviour, and perception scores |
| 3 | Descriptive breakdown by gender and self-rated speaking level | Group means of overall Likert score |
| 4 | Thematic coding of the teacher interview | Keyword-hit counts per theme, plus up to 2 excerpts per theme |
| 5 | Thematic coding of open-ended student comments (Q24) | Theme counts, student counts, and example comments |
| 6 | Triangulation | Convergence check, contradiction check, and feasibility caveats |

**Themes coded**

- *Deductive:* Engagement, Communicative behaviour, Feasibility / implementation
- *Inductive (teacher):* Confidence / anxiety, Exam pressure, Peer support / collaboration, Classroom management, Teacher scaffolding / novice-teacher confidence
- *Inductive (students):* Enjoyment / fun, Reduced pressure / anxiety, Real-life / practical use, Group discussion / role-play preference, Speaking confidence / willingness, Off-topic / minimal response

---

## Key Findings

**Composite construct scores (mean across 20 students, 1 to 5 scale)**

| Construct | Mean | SD |
|-----------|------|----|
| Engagement | 3.99 | 0.66 |
| Communicative behaviour | 3.76 | 0.60 |
| Perceptions of ELAA | 4.39 | 0.58 |

**Highest and lowest rated items**

| | Item | Mean |
|---|------|------|
| Highest | Q19: ELAA helps me use English in real situations | 4.55 |
| Highest | Q20: I prefer ELAA to traditional teacher-led lessons | 4.50 |
| Highest | Q17: Activities help me improve my speaking ability | 4.45 |
| Lowest | Q10: I feel confident using English in classroom tasks | 3.65 |
| Lowest | Q13: I ask questions in English during activities | 3.55 |
| Lowest | Q16: I keep communicating even when I do not know some words | 3.55 |

**Group comparison (descriptive only)**

| Group | n | Mean overall Likert score |
|-------|---|---------------------------|
| Female | 11 | 4.09 |
| Male | 9 | 4.07 |
| High speaking level | 3 | 4.74 |
| Intermediate | 13 | 3.97 |
| Low | 4 | 3.93 |

**Takeaways**

- Students rate ELAA most positively on perceptions (4.39), then engagement (3.99), then self-reported communicative behaviour (3.76).
- Confidence and willingness to keep communicating are the weakest areas.
- Group discussion and role-play are the most frequently mentioned activities in open-ended comments, followed by reduced pressure and enjoyment.
- The teacher reported more active participation, more peer interaction, and contributions from quieter students. The teacher also reported challenges with exam pressure, classroom management, time, and novice-teacher experience.
- The triangulation check finds convergence on engagement and communicative behaviour. It found no student who rated ELAA highly while scoring low on communicative behaviour.

---

## Requirements

- Python 3.8+
- Jupyter Notebook or JupyterLab
- No third-party libraries. The notebook uses only `re`, `statistics`, `collections`, and `textwrap`.

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/brianonyiego/ELAA-Mixed-Methods-Analysis.git
cd ELAA-Mixed-Methods-Analysis

# 2. (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows

# 3. Install Jupyter
pip install jupyter
```

---

## Usage

1. Launch Jupyter:
   ```bash
   jupyter notebook
   ```
2. Open the notebook file (`.ipynb`).
3. Run all cells with **Kernel > Restart & Run All**.
4. Read the results in the output. The notebook ends by calling `main()`, which runs the quantitative analysis, both qualitative analyses, and the triangulation in order.

If you convert the notebook to a script, keep the `if __name__ == "__main__":` guard and run:

```bash
python ELAA.py
```

---

## Customising the Analysis

| To change... | Edit... |
|--------------|---------|
| Student data | The `STUDENTS` list (one dictionary per respondent) |
| Teacher interview text | The `TEACHER_INTERVIEW` dictionary |
| Construct groupings | `ENGAGEMENT_ITEMS`, `COMMUNICATIVE_BEHAVIOUR_ITEMS`, `PERCEPTION_ITEMS` |
| Teacher coding scheme | `THEME_KEYWORDS` |
| Student comment coding scheme | `STUDENT_COMMENT_THEMES` |
| Convergence thresholds | The `>= 3.5` checks and the `< 3.0` / `>= 4.0` contradiction cutoffs in `run_triangulation` |

---

## Known Issues and Notes

- **Interview answer count:** The output heading says "21 interview answers", but the interview data contains 24 question-answer pairs (3 + 4 + 4 + 4 + 4 + 5). Update the label or compute the count dynamically.
- **Keyword hits are not unique mentions:** `code_text` counts how many keywords from a theme appear in a text, not how many times a theme occurs. One answer can add several hits to the same theme, so the counts show relative emphasis rather than frequency of distinct statements.
- **Substring matching:** Keywords are matched as substrings (for example `"exam"` also matches "example", and `"speak"` matches "speaking" and "spoke"). Review the coded excerpts manually before reporting them.
- **Overlapping themes:** Several themes share keywords (for example, "curriculum" appears under both Feasibility and Exam pressure), so one passage can be coded under multiple themes.
- **Triangulation is threshold-based:** The convergence check passes when the questionnaire mean is at least 3.5 and the keyword hits are greater than 0. That is a weak test of agreement between sources, so interpret it alongside the detailed results.
- **Contradiction check found nothing:** No student scored below 3.0 on communicative behaviour while scoring at least 4.0 on perceptions. Student 2 (communicative behaviour 2.80, perceptions 3.43) is the closest case but does not meet the perception cutoff.
- **Unusual respondents:** Student 6 answered "Not Sure" to all 18 items, and Student 7's open-ended comment is a single word ("reading"). Decide whether to keep or flag these cases in the write-up.
- **Small subgroups:** The High speaking-level group has only 3 students, and the Low group has 4, so group means are unstable.
- **Self-reported behaviour:** Communicative behaviour items measure self-reported behaviour, not observed behaviour.
- **Single teacher:** The qualitative teacher data comes from one novice teacher with about one year of experience, so findings may not generalise.
- **Unused `total` field:** Each student record has a `total` score that is printed in the composite table but not used in any calculation. Document what it represents.
- **Leftover `pd = None`:** This line is unused and can be removed.
- **Population SD:** The notebook uses `statistics.pstdev` (population SD). Use `statistics.stdev` instead if you want sample SD.

---

## Project Structure

```
.
├── ELAA.ipynb    # Main analysis notebook (all data embedded)
└── README.md
```

---

## Contributing

Contributions are welcome:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m "Add your feature"`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
