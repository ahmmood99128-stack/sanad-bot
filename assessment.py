"""التقييم: 10 أسئلة، كل سؤال 4 اختيارات، وكل اختيار له درجة من 0 لـ3.

الدرجة الأعلى دايمًا = وضع أفضل، عشان الحساب يبقى بسيط ومفيهوش قلب.
الاختيارات مكتوبة في الكود من الأفضل للأسوأ، وبنعرضها بترتيب متغيّر لكل سؤال
عشان المستخدم ما ياخدش نفس النمط في كل سؤال ويجاوب من غير ما يفكر.
"""
from __future__ import annotations

from dataclasses import dataclass

DIMENSIONS = {
    "stress": {"ar": "التوتر", "en": "Stress"},
    "sleep": {"ar": "النوم", "en": "Sleep"},
    "motivation": {"ar": "الدافع والطاقة", "en": "Motivation & energy"},
    "support": {"ar": "الدعم الاجتماعي", "en": "Social support"},
    "confidence": {"ar": "الثقة بالنفس", "en": "Confidence"},
    "focus": {"ar": "التركيز", "en": "Focus"},
}

DIM_ORDER = ["stress", "sleep", "motivation", "support", "confidence", "focus"]


@dataclass(frozen=True)
class Option:
    score: int
    ar: str
    en: str


@dataclass(frozen=True)
class Question:
    qid: str
    dim: str
    ar: str
    en: str
    options: tuple[Option, ...]

    def text(self, family: str) -> str:
        return self.ar if family == "ar" else self.en

    def option_text(self, idx: int, family: str) -> str:
        opt = self.options[idx]
        return opt.ar if family == "ar" else opt.en

    def display_order(self) -> list[int]:
        """ترتيب عرض متغيّر لكل سؤال (مش دايمًا الأفضل فوق)."""
        rot = int(self.qid[1:]) % 4
        order = list(range(4))
        return order[rot:] + order[:rot]


