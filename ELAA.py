import re
import statistics
from collections import Counter, defaultdict
import textwrap

pd = None  # not used — everything is done with the standard library only


# ==============================================================================
# 1. LIKERT SCALE ENCODING (used for questionnaire items 6–23)
# ==============================================================================
LIKERT_MAP = {
    "Strongly Disagree": 1,
    "Disagree": 2,
    "Not Sure": 3,
    "Agree": 4,
    "Strongly Agree": 5,
}

# Deductive grouping of the 18 Likert items into the constructs used in the
# conceptual framework (Section 2.9): engagement -> communicative behaviour
# -> perceptions of ELAA / feasibility
ENGAGEMENT_ITEMS = {
    "q6": "I pay attention during English lessons.",
    "q7": "I enjoy taking part in English classroom activities.",
    "q8": "I feel motivated to speak English in class.",
    "q9": "I work actively with my classmates during English activities.",
    "q10": "I feel confident when I use English in classroom tasks.",
    "q11": "I try to complete English tasks even when they are difficult.",
}
COMMUNICATIVE_BEHAVIOUR_ITEMS = {
    "q12": "I speak more English during activity-based lessons.",
    "q13": "I ask questions in English during classroom activities.",
    "q14": "I respond to my classmates in English during group work.",
    "q15": "I use English to share ideas, not only to answer the teacher.",
    "q16": "I try to continue communication even when I do not know some words.",
}
PERCEPTION_ITEMS = {
    "q17": "Classroom activities help me improve my speaking ability.",
    "q18": "Group discussions/role-plays make English lessons more engaging.",
    "q19": "ELAA activities help me use English in real situations.",
    "q20": "I prefer ELAA activities to traditional teacher-led lessons.",
    "q21": "ELAA activities help me communicate with classmates in English.",
    "q22": "ELAA activities reduce my fear of speaking English in class.",
    "q23": "I would like my teacher to include more activity-based tasks.",
}
ALL_LIKERT_ITEMS = {**ENGAGEMENT_ITEMS, **COMMUNICATIVE_BEHAVIOUR_ITEMS, **PERCEPTION_ITEMS}


