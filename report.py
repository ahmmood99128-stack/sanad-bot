"""بناء التقرير من الدرجات. مفيش كلام عام: كل سطر مربوط بدرجة بعدد."""
from __future__ import annotations

from assessment import DIMENSIONS, DIM_ORDER

HEADERS = {
    "ar": {
        "title": "🧠 <b>تقرير الدعم النفسي</b>",
        "general": "١. النتيجة العامة",
        "strengths": "٢. نقاط القوة",
        "work": "٣. اللي محتاج شغل",
        "plan": "٤. خطة عملية للأسبوع الجاي",
        "refer": "٥. امتى تلجأ لمتخصص",
        "total": "نتيجتك الكلية",
        "top": "أقوى نقطة عندك",
        "bottom": "أقل نقطة",
        "disclaimer": "أنا دعم نفسي، مش بديل عن دكتور أو أخصائي نفسي.",
    },
    "en": {
        "title": "🧠 <b>Your psychological support report</b>",
        "general": "1. Overall result",
        "strengths": "2. Your strengths",
        "work": "3. What needs work",
        "plan": "4. Practical plan for next week",
        "refer": "5. When to see a professional",
        "total": "Your overall score",
        "top": "Your strongest area",
        "bottom": "Your weakest area",
        "disclaimer": "I'm a support bot, not a substitute for a doctor or therapist.",
    },
}

BAND_LINES = {
    "ar": {
        "good": "نتيجتك بتقول إنك في وضع متوازن نسبيًا دلوقتي. في حاجات بتضغط عليك، بس عندك أدوات بتساعدك تكمل.",
        "mid": "نتيجتك بتقول إن فيه ضغط شغال عليك بشكل واضح. مش وضع خطير، بس لو سيبته كده فترة طويلة هيسحب منك أكتر.",
        "low": "نتيجتك بتقول إن الضغط عندك عالي الفترة دي، وبيأثر على نومك أو طاقتك أو تركيزك. ده مش ضعف منك، وده كمان مش حاجة تتحملها لوحدك.",
    },
    "en": {
        "good": "Your answers say you're in a fairly balanced place right now. Some things are pressing on you, but you have tools that help you keep going.",
        "mid": "Your answers say there's real pressure on you. It isn't a dangerous place, but left alone it will keep taking more out of you.",
        "low": "Your answers say the pressure on you is high right now, and it's showing up in your sleep, energy or focus. That isn't weakness, and it isn't something to carry alone.",
    },
}