QUESTIONS: tuple[Question, ...] = (
    Question(
        qid="q1",
        dim="stress",
        ar="آخر أسبوعين، حسّيت قد إيه إنك مشدود أو متوتر؟",
        en="Over the last two weeks, how tense or stressed have you felt?",
        options=(
            Option(3, "تقريبًا مفيش توتر، يومي ماشي عادي", "Almost none, my days feel normal"),
            Option(2, "شوية توتر بس بقدر أتعامل معاه", "Some stress, but I can handle it"),
            Option(1, "توتر كتير وبيأثر على يومي", "A lot, and it's affecting my days"),
            Option(0, "طول الوقت مشدود ومش قادر أهدى", "Tense all the time, I can't settle"),
        ),
    ),
    Question(
        qid="q2",
        dim="sleep",
        ar="نومك عامل إيه الأيام دي؟",
        en="How's your sleep these days?",
        options=(
            Option(3, "بنام كويس وبصحى مرتاح", "I sleep well and wake up rested"),
            Option(2, "بنام بس بصحى تعبان", "I sleep, but I wake up tired"),
            Option(1, "بصحى كتير في الليل أو بصعوبة أنام", "I wake up a lot, or it's hard to fall asleep"),
            Option(0, "صعب جدًا أنام، أو بنام ساعات قليلة جدًا", "Very hard to sleep, or only a few hours"),
        ),
    ),
    Question(
        qid="q3",
        dim="motivation",
        ar="إحساسك ناحية اللي بتعمله (دراسة، شغل، تمرين)؟",
        en="How do you feel about what you do (study, work, training)?",
        options=(
            Option(3, "متحمس وبحبه", "I'm into it and I enjoy it"),
            Option(2, "ماشي، بس مش متحمس أوي", "It's fine, but I'm not that into it"),
            Option(1, "بعمله بالعافية وبأجّل كتير", "I force myself, and I put things off"),
            Option(0, "مش شايف أي معنى فيه ومش قادر أبدأ", "I see no point in it and I can't start"),
        ),
    ),
    Question(
        qid="q4",
        dim="support",
        ar="لو حصلتلك مشكلة كبيرة، فيه حد تقدر تكلمه؟",
        en="If something big happened, is there someone you could talk to?",
        options=(
            Option(3, "أيوه، فيه أكتر من حد", "Yes, more than one person"),
            Option(2, "فيه حد واحد بس", "Just one person"),
            Option(1, "مش متأكد إن حد هيفهمني", "I'm not sure anyone would get it"),
            Option(0, "مفيش حد خالص", "No one at all"),
        ),
    ),
    Question(
        qid="q5",
        dim="confidence",
        ar="ثقتك في نفسك عاملة إيه؟",
        en="How is your confidence in yourself?",
        options=(
            Option(3, "عالية، وبثق في قراراتي", "High, I trust my decisions"),
            Option(2, "متوسطة، بتزيد وتقل", "Medium, it comes and goes"),
            Option(1, "بتتأثر بسرعة برأي الناس", "Other people's opinions shake it fast"),
            Option(0, "شبه مفيش، بشك في كل حاجة بعملها", "Almost none, I doubt everything I do"),
        ),
    ),
    Question(
        qid="q6",
        dim="focus",
        ar="بتقدر تركز في حاجة لفترة من الوقت؟",
        en="Can you focus on one thing for a stretch of time?",
        options=(
            Option(3, "أيوه، بقدر أركز ساعات لو حبيت", "Yes, I can focus for hours if I want"),
            Option(2, "بقدر، بس بصعوبة وبقاطع نفسي", "I can, but it's hard and I interrupt myself"),
            Option(1, "بسرح كتير وبنسى اللي كنت بعمله", "I drift a lot and lose my place"),
            Option(0, "مش قادر أركز خالص", "I can't focus at all"),
        ),
    ),
    Question(
        qid="q7",
        dim="stress",
        ar="جسمك بيقول إيه؟ (صداع، شد في الرقبة، قلق، ضربات قلب سريعة)",
        en="What is your body saying? (headache, tight neck, anxiety, racing heart)",
        options=(
            Option(3, "مفيش أعراض", "No symptoms"),
            Option(2, "بتحصل أحيانًا", "Sometimes"),
            Option(1, "معظم الأيام", "Most days"),
            Option(0, "كل يوم تقريبًا وبتأثر عليّ", "Almost daily, and it affects me"),
        ),
    ),
    Question(
        qid="q8",
        dim="motivation",
        ar="طاقتك على مدار اليوم؟",
        en="How is your energy through the day?",
        options=(
            Option(3, "ثابتة، بقدر أعمل اللي ورايا", "Steady, I get through what I need to"),
            Option(2, "بتقل بعد الظهر بس برجع", "It dips after noon, then comes back"),
            Option(1, "بتخلص بسرعة وبحتاج وقت طويل أرجعلها", "It drains fast and takes long to come back"),
            Option(0, "مصحّي ومش قادر أعمل أي حاجة", "I wake up and can't do anything"),
        ),
    ),
    Question(
        qid="q9",
        dim="confidence",
        ar="لما تغلط أو تفشل في حاجة، بتكلم نفسك إزاي؟",
        en="When you mess up or fail at something, how do you talk to yourself?",
        options=(
            Option(3, "بشوف الغلط وأكمل، من غير ما أقسو على نفسي", "I look at it and move on, without being harsh"),
            Option(2, "بزعل شوية وبعدها بعدّي", "I feel bad for a bit, then let it go"),
            Option(1, "بلوم نفسي كتير وبفضل فاكرها", "I blame myself a lot and keep replaying it"),
            Option(0, "بقسو على نفسي جدًا وبحس إني فاشل", "I'm very harsh on myself, I feel like a failure"),
        ),
    ),
    Question(
        qid="q10",
        dim="support",
        ar="فيه وقت بتعمله حاجة بتحبها لمجرد إنك بتحبها؟",
        en="Do you have time for something you do just because you enjoy it?",
        options=(
            Option(3, "أيوه، منتظم فيها", "Yes, regularly"),
            Option(2, "أحيانًا", "Sometimes"),
            Option(1, "نادر جدًا", "Very rarely"),
            Option(0, "مفيش خالص، مش فاضي لنفسي", "Never, I have no room for myself"),
        ),
    ),
)

QUESTIONS_BY_ID = {q.qid: q for q in QUESTIONS}
TOTAL_QUESTIONS = len(QUESTIONS)
MAX_PER_QUESTION = 3


def question_at(index: int) -> Question:
    return QUESTIONS[index]


def score_answers(answers: dict[str, int]) -> dict:
    """answers: {qid: source_option_index}. بيرجع الدرجات والتصنيف."""
    dim_points: dict[str, list[int]] = {d: [] for d in DIM_ORDER}
    for q in QUESTIONS:
        if q.qid not in answers:
            continue
        idx = answers[q.qid]
        if not 0 <= idx < len(q.options):
            continue
        dim_points[q.dim].append(q.options[idx].score)

    dims: dict[str, int] = {}
    for dim, points in dim_points.items():
        if points:
            dims[dim] = round(sum(points) / (len(points) * MAX_PER_QUESTION) * 100)
        else:
            dims[dim] = 0

    total = round(sum(dims.values()) / len(dims)) if dims else 0
    if total >= 70:
        band = "good"
    elif total >= 45:
        band = "mid"
    else:
        band = "low"

    urgent = total < 30 or min(dims.values()) <= 20 if dims else False

    ranked = sorted(dims.items(), key=lambda kv: kv[1], reverse=True)
    return {
        "dims": dims,
        "total": total,
        "band": band,
        "urgent": bool(urgent),
        "strengths": [d for d, _ in ranked[:2]],
        "weak": [d for d, _ in ranked[-2:]][::-1],
        "answered": len(answers),
    }


def is_complete(answers: dict[str, int]) -> bool:
    return all(q.qid in answers for q in QUESTIONS)