# ==============================================================================
# 2. EMBEDDED STUDENT QUESTIONNAIRE DATA (20 respondents)
# ==============================================================================
STUDENTS = [
    dict(id=1, total=79, age=18, gender="Female", level="Intermediate",
         q6="Agree", q7="Agree", q8="Agree", q9="Agree", q10="Agree", q11="Agree",
         q12="Agree", q13="Agree", q14="Agree", q15="Agree", q16="Agree",
         q17="Strongly Agree", q18="Strongly Agree", q19="Strongly Agree",
         q20="Strongly Agree", q21="Strongly Agree", q22="Strongly Agree", q23="Strongly Agree",
         comment="I love fun group games and interactive tasks, which let me use words freely without heavy memorization pressure."),

    dict(id=2, total=64, age=18, gender="Female", level="Intermediate",
         q6="Strongly Agree", q7="Agree", q8="Strongly Agree", q9="Agree", q10="Agree", q11="Agree",
         q12="Agree", q13="Not Sure", q14="Disagree", q15="Disagree", q16="Not Sure",
         q17="Not Sure", q18="Agree", q19="Agree", q20="Not Sure", q21="Agree", q22="Not Sure", q23="Not Sure",
         comment="I can have the real chance to use English."),

    dict(id=3, total=68, age=18, gender="Male", level="Intermediate",
         q6="Agree", q7="Agree", q8="Not Sure", q9="Not Sure", q10="Agree", q11="Agree",
         q12="Agree", q13="Agree", q14="Agree", q15="Not Sure", q16="Not Sure",
         q17="Agree", q18="Agree", q19="Agree", q20="Agree", q21="Agree", q22="Agree", q23="Agree",
         comment="I loved that these activities focused on real-life language application instead of rigid textbook memorization. We got to interact, discuss topics and practice speaking freely without much pressure."),

    dict(id=4, total=61, age=17, gender="Female", level="Intermediate",
         q6="Not Sure", q7="Not Sure", q8="Not Sure", q9="Agree", q10="Disagree", q11="Agree",
         q12="Agree", q13="Agree", q14="Not Sure", q15="Not Sure", q16="Disagree",
         q17="Strongly Agree", q18="Not Sure", q19="Agree", q20="Agree", q21="Not Sure", q22="Agree", q23="Not Sure",
         comment="They combine real-life communication with language learning instead of rigid textbook drills. I no longer feel nervous about opening my mouth in English."),

    dict(id=5, total=82, age=18, gender="Female", level="Intermediate",
         q6="Strongly Agree", q7="Strongly Agree", q8="Strongly Agree", q9="Strongly Agree", q10="Strongly Agree", q11="Strongly Agree",
         q12="Agree", q13="Agree", q14="Not Sure", q15="Strongly Agree", q16="Agree",
         q17="Strongly Agree", q18="Agree", q19="Strongly Agree", q20="Strongly Agree", q21="Strongly Agree", q22="Agree", q23="Agree",
         comment="It helps speak more."),

    dict(id=6, total=54, age=18, gender="Female", level="Intermediate",
         q6="Not Sure", q7="Not Sure", q8="Not Sure", q9="Not Sure", q10="Not Sure", q11="Not Sure",
         q12="Not Sure", q13="Not Sure", q14="Not Sure", q15="Not Sure", q16="Not Sure",
         q17="Not Sure", q18="Not Sure", q19="Not Sure", q20="Not Sure", q21="Not Sure", q22="Not Sure", q23="Not Sure",
         comment="The activities were highly interactive and practical. I also enjoyed working in groups because it gave me more opportunities to practice speaking without feeling too pressured."),

    dict(id=7, total=65, age=17, gender="Male", level="Low",
         q6="Agree", q7="Not Sure", q8="Not Sure", q9="Not Sure", q10="Agree", q11="Not Sure",
         q12="Not Sure", q13="Not Sure", q14="Agree", q15="Agree", q16="Not Sure",
         q17="Agree", q18="Not Sure", q19="Strongly Agree", q20="Strongly Agree", q21="Agree", q22="Not Sure", q23="Agree",
         comment="reading"),

    dict(id=8, total=86, age=18, gender="Male", level="High",
         q6="Strongly Agree", q7="Strongly Agree", q8="Strongly Agree", q9="Strongly Agree", q10="Strongly Agree", q11="Strongly Agree",
         q12="Not Sure", q13="Not Sure", q14="Strongly Agree", q15="Strongly Agree", q16="Strongly Agree",
         q17="Strongly Agree", q18="Strongly Agree", q19="Strongly Agree", q20="Strongly Agree", q21="Strongly Agree", q22="Strongly Agree", q23="Strongly Agree",
         comment="I love the interactive group tasks most. It greatly improves my willingness to speak English bravely."),

    dict(id=9, total=78, age=17, gender="Female", level="Intermediate",
         q6="Strongly Agree", q7="Agree", q8="Strongly Agree", q9="Agree", q10="Strongly Agree", q11="Not Sure",
         q12="Strongly Agree", q13="Agree", q14="Agree", q15="Agree", q16="Not Sure",
         q17="Strongly Agree", q18="Strongly Agree", q19="Strongly Agree", q20="Not Sure", q21="Strongly Agree", q22="Strongly Agree", q23="Agree",
         comment="The ELAA framework perfectly balanced fun and practicality without making learners feel pressured."),

    dict(id=10, total=73, age=17, gender="Female", level="Intermediate",
         q6="Agree", q7="Strongly Agree", q8="Agree", q9="Not Sure", q10="Agree", q11="Not Sure",
         q12="Agree", q13="Agree", q14="Strongly Agree", q15="Agree", q16="Not Sure",
         q17="Agree", q18="Strongly Agree", q19="Agree", q20="Strongly Agree", q21="Agree", q22="Agree", q23="Agree",
         comment="The interesting and various activities which can help me learn and use English better."),

    dict(id=11, total=81, age=18, gender="Female", level="Intermediate",
         q6="Strongly Agree", q7="Strongly Agree", q8="Not Sure", q9="Agree", q10="Agree", q11="Strongly Agree",
         q12="Not Sure", q13="Agree", q14="Strongly Agree", q15="Strongly Agree", q16="Agree",
         q17="Strongly Agree", q18="Strongly Agree", q19="Strongly Agree", q20="Strongly Agree", q21="Strongly Agree", q22="Agree", q23="Strongly Agree",
         comment="I love the group discussion parts most. We can freely share ideas with classmates instead of just listening to teachers."),

    dict(id=12, total=90, age=18, gender="Male", level="Intermediate",
         q6="Strongly Agree", q7="Strongly Agree", q8="Strongly Agree", q9="Strongly Agree", q10="Strongly Agree", q11="Strongly Agree",
         q12="Strongly Agree", q13="Strongly Agree", q14="Strongly Agree", q15="Strongly Agree", q16="Strongly Agree",
         q17="Strongly Agree", q18="Strongly Agree", q19="Strongly Agree", q20="Strongly Agree", q21="Strongly Agree", q22="Strongly Agree", q23="Strongly Agree",
         comment="I love the group discussions. They let me practice English freely with classmates."),

    dict(id=13, total=62, age=18, gender="Male", level="Intermediate",
         q6="Agree", q7="Agree", q8="Not Sure", q9="Not Sure", q10="Not Sure", q11="Agree",
         q12="Not Sure", q13="Not Sure", q14="Not Sure", q15="Not Sure", q16="Not Sure",
         q17="Agree", q18="Not Sure", q19="Not Sure", q20="Agree", q21="Agree", q22="Agree", q23="Agree",
         comment="My favorite ELAA-based activities are role-play conversations and free group discussions."),

    dict(id=14, total=90, age=17, gender="Female", level="High",
         q6="Strongly Agree", q7="Strongly Agree", q8="Strongly Agree", q9="Strongly Agree", q10="Strongly Agree", q11="Strongly Agree",
         q12="Strongly Agree", q13="Strongly Agree", q14="Strongly Agree", q15="Strongly Agree", q16="Strongly Agree",
         q17="Strongly Agree", q18="Strongly Agree", q19="Strongly Agree", q20="Strongly Agree", q21="Strongly Agree", q22="Strongly Agree", q23="Strongly Agree",
         comment="Role-play, group discussion, English debate, English speech, and situational teaching used in class."),

    dict(id=15, total=75, age=18, gender="Male", level="Low",
         q6="Agree", q7="Strongly Agree", q8="Not Sure", q9="Strongly Agree", q10="Agree", q11="Agree",
         q12="Strongly Agree", q13="Not Sure", q14="Agree", q15="Not Sure", q16="Disagree",
         q17="Agree", q18="Strongly Agree", q19="Strongly Agree", q20="Strongly Agree", q21="Agree", q22="Strongly Agree", q23="Strongly Agree",
         comment="ELAA replaces boring traditional textbook teaching with lots of interactive practice. I can practice my oral English naturally without pressure."),

    dict(id=16, total=80, age=18, gender="Male", level="High",
         q6="Agree", q7="Strongly Agree", q8="Strongly Agree", q9="Agree", q10="Not Sure", q11="Strongly Agree",
         q12="Strongly Agree", q13="Strongly Agree", q14="Disagree", q15="Strongly Agree", q16="Strongly Agree",
         q17="Strongly Agree", q18="Strongly Agree", q19="Strongly Agree", q20="Strongly Agree", q21="Disagree", q22="Strongly Agree", q23="Strongly Agree",
         comment="Some task based activities, group discussions, games, debates."),

    dict(id=17, total=70, age=18, gender="Male", level="Low",
         q6="Agree", q7="Agree", q8="Agree", q9="Agree", q10="Not Sure", q11="Agree",
         q12="Not Sure", q13="Agree", q14="Agree", q15="Agree", q16="Agree",
         q17="Agree", q18="Agree", q19="Agree", q20="Agree", q21="Agree", q22="Agree", q23="Agree",
         comment="Role-play"),

    dict(id=18, total=64, age=18, gender="Male", level="Intermediate",
         q6="Disagree", q7="Agree", q8="Disagree", q9="Agree", q10="Disagree", q11="Not Sure",
         q12="Agree", q13="Disagree", q14="Agree", q15="Agree", q16="Disagree",
         q17="Agree", q18="Strongly Agree", q19="Strongly Agree", q20="Strongly Agree", q21="Agree", q22="Agree", q23="Agree",
         comment="I like group discussions and role-play."),

    dict(id=19, total=74, age=17, gender="Female", level="Intermediate",
         q6="Agree", q7="Strongly Agree", q8="Agree", q9="Not Sure", q10="Disagree", q11="Not Sure",
         q12="Agree", q13="Disagree", q14="Agree", q15="Agree", q16="Agree",
         q17="Strongly Agree", q18="Strongly Agree", q19="Strongly Agree", q20="Strongly Agree", q21="Strongly Agree", q22="Strongly Agree", q23="Strongly Agree",
         comment="I like the situational approach in English teaching."),

    dict(id=20, total=73, age=18, gender="Female", level="Low",
         q6="Agree", q7="Agree", q8="Strongly Agree", q9="Agree", q10="Disagree", q11="Not Sure",
         q12="Agree", q13="Disagree", q14="Agree", q15="Not Sure", q16="Agree",
         q17="Strongly Agree", q18="Strongly Agree", q19="Strongly Agree", q20="Strongly Agree", q21="Agree", q22="Strongly Agree", q23="Strongly Agree",
         comment="I liked the group discussions best. We could freely share our ideas with partners, which made learning fun and relaxing."),
]