DIM_CONTENT = {
    "ar": {
        "stress": {
            "strength": "بتتعامل مع الضغط من غير ما يوقفك. ده مش حظ، ده مهارة.",
            "mid": "التوتر موجود بس لسه بتتحكم فيه. المحتاج إنك تديله تصريف منتظم بدل ما يتخزن في جسمك.",
            "low": "جسمك وعقلك شغالين على أعلى وضع طول الوقت. التوتر المزمن بيسحب من النوم والتركيز والمناعة، ومش هيروح لوحده.",
            "actions": [
                "تمرين تنفس 4-7-8 لمدة 3 دقايق قبل النوم (شهيق 4، حبس 7، زفير 8).",
                "اكتب أكبر 3 حاجات مضايقاك، وقسّمهم: أقدر أحلها / مش بإيدي دلوقتي.",
                "امشي 20 دقيقة من غير موبايل في إيدك.",
                "قلل الكافيين بعد العصر، وخصوصًا لو بتصحى بالليل.",
            ],
        },
        "sleep": {
            "strength": "نومك مستقر، وده أهم حاجة بتسند مزاجك وتركيزك في اليوم اللي بعده.",
            "mid": "بتنام، بس النوم مش بيرجّع طاقتك. النوم المتقطع بيكبّر أي مشكلة بتحصل في يومك.",
            "low": "النوم أول حاجة بتضرب لما الضغط يزيد، وآخر حاجة بناخد بالنا منها. الساعات القليلة بتخلي دماغك تحت ضغط طول اليوم.",
            "actions": [
                "ثبّت وقت النوم والصحوة، حتى في الويكند، بفرق ساعة بالكتير.",
                "اقفل الشاشة قبل النوم بنص ساعة على الأقل.",
                "لو مش نايم بعد 20 دقيقة، اقوم اقعد في نور خفيف لحد ما أحس بالنعاس، وبعدها ارجع.",
                "مفيش كافيين بعد 4 العصر.",
            ],
        },
        "motivation": {
            "strength": "عندك دافع حقيقي ناحية اللي بتعمله، وده بيخلي الاستمرار أسهل بكتير.",
            "mid": "الدافع موجود بس مش بيشدّك. ده طبيعي في فترات، والمهم إنك متستنّاش الحماس عشان تبدأ.",
            "low": "فقدان الدافع غالبًا مش كسل. ده علامة إن طاقتك مستهلكة، أو إن الهدف بقى بعيد عن اللي يهمك فعلًا.",
            "actions": [
                "اختار أصغر خطوة ممكنة (5 دقايق) وابدأ بيها، بدل ما تفكر في المهمة كلها.",
                "قسّم الشغل لمهام صغيرة، وعلّم على كل واحدة خلصت، بشكل تشوفه بعينك.",
                "اربط المهمة بحاجة بتحبها: موسيقى معينة، مكان معين، مشروب بتحبه.",
                "في آخر اليوم اكتب اللي عملته فعلًا، مش اللي كان المفروض تعمله.",
            ],
        },
        "support": {
            "strength": "عندك ناس تلجأ لهم، وده من أقوى العوامل اللي بتحمي من الضغط.",
            "mid": "فيه ناس حواليك، بس مش بتستخدمهم وقت الضيق. القرب مش دعم لحد ما تحكي.",
            "low": "الوحدة بتضخّم أي مشكلة. مجرد إن حد يعرف إنك تعبان بيقلل الحمل، حتى لو مش هيحلها.",
            "actions": [
                "ابعت رسالة لحد واحد بس قريب منك، وقوله إنك مش في أحسن حال.",
                "اتفق مع صاحبك على مكالمة أسبوعية ثابتة، حتى لو 15 دقيقة.",
                "لو مفيش حد قريب، ابدأ بمكان فيه ناس بشكل منتظم: نادي، جروب دراسة، مسجد، كورس.",
                "قبل ما تحكي، قرر إنت عايز إيه: حد يسمع، ولا حد يساعدك تحل.",
            ],
        },
        "confidence": {
            "strength": "ثقتك في نفسك بتسندك، وده بيخليك تجرب وتغلط وتكمل.",
            "mid": "ثقتك بتزيد وتقل حسب اللي حواليك. المحتاج إنها تبقى أقل اعتمادًا على رأي الناس.",
            "low": "الكلام اللي بتقوله لنفسك لما تغلط بيأثر أكتر من الغلطة نفسها. النقد القاسي بيوقف المحاولة قبل ما تبدأ.",
            "actions": [
                "اكتب جملة الغلط اللي بتقولها لنفسك، وبعدين اكتب نفس الجملة لصاحبك لو غلط. لو مش هتقولها له، متقولهاش لنفسك.",
                "في آخر اليوم اكتب 3 حاجات عملتها كويس، حتى لو صغيرة.",
                "لما تاخد قرار صغير، خده في دقيقتين بدل ما تلف عليه ساعة.",
                "بلاش تقارن نفسك باللي بيشوفه الناس من بره. إنت شايف اللي جواك، وهما لأ.",
            ],
        },
        "focus": {
            "strength": "تركيزك شغال، وده معناه إن قدرتك على الإنجاز متاحة.",
            "mid": "بتقدر تركز بس بتقاطع نفسك كتير. كل مقاطعة بتكلفك دقايق ترجع فيها لنفس النقطة.",
            "low": "لو دماغك سايحة، السبب غالبًا مش إنك مش قادر، لكن إن في حاجات كتير بتسحبك، أو نومك مش مظبوط.",
            "actions": [
                "اشتغل 25 دقيقة وراحة 5، لمدة 3 دورات، وبعدها راحة طويلة.",
                "سيب الموبايل في أوضة تانية وقت الشغل، مش على السايلنت جانبك.",
                "اكتب في أول اليوم المهمة الوحيدة اللي لازم تخلص، وابدأ بيها.",
                "خد 10 دقايق مشي بين المهام الطويلة، مش سكرول.",
            ],
        },
    },
    "en": {
        "stress": {
            "strength": "You handle pressure without letting it stop you. That's not luck, it's a skill.",
            "mid": "The stress is there, but you're still on top of it. What's missing is a regular outlet so it doesn't store up in your body.",
            "low": "Your body and mind are running at full alert. Long-term stress drains sleep, focus and immunity, and it doesn't clear on its own.",
            "actions": [
                "Do 4-7-8 breathing for 3 minutes before bed (in 4, hold 7, out 8).",
                "Write down the three biggest things bothering you and split them: can fix / out of my hands.",
                "Walk for 20 minutes with your phone out of your hand.",
                "Cut caffeine after mid-afternoon, especially if you wake at night.",
            ],
        },
        "sleep": {
            "strength": "Your sleep is steady, and that's the biggest thing holding up your mood and focus the next day.",
            "mid": "You sleep, but it isn't restoring you. Broken sleep makes any problem in your day feel bigger.",
            "low": "Sleep is the first thing to go when pressure rises, and the last thing we notice. A short night keeps your brain under load all day.",
            "actions": [
                "Fix your sleep and wake times, weekends included, within an hour.",
                "Screens off at least 30 minutes before bed.",
                "If you're not asleep after 20 minutes, get up, sit in low light until you feel sleepy, then go back.",
                "No caffeine after 4pm.",
            ],
        },
        "motivation": {
            "strength": "You have real drive behind what you do, and that makes sticking with it much easier.",
            "mid": "The drive is there but it isn't pulling you. That's normal in stretches, and the point is not to wait for motivation before starting.",
            "low": "Losing motivation usually isn't laziness. It's a sign your energy is spent, or that the goal drifted away from what actually matters to you.",
            "actions": [
                "Pick the smallest possible first step (5 minutes) and start there instead of thinking about the whole task.",
                "Break the work into small tasks and tick each one off where you can see it.",
                "Attach the task to something you like: a specific playlist, a place, a drink you enjoy.",
                "At the end of the day, write what you actually did, not what you were supposed to do.",
            ],
        },
        "support": {
            "strength": "You have people you can go to, and that's one of the strongest protections against stress.",
            "mid": "There are people around you, but you don't use them when it's hard. Closeness isn't support until you actually say something.",
            "low": "Isolation makes any problem louder. Someone simply knowing you're struggling takes weight off, even if they can't fix it.",
            "actions": [
                "Message one person close to you and say you're not in a good place.",
                "Set a fixed weekly call with a friend, even 15 minutes.",
                "If nobody feels close, start somewhere with people regularly: a gym, a study group, a course, a mosque.",
                "Before you talk, decide what you want: someone to listen, or someone to help you solve it.",
            ],
        },
        "confidence": {
            "strength": "Your confidence carries you, and it lets you try, fail and keep going.",
            "mid": "Your confidence rises and falls with who's around you. What's missing is it depending less on other people's opinions.",
            "low": "What you tell yourself after a mistake hits harder than the mistake. Harsh self-criticism stops the attempt before it starts.",
            "actions": [
                "Write the sentence you say to yourself when you mess up, then write it as if to a friend. If you wouldn't say it to them, don't say it to you.",
                "At the end of the day, write three things you did well, even small ones.",
                "When a small decision comes up, make it in two minutes instead of circling it for an hour.",
                "Stop comparing yourself to what people see from outside. You see your inside, they don't.",
            ],
        },
        "focus": {
            "strength": "Your focus is working, which means your ability to get things done is available to you.",
            "mid": "You can focus, but you interrupt yourself a lot. Every interruption costs minutes to get back to the same point.",
            "low": "If your head is drifting, the cause usually isn't that you can't focus. It's that too much is pulling at you, or your sleep isn't right.",
            "actions": [
                "Work 25 minutes, rest 5, for three rounds, then take a longer break.",
                "Leave your phone in another room while you work, not on silent next to you.",
                "Write the one task that has to get done today, and start with it.",
                "Take 10 minutes walking between long tasks, not scrolling.",
            ],
        },
    },
}

