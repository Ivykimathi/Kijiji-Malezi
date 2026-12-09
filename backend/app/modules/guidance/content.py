"""Public health reading for parents.

Wording is a reading of named sources. A clinician has not signed this copy,
so the village must not present it as personal medical guidance.
"""

CHECKED_ON = "2026-12-08"

DISCLAIMER = (
    "This is education for parents, not a clinic record and not a diagnosis. "
    "A clinician has not reviewed this copy for your child. "
    "The child welfare clinic card is the record of vaccines given. "
    "If a danger sign is present, seek medical attention at the nearest health facility."
)

REVIEW_NOTE = (
    "Checked against the named public source on 8 December 2026. "
    "This prototype has not had a Kenyan clinician sign the wording, "
    "so it is a reading aid, not professional guidance for one child."
)

KEPI_SOURCE = {
    "source_name": "Kenya national childhood immunization schedule (Kenya Expanded Programme on Immunization), as summarised by IOM Kenya",
    "source_url": "https://healthaccess.iom.int/africa/kenya/immunization",
    "reviewed_on": CHECKED_ON,
    "review_note": REVIEW_NOTE,
}

WHO_NEWBORN_SOURCE = {
    "source_name": "WHO recommendations on maternal and newborn care for a positive postnatal experience (2022)",
    "source_url": "https://www.who.int/publications/i/item/9789240045989",
    "reviewed_on": CHECKED_ON,
    "review_note": REVIEW_NOTE,
}

WHO_FEEDING_SOURCE = {
    "source_name": "World Health Organization, infant and young child feeding",
    "source_url": "https://www.who.int/health-topics/breastfeeding",
    "reviewed_on": CHECKED_ON,
    "review_note": REVIEW_NOTE,
}

WHO_MILESTONE_SOURCE = {
    "source_name": "WHO Care for Child Development observation points",
    "source_url": "https://www.who.int/publications/i/item/9789241548403",
    "reviewed_on": CHECKED_ON,
    "review_note": REVIEW_NOTE,
}

WHO_PCPNC_SOURCE = {
    "source_name": "WHO Pregnancy, childbirth, postpartum and newborn care: a guide for essential practice (2015)",
    "source_url": "https://www.who.int/publications/i/item/9789241549356",
    "reviewed_on": CHECKED_ON,
    "review_note": REVIEW_NOTE,
}

WHO_IMCI_SOURCE = {
    "source_name": "WHO IMCI chart booklet (March 2014), general danger signs for a sick child aged 2 months up to 5 years",
    "source_url": "https://www.who.int/publications/m/item/integrated-management-of-childhood-illness---chart-booklet-(march-2014)",
    "reviewed_on": CHECKED_ON,
    "review_note": REVIEW_NOTE,
}

NEONATE_TOPIC_IDS = ("general_care", "feeding", "danger_signs", "vaccines")

VILLAGE_SOURCE = {
    "source_name": "Malezi Kijiji preparation note for the weeks before birth",
    "source_url": "",
    "reviewed_on": CHECKED_ON,
    "review_note": "A practical packing note from the village. It is not clinical guidance.",
}

VILLAGE_VISIT_SOURCE = {
    "source_name": "Malezi Kijiji preparation note for clinic visits",
    "source_url": "",
    "reviewed_on": CHECKED_ON,
    "review_note": "A practical note from the village about getting to the clinic. It is not clinical guidance.",
}

LATE_VISIT_ADVICE = (
    "This predicted date has passed. Take the clinic card to the child welfare clinic and ask what is still due. "
    "The clinic decides the next dose. This page cannot tell you a dose was given or missed, and it does not diagnose."
)

MILESTONE_PASSED_ADVICE = (
    "The window in which many babies show this has passed. Tell the child welfare clinic what you have and have not noticed. "
    "The clinician decides whether anything needs a closer look. This is not a diagnosis. "
    "Seek medical attention the same day if a danger sign is present, such as poor feeding, convulsions, fast breathing, "
    "the chest pulling in, fever, a very low temperature, or a baby who is hard to wake."
)

TOPICS = [
    {"id": "prepare", "label": "Prepare"},
    {"id": "neonate", "label": "Neonate"},
    {"id": "general_care", "label": "Newborn care"},
    {"id": "feeding", "label": "Feeding"},
    {"id": "danger_signs", "label": "Danger signs"},
    {"id": "vaccines", "label": "Vaccines"},
]