# ==============================================================================
# 3. EMBEDDED TEACHER INTERVIEW DATA (English responses, by section)
#    Kept as (question, answer) pairs for deductive + inductive coding.
# ==============================================================================
TEACHER_INTERVIEW = {
    "A. Teacher Background": [
        ("How long have you been teaching English?",
         "I have been teaching English for about one year. I am still a relatively new teacher, so I am continuing to develop my classroom management and teaching skills."),
        ("What grade or level do you currently teach?",
         "I currently teach Grade 10 students in a senior high school, which is the first year of high school in China."),
        ("Have you used activity-based or communicative teaching methods before?",
         "No, I had not used activity-based or communicative teaching methods before this study. Teachers often focus more on examination results, grammar, vocabulary, and reading skills because students are under pressure to achieve high scores, so I mainly used traditional teacher-centred methods before."),
    ],
    "B. Implementation of ELAA": [
        ("How did you understand the purpose of ELAA before the study?",
         "I understood ELAA as a teaching approach that encourages students to learn English through meaningful activities and communication rather than only through explanation and memorisation, to increase participation and provide opportunities to use English in real situations."),
        ("How easy or difficult was it to include ELAA-based activities in your normal lessons?",
         "It was somewhat difficult at the beginning because I was not familiar with this teaching approach. I also needed to consider the teaching schedule and exam preparation. After several lessons, I became more comfortable organising activities and giving instructions."),
        ("What types of ELAA activities worked best in your classroom?",
         "Pair discussions, group discussions, and short role-play activities worked best. These activities allowed students to share ideas with classmates and practise speaking in a less stressful environment."),
        ("Were there any activities that did not work well? Why?",
         "Some longer speaking tasks did not work very well. A few students were not confident enough to speak English for an extended period, and some groups became off-task. Time management was also a challenge."),
    ],
    "C. Learner Engagement": [
        ("How did students respond to ELAA-based activities?",
         "Most students responded positively. They seemed more active than in traditional lessons, especially when they could work with their classmates."),
        ("Did you notice any changes in student participation?",
         "Yes. More students were willing to answer questions and participate in discussions. In traditional lessons the same students usually spoke, but during ELAA activities some quieter students also contributed."),
        ("Did students appear more motivated or interested during the ELAA lessons?",
         "Yes, many students appeared more interested because the lessons were more interactive. They enjoyed exchanging opinions and completing tasks together."),
        ("Were there any students who remained passive or uncomfortable? Why?",
         "Yes, a small number of students remained passive. I think this was mainly because of limited speaking ability, lack of confidence, and fear of making mistakes in front of classmates."),
    ],
    "D. Communicative Behaviour": [
        ("How did students use English differently during ELAA activities compared to traditional lessons?",
         "During ELAA activities students used English more actively to express opinions, ask questions, and respond to classmates. In traditional lessons they mainly answered the teacher's questions with short, fixed responses."),
        ("How did students interact with their classmates?",
         "Students interacted more frequently with their classmates. I noticed turn-taking, asking for clarification, agreeing and disagreeing, and helping each other find words or expressions."),
        ("What changes did you notice in students' confidence when speaking English?",
         "Some students became more confident after participating in several activities. For example, one student who was usually very quiet volunteered to report the group's ideas to the whole class."),
        ("What kinds of communicative behaviours did you observe?",
         "I observed students asking questions, responding to peers, giving opinions, explaining their ideas, and sometimes negotiating meaning when they did not understand each other clearly."),
    ],
    "E. Challenges and Limitations": [
        ("What challenges did you face when using ELAA?",
         "The main challenges were classroom management, controlling noise levels, and ensuring that students used English rather than Chinese during activities."),
        ("Did class size, time limits, exam pressure, or curriculum requirements affect the use of ELAA?",
         "Yes, all of these factors affected the use of ELAA. Exam pressure is very strong in China, and teachers need to prepare students for tests, so it is sometimes difficult to spend a large amount of class time on communicative activities."),
        ("Was it difficult to manage students during activity-based lessons?",
         "At first, yes, because I had only one year of teaching experience and my classroom management skills were still developing. Some students became too excited during group work, but I gradually learned to set clearer rules and time limits."),
        ("What support would teachers need to use ELAA more effectively?",
         "Teachers would need training on how to design communicative tasks, manage group activities, and assess students' performance. More teaching resources and examples of successful ELAA lessons would also be helpful."),
    ],
    "F. Overall Evaluation": [
        ("Is ELAA useful for improving learner engagement?",
         "Yes, ELAA is useful for improving learner engagement because students have more chances to participate actively and cooperate with classmates. The classroom atmosphere becomes more lively and student-centred."),
        ("Is ELAA useful for improving students' communicative competence?",
         "Yes, ELAA can help improve students' communicative competence. Students practise expressing ideas, listening to others, and responding in English, skills not fully developed through traditional grammar-focused teaching."),
        ("How does ELAA compare with more traditional English teaching methods?",
         "ELAA is more interactive and student-centred, while traditional methods are usually more teacher-centred and focused on knowledge explanation and exam preparation. Traditional teaching may be more efficient for grammar and test-taking skills, but ELAA provides more opportunities for real communication."),
        ("Would you continue using ELAA in future lessons?",
         "Yes, I would like to continue using some ELAA activities in future lessons. However I would probably combine them with traditional teaching methods to balance communicative practice with exam preparation."),
        ("Is there anything else you would like to add about your experience using ELAA?",
         "As a new teacher, this was my first experience using a communicative and activity-based approach. It was challenging but also valuable. Students can be more engaged and willing to communicate when given meaningful tasks. In future I hope to learn more about adapting ELAA to the Chinese high school context while still meeting examination requirements."),
    ],
}