BASE_PLAN = {
    "ar": [
        "امشي 20-30 دقيقة، من غير موبايل في إيدك.",
        "راجع الأسبوع: إيه اللي نفع؟ وإيه اللي مش نافع؟ وكمّل على اللي نفع.",
        "يوم خفيف: نص ساعة حاجة بتحبها، من غير شاشة.",
    ],
    "en": [
        "Walk for 20-30 minutes with your phone out of your hand.",
        "Review the week: what worked, what didn't, and keep what worked.",
        "A light day: half an hour of something you enjoy, no screens.",
    ],
}

DAYS = {
    "ar": ["السبت", "الأحد", "الاتنين", "التلات", "الأربع", "الخميس", "الجمعة"],
    "en": ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
}

REFERRAL = {
    "ar": {
        "base": (
            "مش لازم توصل لآخر درجة عشان تروح لمتخصص. لو الضغط مستمر أكتر من أسبوعين، "
            "أو بقى بيأثر على نومك وأكلك وشغلك، أو حسّيت إنك بتعزل نفسك، ده وقت تكلم حد."
        ),
        "urgent": (
            "نتيجتك فيها إشارات إنك محتاج دعم قريب، مش بعدين. لو في أي وقت حسّيت إنك مش عايز تكمل، "
            "أو إنك بتفكر تأذي نفسك، اتصل دلوقتي: 08008880700 (مجاني، 24 ساعة) أو 16328. "
            "ولو في خطر على حياتك في اللحظة دي: الإسعاف 123."
        ),
        "always": "ولو في أي وقت فكرت تأذي نفسك، متستناش: 08008880700 (الأمانة العامة للصحة النفسية، مجاني، 24 ساعة).",
    },
    "en": {
        "base": (
            "You don't have to reach the bottom before seeing a professional. If the pressure has lasted more than "
            "two weeks, is hitting your sleep, appetite or work, or you notice you're cutting yourself off, that's the time."
        ),
        "urgent": (
            "Your answers carry signs that you need support soon, not later. If at any point you don't want to keep going, "
            "or you think about hurting yourself, call now: 08008880700 (free, 24/7) or 16328. "
            "If your life is in immediate danger right now: ambulance 123."
        ),
        "always": "And if you ever think about hurting yourself, don't wait: 08008880700 (Egypt mental health line, free, 24/7).",
    },
}