AGES = [
    {"id": "all", "label": "Any time"},
    {"id": "before_birth", "label": "Before birth"},
    {"id": "birth", "label": "At birth"},
    {"id": "first_month", "label": "First month"},
    {"id": "one_to_six_months", "label": "1 to 6 months"},
    {"id": "six_to_twelve_months", "label": "6 to 12 months"},
]

ARTICLES = [
    {
        "id": "prepare-before-birth",
        "title": "Before the baby arrives",
        "summary": "A short list for mothers and fathers who are still waiting.",
        "body": (
            "You can join the village before the birth. Use this time to know which facility you will go to, "
            "who will travel with you, and where the child welfare clinic is for the vaccines after birth. "
            "Pack the clinic booklet if you already have one, a notebook of questions, a wrap, water, and a snack. "
            "At home, a clean sleep space on a firm surface, a few clothes, and a way to feed the baby are enough to start. "
            "Write down the questions you do not want to forget at the next antenatal visit. "
            "This note does not replace that visit."
        ),
        "topic": "prepare",
        "age_group": "before_birth",
        **VILLAGE_SOURCE,
    },
    {
        "id": "first-clinic-questions",
        "title": "Questions to take to the antenatal visit",
        "summary": "Ask the clinician. The village does not answer these for you.",
        "body": (
            "Parents often want to ask where to go when labour starts, what the facility needs you to bring, "
            "how feeding is supported in the first hour, and when the baby is seen for the first vaccines. "
            "Write the answers in your own words before you leave. "
            "If something worries you, including bleeding, a severe headache, a fever, or the baby moving much less, "
            "seek medical attention rather than waiting for the next routine visit. This list does not diagnose."
        ),
        "topic": "prepare",
        "age_group": "before_birth",
        **VILLAGE_SOURCE,
    },
    {
        "id": "newborn-everyday-care",
        "title": "Everyday care in the first weeks",
        "summary": "Warmth, a clean cord, and a baby who is feeding.",
        "body": (
            "WHO postnatal care guidance asks families to keep a newborn warm, skin to skin when you can, "
            "and to keep the cord clean and dry. Do not put ash, oil, or cow dung on the cord. "
            "Wash your hands before handling the baby. "
            "A baby who feeds well, looks at a face, and settles between feeds is the everyday picture this guidance describes. "
            "If feeding drops off, or any danger sign appears, seek medical attention. This page does not diagnose."
        ),
        "topic": "general_care",
        "age_group": "first_month",
        **WHO_NEWBORN_SOURCE,
    },
    {
        "id": "feeding-early",
        "title": "Feeding in the first six months",
        "summary": "WHO recommends exclusive breastfeeding for the first 6 months, when that is possible.",
        "body": (
            "The World Health Organization recommends that babies are fed only breast milk for the first 6 months, "
            "starting in the first hour when mother and baby are able, and then on cue, day and night. "
            "A parent who is not breastfeeding, or who is worried about milk, pain, or the baby's weight, "
            "should ask the child welfare clinic or a clinician. This page does not choose a formula, a dose, or a treatment, "
            "and it does not diagnose a feeding problem."
        ),
        "topic": "feeding",
        "age_group": "one_to_six_months",
        **WHO_FEEDING_SOURCE,
    },
    {
        "id": "feeding-after-six",
        "title": "Foods from about six months",
        "summary": "Milk continues, and the clinic introduces other foods.",
        "body": (
            "From about 6 months, WHO describes adding other foods while milk continues. "
            "The child welfare clinic is the place to ask what to offer, how often, and what to do if the baby is not interested. "
            "Keep the clinic's vitamin A dates, which are a supplement and not a vaccine. "
            "This page does not give a meal plan as treatment, and it does not diagnose."
        ),
        "topic": "feeding",
        "age_group": "six_to_twelve_months",
        "source_name": "World Health Organization, complementary feeding",
        "source_url": "https://www.who.int/health-topics/complementary-feeding",
        "reviewed_on": CHECKED_ON,
        "review_note": REVIEW_NOTE,
    },
    {
        "id": "danger-signs",
        "title": "Newborn danger signs",
        "summary": "Go to a health facility. Do not wait to see if a danger sign settles.",
        "body": (
            "Seek medical attention at the nearest health facility now if a newborn has any of these: "
            "stopped feeding well, convulsions, fast breathing, the chest pulling in, "
            "no spontaneous movement, a fever or a very low temperature, "
            "yellow skin in the first 24 hours, or yellow palms and soles at any age. "
            "Also go if the cord area is red and spreading, or draining pus. "
            "These signs come from WHO postnatal care guidance. "
            "They tell you to seek care. They do not diagnose your baby, and this page cannot tell you the cause."
        ),
        "topic": "danger_signs",
        "age_groups": ["birth", "first_month"],
        **WHO_NEWBORN_SOURCE,
    },
    {
        "id": "prepare-at-birth",
        "title": "The day the baby arrives",
        "summary": "Know the facility, the companion, and where the card starts.",
        "body": (
            "Before you leave home, know which facility you are going to and who is travelling with you. "
            "Take the antenatal booklet, a wrap, and a notebook. "
            "At the facility, ask where the baby will be seen and when the child welfare clinic card is started. "
            "The card, not this page, becomes the record of vaccines given. "
            "If labour worries you, or bleeding is heavy, seek medical attention rather than waiting this out at home."
        ),
        "topic": "prepare",
        "age_group": "birth",
        **VILLAGE_VISIT_SOURCE,
    },
    {
        "id": "prepare-first-month",
        "title": "The first month at home",
        "summary": "Know the clinic, the card, and who can help at night.",
        "body": (
            "In the first month, keep the child welfare clinic card where you can find it. "
            "Know which clinic you will use and how you will get there. "
            "Write questions down before the visit, including feeding, the cord, and whether the birth doses are already on the card. "
            "Agree who stays with the baby if you need to seek care. "
            "This is a preparation note. It does not replace the clinic visit."
        ),
        "topic": "prepare",
        "age_group": "first_month",
        **VILLAGE_VISIT_SOURCE,
    },
    {
        "id": "prepare-one-to-six",
        "title": "The 6, 10, and 14 week visits",
        "summary": "Put the visits on a calendar and take the card.",
        "body": (
            "The national reading places clinic visits at about 6, 10, and 14 weeks. "
            "Put those weeks on a calendar, arrange who will go with you, and take the child welfare clinic card every time. "
            "Ask the clinician what is still due. This page lists the reading under Vaccines and under Neonate. "
            "It cannot tell you a dose was given or missed."
        ),
        "topic": "prepare",
        "age_group": "one_to_six_months",
        **VILLAGE_VISIT_SOURCE,
    },
    {
        "id": "prepare-six-to-twelve",
        "title": "Visits in the second half of the first year",
        "summary": "The 6 month and 9 month visits, then a later one.",
        "body": (
            "Around 6 months many clinics give vitamin A, which is a supplement, and around 9 months the measles-rubella visit is on the national reading. "
            "A second measles-rubella visit is later, around 18 months. "
            "Take the card and ask what this clinic gives in your county. "
            "Yellow fever and malaria vaccine are not given in every county. The card is the record."
        ),
        "topic": "prepare",
        "age_group": "six_to_twelve_months",
        **VILLAGE_VISIT_SOURCE,
    },
    {
        "id": "care-before-birth",
        "title": "Newborn care to ask about before the birth",
        "summary": "Warmth, feeding support, and a clean cord, discussed at the antenatal visit.",
        "body": (
            "WHO postnatal care describes the care families are asked to continue after birth: keep the baby warm, "
            "skin to skin when mother and baby are able, feed in the first hour when they are able, and keep the cord clean and dry. "
            "Ask at the antenatal visit how your facility supports that first hour, and where you should go if a danger sign appears. "
            "This note prepares you for the conversation. It does not replace the visit, and it does not diagnose."
        ),
        "topic": "general_care",
        "age_group": "before_birth",
        **WHO_NEWBORN_SOURCE,
    },
    {
        "id": "care-at-birth",
        "title": "Care in the first hours",
        "summary": "Warmth, skin to skin when you can, and a dry cord.",
        "body": (
            "In the first hours, WHO postnatal care asks that the baby be kept warm and placed skin to skin when mother and baby are able. "
            "Keep the cord clean and dry. Do not put ash, oil, or cow dung on it. "
            "Wash hands before handling the baby. "
            "A first feed in the first hour is recommended when mother and baby are able. "
            "If the baby is not feeding, is struggling to breathe, or feels very hot or very cold, seek medical attention. This page does not diagnose."
        ),
        "topic": "general_care",
        "age_group": "birth",
        **WHO_NEWBORN_SOURCE,
    },
    {
        "id": "care-one-to-six",
        "title": "Care from the first month to six months",
        "summary": "Clinic visits continue, and so do play and response.",
        "body": (
            "Through the first six months the child welfare clinic remains the place for growth checks and the vaccine visits. "
            "WHO Care for Child Development encourages looking at the baby, talking, and responding when the baby makes a sound. "
            "Keep a firm, clear sleep space, and stay near the baby during awake play. "
            "Bring worries about feeding, fever, or breathing to the clinic rather than deciding the cause at home. This page does not diagnose."
        ),
        "topic": "general_care",
        "age_group": "one_to_six_months",
        **WHO_MILESTONE_SOURCE,
    },
    {
        "id": "care-six-to-twelve",
        "title": "Care from six months to the first birthday",
        "summary": "Play, safe exploration, and the clinic visits still on the card.",
        "body": (
            "In the second half of the first year, WHO Care for Child Development encourages play with simple objects, "
            "naming what the baby looks at, and giving the baby time to respond. "
            "Keep small objects that could be swallowed out of reach, and stay near the baby during play. "
            "Continue the child welfare clinic visits written on the card, including vitamin A and measles-rubella when the clinic offers them. "
            "This page does not diagnose a delay or an illness."
        ),
        "topic": "general_care",
        "age_group": "six_to_twelve_months",
        **WHO_MILESTONE_SOURCE,
    },
    {
        "id": "feeding-before-birth",
        "title": "Feeding plans to raise at the antenatal visit",
        "summary": "Ask how the first hour and the first six months will be supported.",
        "body": (
            "The World Health Organization recommends starting breastfeeding in the first hour when mother and baby are able, "
            "and feeding only breast milk for the first 6 months when that is possible. "
            "Ask the antenatal clinic who helps with feeding in the first day, and what to do if breastfeeding is not possible. "
            "This page does not choose a formula or a dose, and it does not diagnose a feeding problem."
        ),
        "topic": "feeding",
        "age_group": "before_birth",
        **WHO_FEEDING_SOURCE,
    },
    {
        "id": "feeding-at-birth",
        "title": "The first feed",
        "summary": "The first hour, when mother and baby are able.",
        "body": (
            "WHO recommends a first breastfeed in the first hour after birth when mother and baby are able, with the baby skin to skin. "
            "If that first feed does not happen, ask the facility for help the same day rather than waiting until you are home. "
            "A baby who cannot feed needs medical attention. This page does not diagnose why, and it does not prescribe a formula."
        ),
        "topic": "feeding",
        "age_group": "birth",
        **WHO_FEEDING_SOURCE,
    },
    {
        "id": "feeding-first-month",
        "title": "Feeding through the first month",
        "summary": "Cue feeding, day and night, and help if feeding worries you.",
        "body": (
            "In the first month, WHO describes feeding on cue, day and night, with only breast milk when exclusive breastfeeding is possible. "
            "Pain, worry about milk, or a baby who stops feeding well is a reason to ask the child welfare clinic or a clinician. "
            "Seek medical attention if the baby stops feeding well. This page does not diagnose a feeding problem and does not set a formula dose."
        ),
        "topic": "feeding",
        "age_group": "first_month",
        **WHO_FEEDING_SOURCE,
    },
    {
        "id": "danger-pregnancy",
        "title": "Danger signs in pregnancy",
        "summary": "Go to a facility. Do not wait these signs out at home.",
        "body": (
            "Seek medical attention at a hospital or health centre immediately, day or night, without waiting, if you have "
            "vaginal bleeding, convulsions, a severe headache with blurred vision, fever and you feel too weak to get out of bed, "
            "severe abdominal pain, or fast or difficult breathing. "
            "These are the signs WHO’s guide for essential practice tells families not to wait on. "
            "They do not diagnose the cause. They tell you to seek medical attention."
        ),
        "topic": "danger_signs",
        "age_group": "before_birth",
        **WHO_PCPNC_SOURCE,
    },
    {
        "id": "danger-one-to-six",
        "title": "Danger signs from the first weeks to six months",
        "summary": "Go the same day. This page does not name the illness.",
        "body": (
            "In the early weeks, seek medical attention the same day if the baby is not feeding well, has convulsions, "
            "is breathing fast, has the chest pulling in, has a fever or a very low temperature, or is very sleepy or hard to wake. "
            "From about 2 months, the WHO IMCI chart treats these as reasons for urgent care: the child cannot drink or breastfeed, "
            "vomits everything, has convulsions, or is lethargic or unconscious. "
            "Seek medical attention the same day. This page does not count breaths and it does not diagnose."
        ),
        "topic": "danger_signs",
        "age_group": "one_to_six_months",
        **WHO_IMCI_SOURCE,
    },
    {
        "id": "danger-six-to-twelve",
        "title": "Danger signs from six months to the first birthday",
        "summary": "Any general danger sign means go, the same day.",
        "body": (
            "Seek medical attention the same day if the child cannot drink or breastfeed, vomits everything, "
            "has convulsions, or is lethargic or unconscious. "
            "Those are the general danger signs on the WHO IMCI chart for a sick child from 2 months up to 5 years. "
            "Also go the same day if breathing looks fast or hard, or if there is a fever. "
            "The clinician decides what the signs mean. This page does not diagnose."
        ),
        "topic": "danger_signs",
        "age_group": "six_to_twelve_months",
        **WHO_IMCI_SOURCE,
    },
    {
        "id": "vaccines-before-birth",
        "title": "Vaccines to expect after the birth",
        "summary": "The card starts at birth. These are the national ages, not a date for your baby yet.",
        "body": (
            "On the Kenya national reading, BCG and the oral polio birth dose are given at birth, "
            "then visits at about 6, 10, and 14 weeks, vitamin A around 6 months, and measles-rubella at 9 and 18 months. "
            "Ask the antenatal clinic which facility will start the child welfare clinic card. "
            "Yellow fever and malaria vaccine are only where the Ministry of Health offers them. "
            "This is not a date for your baby yet, and it does not replace the card."
        ),
        "topic": "vaccines",
        "age_group": "before_birth",
        **KEPI_SOURCE,
    },
    {
        "id": "vaccines-first-month",
        "title": "Birth doses, and the visit that comes next",
        "summary": "Check the card this month. The next national visit is at about 6 weeks.",
        "body": (
            "If BCG and the oral polio birth dose are not written on the child welfare clinic card, ask the clinic this month. "
            "The next visit on the national reading is at about 6 weeks: oral polio, pentavalent, pneumococcal vaccine, and rotavirus. "
            "A third rotavirus dose depends on the product the clinic uses. "
            "Take the card. This page cannot say a dose was given or missed."
        ),
        "topic": "vaccines",
        "age_group": "first_month",
        **KEPI_SOURCE,
    },
]