# ==============================================================================
# 4. DEDUCTIVE + INDUCTIVE CODING SCHEME (Section 3.7)
#    Deductive codes come from the research questions (engagement,
#    communicative behaviour, feasibility). Inductive codes emerge from the
#    data itself (anxiety, exam pressure, peer support, classroom management,
#    time pressure, teacher scaffolding/confidence).
# ==============================================================================
THEME_KEYWORDS = {
    # --- Deductive themes (tied directly to the research questions) ---
    "Engagement (deductive)": [
        "active", "engag", "motivat", "interest", "particip", "responded positively",
        "enjoy", "willing", "contribut", "lively"
    ],
    "Communicative behaviour (deductive)": [
        "ask questions", "respond", "turn-taking", "clarification", "negotiat",
        "express", "opinions", "interact", "communicat", "speak", "explain"
    ],
    "Feasibility / implementation (deductive)": [
        "difficult", "challenge", "manage", "schedule", "exam preparation",
        "curriculum", "training", "resources", "time management"
    ],
    # --- Inductive themes (emerging directly from the interview content) ---
    "Confidence / anxiety (inductive)": [
        "confiden", "afraid", "fear", "nervous", "anxious", "shy", "quiet",
        "not confident", "mistakes"
    ],
    "Exam pressure (inductive)": [
        "exam", "test", "score", "curriculum", "pressure"
    ],
    "Peer support / collaboration (inductive)": [
        "classmates", "group", "pair", "cooperat", "each other", "peer"
    ],
    "Classroom management (inductive)": [
        "noise", "off-task", "rules", "time limit", "discipline", "excited",
        "control"
    ],
    "Teacher scaffolding / novice-teacher confidence (inductive)": [
        "new teacher", "one year", "developing", "not familiar", "comfortable",
        "experience"
    ],
}