def _dim_name(dim: str, family: str) -> str:
    return DIMENSIONS[dim][family]


def _pick_line(dim: str, score: int, family: str) -> str:
    content = DIM_CONTENT[family][dim]
    if score >= 70:
        return content["strength"]
    if score >= 45:
        return content["mid"]
    return content["low"]


def build_week_plan(scores: dict, family: str) -> list[tuple[str, str]]:
    """7 أيام، كل يوم بند واحد، والبند جاي من أضعف منطقتين + عادات أساسية."""
    weak = scores.get("weak") or DIM_ORDER[-2:]
    first = weak[0] if weak else "stress"
    second = weak[1] if len(weak) > 1 else "sleep"
    a1 = DIM_CONTENT[family][first]["actions"]
    a2 = DIM_CONTENT[family][second]["actions"]
    base = BASE_PLAN[family]

    items = [a1[0], a2[0], base[0], a1[1], a2[1], base[1], base[2]]
    days = DAYS[family]
    return list(zip(days, items))


def build_report(scores: dict, family: str = "ar", date_str: str = "") -> str:
    """التقرير النهائي كنص HTML جاهز لتيليجرام."""
    h = HEADERS[family]
    dims = scores["dims"]
    total = scores["total"]
    band = scores["band"]
    strengths = scores.get("strengths") or []
    weak = scores.get("weak") or []
    top = strengths[0] if strengths else DIM_ORDER[0]
    bottom = weak[0] if weak else DIM_ORDER[-1]

    lines: list[str] = []
    lines.append(h["title"])
    if date_str:
        lines.append(f"<i>{date_str}</i>")
    lines.append("")

    # ١. النتيجة العامة
    lines.append(f"<b>{h['general']}</b>")
    lines.append(BAND_LINES[family][band])
    lines.append(f"{h['total']}: <b>{total}/100</b>")
    lines.append(
        f"{h['top']}: {_dim_name(top, family)} ({dims[top]}/100) · "
        f"{h['bottom']}: {_dim_name(bottom, family)} ({dims[bottom]}/100)"
    )
    all_dims = " · ".join(f"{_dim_name(d, family)} {dims[d]}/100" for d in DIM_ORDER)
    label = "كل المقاييس" if family == "ar" else "All scores"
    lines.append(f"<i>{label}: {all_dims}</i>")
    lines.append("")

    # ٢. نقاط القوة
    lines.append(f"<b>{h['strengths']}</b>")
    for dim in strengths:
        lines.append(f"• <b>{_dim_name(dim, family)} — {dims[dim]}/100</b>: {_pick_line(dim, dims[dim], family)}")
    lines.append("")

    # ٣. اللي محتاج شغل
    lines.append(f"<b>{h['work']}</b>")
    for dim in weak:
        lines.append(f"• <b>{_dim_name(dim, family)} — {dims[dim]}/100</b>: {_pick_line(dim, dims[dim], family)}")
    lines.append("")

    # ٤. الخطة
    lines.append(f"<b>{h['plan']}</b>")
    for day, item in build_week_plan(scores, family):
        lines.append(f"• <b>{day}:</b> {item}")
    lines.append("")

    # ٥. متخصص
    lines.append(f"<b>{h['refer']}</b>")
    ref = REFERRAL[family]
    lines.append(ref["urgent"] if scores.get("urgent") else ref["base"])
    lines.append(ref["always"])
    lines.append("")
    lines.append(f"— <i>{h['disclaimer']}</i>")
    return "\n".join(lines)


def report_plain(report_html: str) -> str:
    """نسخة من غير وسوم، للصوت."""
    out = report_html.replace("<b>", "").replace("</b>", "").replace("<i>", "").replace("</i>", "")
    out = out.replace("•", "-")
    return out