# National schedule reading. County vaccines and product differences stay in the notes
# so the village does not invent a dose the clinic card does not show.
VACCINATION_VISITS = [
    {
        "id": "birth",
        "age_label": "At birth",
        "age_groups": ["birth"],
        "shift": ("days", 0),
        "vaccines": ["BCG", "OPV 0 (oral polio birth dose)"],
        "protects_against": "Tuberculosis, and the birth dose against polio.",
        "notes": (
            "Given at the birth facility, or at the child welfare clinic as soon as possible if the birth was elsewhere. "
            "The card records the date it was actually given."
        ),
        **KEPI_SOURCE,
    },
    {
        "id": "week-6",
        "age_label": "6 weeks",
        "age_groups": ["one_to_six_months"],
        "shift": ("days", 42),
        "vaccines": ["OPV 1", "Pentavalent 1 (DPT, hepatitis B, Hib)", "PCV 1", "Rotavirus 1"],
        "protects_against": "Polio, diphtheria, whooping cough, tetanus, hepatitis B, Hib, pneumococcal disease, and rotavirus diarrhoea.",
        "notes": "The first of the 6, 10, and 14 week visits.",
        **KEPI_SOURCE,
    },
    {
        "id": "week-10",
        "age_label": "10 weeks",
        "age_groups": ["one_to_six_months"],
        "shift": ("days", 70),
        "vaccines": ["OPV 2", "Pentavalent 2", "PCV 2", "Rotavirus 2"],
        "protects_against": "The same diseases as the 6 week visit. This is the next dose, not a new set of diseases.",
        "notes": "Second doses of the vaccines started at 6 weeks.",
        **KEPI_SOURCE,
    },
    {
        "id": "week-14",
        "age_label": "14 weeks",
        "age_groups": ["one_to_six_months"],
        "shift": ("days", 98),
        "vaccines": ["OPV 3", "Pentavalent 3", "PCV 3", "IPV (injectable polio)"],
        "protects_against": "The same set, plus injectable polio.",
        "notes": (
            "A third rotavirus dose is given only when the clinic uses a three-dose product. "
            "The clinic card shows whether your baby needs it. This schedule does not add that dose for every child."
        ),
        **KEPI_SOURCE,
    },
    {
        "id": "month-6",
        "age_label": "6 months",
        "age_groups": ["six_to_twelve_months"],
        "shift": ("months", 6),
        "vaccines": ["Vitamin A (a supplement, not a vaccine)"],
        "protects_against": "Vitamin A supports eyes and immunity. It is not one of the KEPI vaccine doses.",
        "notes": (
            "Many child welfare clinics start vitamin A around 6 months and repeat it about every 6 months until age 5. "
            "Some public summaries place the first dose with the 9 month visit. Ask the clinic. The card is the record."
        ),
        **KEPI_SOURCE,
    },
    {
        "id": "month-9",
        "age_label": "9 months",
        "age_groups": ["six_to_twelve_months"],
        "shift": ("months", 9),
        "vaccines": ["Measles-rubella 1"],
        "protects_against": "Measles and rubella.",
        "notes": (
            "Yellow fever is offered in counties where the Ministry of Health includes it, not in every county. "
            "Some clinics also give a later injectable polio dose. Confirm both on the card. "
            "This schedule does not add them for every child."
        ),
        **KEPI_SOURCE,
    },
    {
        "id": "month-18",
        "age_label": "18 months",
        "age_groups": [],
        "shift": ("months", 18),
        "vaccines": ["Measles-rubella 2"],
        "protects_against": "A second dose against measles and rubella.",
        "notes": "The second measles-rubella visit on the national summary.",
        **KEPI_SOURCE,
    },
]