# Student open-ended comment (Q24) inductive theme keywords
STUDENT_COMMENT_THEMES = {
    "Enjoyment / fun": ["fun", "love", "enjoy", "relax", "lively"],
    "Reduced pressure / anxiety": ["pressure", "nervous", "without pressure", "freely", "afraid"],
    "Real-life / practical use": ["real-life", "real situations", "practical", "naturally", "in daily"],
    "Group discussion / role-play preference": ["group discussion", "role-play", "role play", "debate", "situational"],
    "Speaking confidence / willingness": ["confidence", "willing", "bravely", "speak"],
    "Off-topic / minimal response": ["reading"],
}


def code_text(text, keyword_dict):
    """Return a Counter of theme -> number of keyword hits found in text."""
    text_lower = text.lower()
    hits = Counter()
    for theme, keywords in keyword_dict.items():
        for kw in keywords:
            if kw.lower() in text_lower:
                hits[theme] += 1
    return hits


# ==============================================================================
# 5. QUANTITATIVE ANALYSIS (Section 3.7 — descriptive statistics only,
#    no inferential testing, consistent with the small-sample rationale)
# ==============================================================================
def numeric(item_code, student):
    return LIKERT_MAP[student[item_code]]


def describe_item(item_code, label):
    values = [numeric(item_code, s) for s in STUDENTS]
    dist = Counter(s[item_code] for s in STUDENTS)
    n = len(values)
    agree_pct = 100 * (dist["Agree"] + dist["Strongly Agree"]) / n
    disagree_pct = 100 * (dist["Disagree"] + dist["Strongly Disagree"]) / n
    print(f"  {item_code.upper()}: {label}")
    print(f"    Mean = {statistics.mean(values):.2f}  |  SD = {statistics.pstdev(values):.2f}  "
          f"|  Agree/Strongly Agree = {agree_pct:.0f}%  |  Disagree/Strongly Disagree = {disagree_pct:.0f}%")
    order = ["Strongly Disagree", "Disagree", "Not Sure", "Agree", "Strongly Agree"]
    freq_str = ", ".join(f"{k}={dist.get(k, 0)}" for k in order)
    print(f"    Frequencies: {freq_str}")


