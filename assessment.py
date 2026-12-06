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


# --------------------------------------------------------------------------
# نسخ تانية من نفس الأسئلة، عشان كل تقييم يطلع بأسئلة مختلفة.
# كل نسخة بنفس qid ونفس ترتيب الدرجات (3 للأفضل لحد 0)، فالحساب ما بيتأثرش.
# --------------------------------------------------------------------------
_EXTRA: dict[str, tuple[Question, ...]] = {
    "q1": (
        Question(
            qid="q1",
            dim="stress",
            ar="لما تصحى الصبح، أول إحساسك بيكون إيه؟",
            en="When you wake up, what's the first feeling you notice?",
            options=(
                Option(3, "نشيط ومستعد لليوم", "Energised and ready for the day"),
                Option(2, "عادي، بصحى وأكمل", "Normal, I get up and carry on"),
                Option(1, "تقيل ومش عايز أبدأ", "Heavy, I don't want to start"),
                Option(0, "مضغوط من أول دقيقة", "Already tense from the first minute"),
            ),
        ),
        Question(
            qid="q1",
            dim="stress",
            ar="إيه أكتر حاجة كانت بتشغل بالك الأيام اللي فاتت؟",
            en="What's been on your mind most these past days?",
            options=(
                Option(3, "مفيش حاجة كبيرة، الدنيا ماشية", "Nothing big, things are fine"),
                Option(2, "حاجات صغيرة وبتعدي", "Small things that pass"),
                Option(1, "حاجات كتير وبتفضل في دماغي", "Lots, and they stay in my head"),
                Option(0, "كل حاجة بقت تقيلة عليّا", "Everything feels heavy"),
            ),
        ),
    ),
    "q2": (
        Question(
            qid="q2",
            dim="sleep",
            ar="إيه أكتر حاجة بتحصل معاك في النوم؟",
            en="What happens most with your sleep?",
            options=(
                Option(3, "بنام على طول وبكمل الليل", "I fall asleep fast and sleep through"),
                Option(2, "بتأخر شوية بس بنام", "I take a while, but I sleep"),
                Option(1, "بصحى كذا مرة في الليل", "I wake up several times"),
                Option(0, "بفضل صاحي لحد الفجر أو بنام ساعة وساعة", "Up till dawn, or an hour here and there"),
            ),
        ),
        Question(
            qid="q2",
            dim="sleep",
            ar="الصبح بتحس إن جسمك مرتاح؟",
            en="Do you feel rested in the morning?",
            options=(
                Option(3, "أيوه، مرتاح ونشيط", "Yes, rested and fresh"),
                Option(2, "نص نص", "So-so"),
                Option(1, "تعبان ومصدّع", "Tired and headachy"),
                Option(0, "مهدود ومش قادر أقوم", "Wrecked, I can't get up"),
            ),
        ),
    ),
    "q3": (
        Question(
            qid="q3",
            dim="motivation",
            ar="لما تفكر في مهامك (مذاكرة، شغل، تمرين)، إيه أول إحساس؟",
            en="When you think about your tasks, what's the first feeling?",
            options=(
                Option(3, "عندي رغبة أبدأ", "I want to start"),
                Option(2, "بعملها بس مش متحمس", "I do them, without much drive"),
                Option(1, "بأجّل وبعملها بالعافية", "I delay them and force myself"),
                Option(0, "مش قادر أبدأ خالص", "I can't start at all"),
            ),
        ),
        Question(
            qid="q3",
            dim="motivation",
            ar="آخر مرة حسّيت إنك فخور بحاجة عملتها؟",
            en="When did you last feel proud of something you did?",
            options=(
                Option(3, "قريب جدًا", "Very recently"),
                Option(2, "من أسبوعين كده", "A couple of weeks ago"),
                Option(1, "مش فاكر بقالي فترة", "Can't remember, it's been a while"),
                Option(0, "بقالي كتير وحاسس إني واقف", "Long ago, and I feel stuck"),
            ),
        ),
    ),
    "q4": (
        Question(
            qid="q4",
            dim="support",
            ar="لو محتاج تتكلم دلوقتي، هتكلم مين؟",
            en="If you needed to talk right now, who would you call?",
            options=(
                Option(3, "فيه حد قريب أكلمه على طول", "Someone close I can call right away"),
                Option(2, "فيه حد بس مش دايمًا", "Someone, but not always"),
                Option(1, "صعب ألاقي حد", "It's hard to find anyone"),
                Option(0, "مفيش حد", "No one"),
            ),
        ),
        Question(
            qid="q4",
            dim="support",
            ar="بتحس إن الناس اللي حواليك فاهمينك؟",
            en="Do the people around you get you?",
            options=(
                Option(3, "أيوه، فاهميني", "Yes, they do"),
                Option(2, "أحيانًا", "Sometimes"),
                Option(1, "قليل", "Rarely"),
                Option(0, "حاسس إني لوحدي", "I feel alone"),
            ),
        ),
    ),
    "q5": (
        Question(
            qid="q5",
            dim="confidence",
            ar="لو حد طلب منك حاجة صعبة، بتعمل إيه؟",
            en="If someone asks you for something hard, what do you do?",
            options=(
                Option(3, "بقول تمام وبعملها وأنا مطمن", "Say yes and do it, confident"),
                Option(2, "بقول تمام بس بقلق شوية", "Say yes, a bit anxious"),
                Option(1, "بتردد وبحس إني مش هعرف", "Hesitate, sure I can't"),
                Option(0, "برفض على طول لأني مش واثق فيا", "Refuse, because I don't trust myself"),
            ),
        ),
        Question(
            qid="q5",
            dim="confidence",
            ar="لو حد مدحك، بتصدّقه؟",
            en="When someone praises you, do you believe it?",
            options=(
                Option(3, "أيوه، وبيفرق معايا", "Yes, and it matters to me"),
                Option(2, "بحاول أصدّق", "I try to"),
                Option(1, "بحس إنه بيجامّل", "Feels like they're being polite"),
                Option(0, "مش بصدّق خالص", "I don't believe it at all"),
            ),
        ),
    ),
    "q6": (
        Question(
            qid="q6",
            dim="focus",
            ar="بتقدر تخلص مذاكرة أو شغل من غير ما تمسك الموبايل؟",
            en="Can you finish a study or work block without picking up your phone?",
            options=(
                Option(3, "أيوه، بجلسة واحدة", "Yes, in one sitting"),
                Option(2, "بمسكه مرة أو مرتين", "Once or twice"),
                Option(1, "كل شوية بمسكه", "Every few minutes"),
                Option(0, "مش بقدر أكمل ١٠ دقايق", "I can't last ten minutes"),
            ),
        ),
        Question(
            qid="q6",
            dim="focus",
            ar="دماغك بتسرح قد إيه في اليوم؟",
            en="How often does your mind drift during the day?",
            options=(
                Option(3, "نادرًا", "Rarely"),
                Option(2, "أحيانًا", "Sometimes"),
                Option(1, "كتير", "Often"),
                Option(0, "طول الوقت مش موجود", "I'm checked out most of the time"),
            ),
        ),
    ),
    "q7": (
        Question(
            qid="q7",
            dim="stress",
            ar="حاسس بشد أو وجع في جسمك (رقبة، كتاف، بطن)؟",
            en="Any tension or pain in your body (neck, shoulders, stomach)?",
            options=(
                Option(3, "مفيش", "None"),
                Option(2, "خفيف", "Mild"),
                Option(1, "موجود وبيزعجني", "There, and it bothers me"),
                Option(0, "دايمًا موجود", "Always there"),
            ),
        ),
        Question(
            qid="q7",
            dim="stress",
            ar="قلبك بيدق بسرعة أو إيديك بترتعش من غير مجهود؟",
            en="Does your heart race or your hands shake without exertion?",
            options=(
                Option(3, "مفيش", "No"),
                Option(2, "نادرًا", "Rarely"),
                Option(1, "أوقات كتير", "Often"),
                Option(0, "كتير أوي وبيخضني", "A lot, and it scares me"),
            ),
        ),
    ),
    "q8": (
        Question(
            qid="q8",
            dim="motivation",
            ar="طاقتك بتخلص إمتى في اليوم؟",
            en="When does your energy run out?",
            options=(
                Option(3, "بفضل فيها لآخر اليوم", "I last till the end of the day"),
                Option(2, "بتخلص بالليل وده طبيعي", "At night, which is normal"),
                Option(1, "بتخلص بدري وأنا لسه عندي حاجات", "Early, with things left to do"),
                Option(0, "مفيش طاقة من أول اليوم", "There's none from the start"),
            ),
        ),
        Question(
            qid="q8",
            dim="motivation",
            ar="لو عندك وقت فاضي، بتعمل فيه إيه؟",
            en="With free time, what do you do?",
            options=(
                Option(3, "بحب أعمل حاجة مفيدة أو أخرج", "Something useful, or go out"),
                Option(2, "برتاح شوية وأعمل حاجة", "Rest a bit, then something"),
                Option(1, "بفضل نايم أو على الموبايل", "Sleep or scroll"),
                Option(0, "مش عارف أعمله إيه ومش قادر أتحرك", "Don't know, and can't move"),
            ),
        ),
    ),
    "q9": (
        Question(
            qid="q9",
            dim="confidence",
            ar="لما حد ينتقدك، بتاخدها إزاي؟",
            en="When someone criticises you, how does it land?",
            options=(
                Option(3, "بشوف فيها حاجة أتعلمها", "I look for what I can learn"),
                Option(2, "بتضايقني شوية وبعدين بعدّي", "It stings, then I move on"),
                Option(1, "بفضل أفكر فيها كتير", "I keep chewing on it"),
                Option(0, "بتحطمني وبحس إني فاشل", "It crushes me"),
            ),
        ),
        Question(
            qid="q9",
            dim="confidence",
            ar="بتحس إنك كفاية في اللي بتعمله؟",
            en="Do you feel good enough at what you do?",
            options=(
                Option(3, "أيوه معظم الوقت", "Yes, most of the time"),
                Option(2, "أحيانًا", "Sometimes"),
                Option(1, "قليل", "Rarely"),
                Option(0, "مش حاسس خالص", "Not at all"),
            ),
        ),
    ),
    "q10": (
        Question(
            qid="q10",
            dim="support",
            ar="آخر مرة عملت حاجة لمجرد إنك بتحبها؟",
            en="When did you last do something just because you enjoy it?",
            options=(
                Option(3, "الأسبوع ده", "This week"),
                Option(2, "الشهر ده", "This month"),
                Option(1, "مش فاكر", "Can't remember"),
                Option(0, "بقالي كتير جدًا", "A very long time"),
            ),
        ),
        Question(
            qid="q10",
            dim="support",
            ar="فيه حد بتقعد معاه وتقدر تتكلم براحتك؟",
            en="Is there someone you can sit with and talk freely?",
            options=(
                Option(3, "أيوه، وبيحصل كتير", "Yes, often"),
                Option(2, "أحيانًا", "Sometimes"),
                Option(1, "نادرًا", "Rarely"),
                Option(0, "مفيش", "No one"),
            ),
        ),
    ),
}

VARIANTS: dict[str, tuple[Question, ...]] = {q.qid: (q,) + _EXTRA.get(q.qid, ()) for q in QUESTIONS}


def pick_variants(rng=None) -> list[int]:
    """نسخة مختلفة لكل سؤال في كل تقييم."""
    import random

    rng = rng or random
    return [rng.randrange(len(VARIANTS[q.qid])) for q in QUESTIONS]


def question(slot: int, variant: int = 0) -> Question:
    base = QUESTIONS[slot]
    opts = VARIANTS[base.qid]
    return opts[int(variant) % len(opts)]