SCHEDULE_FOOTNOTE = (
    "Malaria vaccine doses are added by the clinic only in areas where the Ministry of Health offers them. "
    "HPV is a later visit, usually around age 10, and is not part of these newborn dates. "
    "Where public summaries disagree, including rotavirus dose count and the first vitamin A date, the child welfare clinic card wins."
)

MILESTONES = [
    {
        "id": "notices-you",
        "title": "Notices a face and a voice",
        "start_days": 0,
        "end_days": 30,
        "what_to_notice": "Many newborns quieten or look when a parent speaks close to them.",
        "age_label": "Birth to 1 month",
        **WHO_MILESTONE_SOURCE,
    },
    {
        "id": "social-smile",
        "title": "Smiles at a person",
        "start_days": 28,
        "end_days": 70,
        "what_to_notice": "Many babies begin to smile back at a face around 4 to 8 weeks.",
        "age_label": "About 4 to 8 weeks",
        **WHO_MILESTONE_SOURCE,
    },
    {
        "id": "steady-head",
        "title": "Holds the head steadier",
        "start_days": 90,
        "end_days": 150,
        "what_to_notice": "Many babies hold the head steady for a moment when held upright, and watch their hands.",
        "age_label": "About 4 months",
        **WHO_MILESTONE_SOURCE,
    },
    {
        "id": "sit-with-support",
        "title": "Sits with support and answers sounds",
        "start_days": 150,
        "end_days": 210,
        "what_to_notice": "Many babies sit with support, reach for a toy, and make sounds back and forth.",
        "age_label": "About 6 months",
        **WHO_MILESTONE_SOURCE,
    },
    {
        "id": "sits-alone",
        "title": "Sits without support",
        "start_days": 240,
        "end_days": 300,
        "what_to_notice": "Many babies sit without being held and look when you say their name.",
        "age_label": "About 9 months",
        **WHO_MILESTONE_SOURCE,
    },
    {
        "id": "pulls-to-stand",
        "title": "Pulls to stand",
        "start_days": 330,
        "end_days": 400,
        "what_to_notice": "Many babies pull up to stand and use a few sounds for a person or a thing.",
        "age_label": "About 12 months",
        **WHO_MILESTONE_SOURCE,
    },
    {
        "id": "walks",
        "title": "Walks without holding on",
        "start_days": 450,
        "end_days": 600,
        "what_to_notice": "Many children walk alone and use several single words.",
        "age_label": "About 18 months",
        **WHO_MILESTONE_SOURCE,
    },
    {
        "id": "two-words",
        "title": "Puts two words together",
        "start_days": 640,
        "end_days": 800,
        "what_to_notice": "Many children put two words together and run.",
        "age_label": "About 24 months",
        **WHO_MILESTONE_SOURCE,
    },
]