def composite_score(student, item_dict):
    return statistics.mean(numeric(code, student) for code in item_dict)


def run_quantitative_analysis():
    print("\n" + "=" * 78)
    print("SECTION 3.7 (QUANTITATIVE): DESCRIPTIVE STATISTICS — STUDENT QUESTIONNAIRE")
    print("=" * 78)
    print(f"\nSample size (n) = {len(STUDENTS)}")
    print("Note: descriptive statistics only are reported, consistent with the")
    print("methodology's decision not to use inferential testing on a small sample.\n")

    print("-" * 78)
    print("A) ITEM-LEVEL DESCRIPTIVES BY CONSTRUCT")
    print("-" * 78)

    for construct_name, item_dict in [
        ("ENGAGEMENT ITEMS (Q6-Q11)", ENGAGEMENT_ITEMS),
        ("COMMUNICATIVE BEHAVIOUR ITEMS (Q12-Q16)", COMMUNICATIVE_BEHAVIOUR_ITEMS),
        ("PERCEPTION / FEASIBILITY ITEMS (Q17-Q23)", PERCEPTION_ITEMS),
    ]:
        print(f"\n{construct_name}")
        for code, label in item_dict.items():
            describe_item(code, label)

    print("\n" + "-" * 78)
    print("B) COMPOSITE CONSTRUCT SCORES PER STUDENT (mean of items, 1-5 scale)")
    print("-" * 78)
    engagement_scores, comm_scores, perception_scores = [], [], []
    print(f"{'ID':<4}{'Gender':<8}{'Level':<13}{'Engagement':<12}{'Comm.Behav.':<13}{'Perception':<11}{'Overall Total'}")
    for s in STUDENTS:
        e = composite_score(s, ENGAGEMENT_ITEMS)
        c = composite_score(s, COMMUNICATIVE_BEHAVIOUR_ITEMS)
        p = composite_score(s, PERCEPTION_ITEMS)
        engagement_scores.append(e)
        comm_scores.append(c)
        perception_scores.append(p)
        print(f"{s['id']:<4}{s['gender']:<8}{s['level']:<13}{e:<12.2f}{c:<13.2f}{p:<11.2f}{s['total']}")

    print("\nConstruct-level summary (mean across all 20 students):")
    print(f"  Engagement composite mean            = {statistics.mean(engagement_scores):.2f} "
          f"(SD = {statistics.pstdev(engagement_scores):.2f})")
    print(f"  Communicative behaviour composite mean = {statistics.mean(comm_scores):.2f} "
          f"(SD = {statistics.pstdev(comm_scores):.2f})")
    print(f"  Student Perceptions of ELAA composite mean  = {statistics.mean(perception_scores):.2f} "
          f"(SD = {statistics.pstdev(perception_scores):.2f})")

    print("\n" + "-" * 78)
    print("C) DESCRIPTIVE BREAKDOWN BY GENDER AND SELF-RATED SPEAKING LEVEL")
    print("   (descriptive comparison only — no significance testing, per 3.7)")
    print("-" * 78)

    def group_summary(group_key):
        groups = defaultdict(list)
        for s in STUDENTS:
            groups[s[group_key]].append(composite_score(s, ALL_LIKERT_ITEMS))
        for g, vals in sorted(groups.items()):
            print(f"  {group_key.capitalize()} = {g:<13} n={len(vals):<3} "
                  f"Mean overall Likert score = {statistics.mean(vals):.2f}")

    print("\nBy gender:")
    group_summary("gender")
    print("\nBy self-rated speaking level:")
    group_summary("level")

    return engagement_scores, comm_scores, perception_scores


# ==============================================================================
# 6. QUALITATIVE ANALYSIS — TEACHER INTERVIEW (deductive + inductive coding)
# ==============================================================================
def run_teacher_interview_analysis():
    print("\n" + "=" * 78)
    print("SECTION 3.7 (QUALITATIVE): THEMATIC ANALYSIS — TEACHER INTERVIEW")
    print("=" * 78)
    print("\nDeductive codes = drawn from the research questions (engagement,")
    print("communicative behaviour, feasibility). Inductive codes = emerged from")
    print("the interview content itself (confidence/anxiety, exam pressure, peer")
    print("support, classroom management, novice-teacher scaffolding needs).\n")

    overall_hits = Counter()
    theme_quotes = defaultdict(list)

    for section, qa_list in TEACHER_INTERVIEW.items():
        for question, answer in qa_list:
            hits = code_text(answer, THEME_KEYWORDS)
            overall_hits.update(hits)
            for theme in hits:
                theme_quotes[theme].append((section, question, answer))

    print("-" * 78)
    print("A) THEME FREQUENCY ACROSS ALL 21 INTERVIEW ANSWERS")
    print("-" * 78)
    for theme, count in overall_hits.most_common():
        print(f"  {theme:<55} keyword hits = {count}")

    print("\n" + "-" * 78)
    print("B) ILLUSTRATIVE EXCERPTS PER THEME (max 2 per theme, paraphrased context)")
    print("-" * 78)
    for theme, entries in theme_quotes.items():
        print(f"\n  THEME: {theme}")
        for section, question, answer in entries[:2]:
            wrapped = textwrap.fill(answer, width=74, initial_indent="      ", subsequent_indent="      ")
            print(f"    [{section}] Q: {question}")
            print(wrapped)

    return overall_hits


# ==============================================================================
# 7. QUALITATIVE ANALYSIS — OPEN-ENDED STUDENT COMMENTS (Q24, inductive)
# ==============================================================================
def run_student_comment_analysis():
    print("\n" + "=" * 78)
    print("SECTION 3.7 (QUALITATIVE): THEMATIC ANALYSIS — OPEN-ENDED STUDENT COMMENTS (Q24)")
    print("=" * 78)

    overall_hits = Counter()
    theme_examples = defaultdict(list)

    for s in STUDENTS:
        hits = code_text(s["comment"], STUDENT_COMMENT_THEMES)
        overall_hits.update(hits)
        for theme in hits:
            theme_examples[theme].append((s["id"], s["comment"]))

    print("\nTheme frequency across 20 open-ended responses:")
    for theme, count in overall_hits.most_common():
        n_students = len(theme_examples[theme])
        print(f"  {theme:<38} mentions = {count:<4} (n students = {n_students})")

    print("\nExample responses per theme (max 2 shown):")
    for theme, examples in theme_examples.items():
        print(f"\n  THEME: {theme}")
        for sid, comment in examples[:2]:
            wrapped = textwrap.fill(comment, width=74, initial_indent="      ", subsequent_indent="      ")
            print(f"    Student {sid}:")
            print(wrapped)

    return overall_hits


# ==============================================================================
# 8. TRIANGULATION (Section 3.7, final paragraph)
#    Combine questionnaire composites, teacher interview themes and student
#    comment themes; flag convergence AND contradiction explicitly.
# ==============================================================================
def run_triangulation(engagement_scores, comm_scores, perception_scores,
                       teacher_theme_hits, student_theme_hits):
    print("\n" + "=" * 78)
    print("SECTION 3.7: TRIANGULATION ACROSS DATA SOURCES")
    print("=" * 78)

    mean_engagement = statistics.mean(engagement_scores)
    mean_comm = statistics.mean(comm_scores)
    mean_perception = statistics.mean(perception_scores)

    print(f"\nQuestionnaire (quantitative): engagement mean = {mean_engagement:.2f}/5, "
          f"communicative behaviour mean = {mean_comm:.2f}/5, "
          f"Student Perceptions of ELAA mean = {mean_perception:.2f}/5")

    teacher_engagement_hits = teacher_theme_hits.get("Engagement (deductive)", 0)
    teacher_comm_hits = teacher_theme_hits.get("Communicative behaviour (deductive)", 0)
    teacher_challenge_hits = teacher_theme_hits.get("Feasibility / implementation (deductive)", 0)

    print(f"Teacher interview (qualitative): engagement-related keyword hits = "
          f"{teacher_engagement_hits}, communicative-behaviour-related hits = {teacher_comm_hits}, "
          f"feasibility/challenge-related hits = {teacher_challenge_hits}")

    student_positive_hits = (
        student_theme_hits.get("Enjoyment / fun", 0)
        + student_theme_hits.get("Reduced pressure / anxiety", 0)
        + student_theme_hits.get("Speaking confidence / willingness", 0)
    )
    print(f"Open-ended student comments (qualitative): positive-experience keyword "
          f"hits (enjoyment/reduced anxiety/confidence) = {student_positive_hits}")

    print("\n" + "-" * 78)
    print("CONVERGENCE CHECK")
    print("-" * 78)
    if mean_engagement >= 3.5 and teacher_engagement_hits > 0 and student_positive_hits > 0:
        print("  CONVERGES: All three sources (questionnaire, teacher interview, student\n"
              "  comments) point toward increased learner engagement during ELAA activities.\n"
              "  This is consistent with the conceptual framework's first link\n"
              "  (ELAA-based activities -> learner engagement).")
    else:
        print("  Sources do not fully converge on engagement — see individual results above.")

    if mean_comm >= 3.5 and teacher_comm_hits > 0:
        print("\n  CONVERGES: Questionnaire communicative-behaviour scores and the teacher's\n"
              "  reported observations (asking questions, responding to peers, negotiating\n"
              "  meaning) both point toward increased observable communicative behaviour.")
    else:
        print("\n  Communicative-behaviour evidence across sources is mixed — see item-level\n"
              "  detail above (e.g., some individual students showed low Q13/Q14 scores).")

    print("\n" + "-" * 78)
    print("CONTRADICTION CHECK (explicitly retained, per methodology 3.7)")
    print("-" * 78)
    low_comm_high_perception_students = [
        s["id"] for s in STUDENTS
        if composite_score(s, COMMUNICATIVE_BEHAVIOUR_ITEMS) < 3.0
        and composite_score(s, PERCEPTION_ITEMS) >= 4.0
    ]
    if low_comm_high_perception_students:
        print(f"  Student(s) {low_comm_high_perception_students} rated ELAA positively on the\n"
              f"  Student Perceptions of ELAA (>=4.0/5) but scored low (<3.0/5) on actual\n"
              f"  communicative-behaviour items. This mirrors the exact contradiction the\n"
              f"  methodology anticipates: liking ELAA is not the same as using more English.\n"
              f"  This should be reported as a tension, not smoothed over in the Findings\n"
              f"  chapter.")
    else:
        print("  No clear liking-vs-behaviour contradiction detected in this sample.")

    if teacher_challenge_hits > 0:
        print(f"\n  The teacher also raised {teacher_challenge_hits} feasibility/implementation\n"
              f"  concerns (exam pressure, classroom management, novice-teacher confidence)\n"
              f"  even while rating ELAA positively overall. This qualifies the positive\n"
              f"  engagement findings above: engagement gains coexist with real institutional\n"
              f"  and confidence-related constraints, consistent with Activity Theory (2.7).")


# ==============================================================================
# 9. MAIN
# ==============================================================================
def main():
    print("#" * 78)
    print("# ELAA MIXED-METHODS ANALYSIS")
    print("# Kou'an High School, Jiangsu Province — Student Questionnaire (n=20)")
    print("# + Teacher Semi-Structured Interview")
    print("# All output printed to terminal only. No files are read or written.")
    print("#" * 78)

    engagement_scores, comm_scores, perception_scores = run_quantitative_analysis()
    teacher_theme_hits = run_teacher_interview_analysis()
    student_theme_hits = run_student_comment_analysis()
    run_triangulation(engagement_scores, comm_scores, perception_scores,
                       teacher_theme_hits, student_theme_hits)

    print("\n" + "=" * 78)
    print("END OF ANALYSIS")
    print("=" * 78)


if __name__ == "__main__":
    main()
