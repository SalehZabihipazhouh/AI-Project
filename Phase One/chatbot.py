import datetime
import random
import re
import time

REFLECTIONS = {
    "am": "are", "was": "were", "i": "you", "i'm": "you're",
    "my": "your", "are": "am", "your": "my", "you": "me", "me": "you",
}
NON_NAMES = {
    "fine", "good", "great", "okay", "ok", "tired", "sad", "happy", "bored",
    "hungry", "busy", "stressed", "here", "ready", "not", "just", "really",
    "so", "from", "at", "in", "on", "to", "for", "with", "back", "free",
    "done", "sick", "late", "awake", "asleep", "cool", "bad", "still", "also",
    "only", "actually", "honestly", "pretty", "kinda", "a", "the", "student",
    "sorry", "sure", "doing", "human", "real", "boy", "girl", "man", "guy",
}
BAD_MEM = {"bad", "name", "pleasure", "laptop", "day", "fault", "mind", "own", "favorite", "fav"}

MULTI_RULES = [
    ("nice_meet", r"\b(nice|glad|good) to meet (you|u)\b", ["nice to meet you too!", "likewise haha, how's it going?"]),
    ("thanks", r"\b(thanks|thank you|thank u|thx|ty)\b", ["no problem!", "anytime lol"]),
    ("sorry", r"\b(sorry|my bad|apologies|oops)\b", ["no worries at all!", "all good lol, don't stress it"]),
    ("good_wish", r"\bgood (?:morning|afternoon|evening|luck)\b", ["thanks, same to you!", "haha appreciate it!"]),
    ("good_reply", r"\b(i'?m good|im good|doing good|pretty good|not bad|i'?m fine|im fine|doing well|going well)\b|^good(?:,|!|\.|$|\s+(?:thanks|thx|ty|you|u|and|wbu)\b)", [
        "nice, glad to hear it", "oh good, at least someone's having a decent day",
    ]),
    ("how_are_you", r"\b(how (?:are|r) (?:you|u)|hru|how'?s it going|how (?:you|u) doing|how (?:was|is|'s|did) (?:your|ur) (?:day|week)|how (?:are|r) things|how'?s everything|what'?s up|whats up|wassup|sup|and you|wbu)\b|\b(?:you|u)\?$", [
        "doing alright, just a bit tired tbh", "pretty chill right now, surviving the week", "not bad at all, kinda busy with classes tho",
    ]),
    ("wellbeing", r"\b((?:is )?everything (?:is )?(?:good|ok|okay|alright|fine)|(?:are |r )?(?:you|u) (?:ok|okay|alright|good))\b", [
        "yeah all good, just a little worn out", "mostly yeah, just need some sleep haha",
    ]),
    ("wyd", r"\b(wyd|whatcha doing|what (?:are|r) (?:you|u) (?:doing|up to)|what (?:you|u) (?:doing|up to))\b", [
        "just sitting at my desk pretending to study", "scrolling on my phone with a cup of tea", "supposed to be finishing a uni assignment right now",
    ]),
    ("name", r"\b(what'?s your name|whats your name|what is your name|who are you|ur name)\b", ["I'm Sasa", "you can call me Sasa"]),
    ("about_you", r"\b(tell me about (?:yourself|you)|about yourself)\b", ["just a 20yo CS student trying to survive uni and procrastinate less lol"]),
    ("which_uni", r"\b(which|what|where) (?:uni|university|college|school|do (?:you|u) study)\b", ["Shiraz Uni, studying CS", "at Shiraz University"]),
    ("where", r"\b(where (?:are|r) (?:you|u) from|where do (?:you|u) live|where (?:are|r) (?:you|u))\b", ["sitting in my room right now, from Shiraz", "at home avoiding responsibilities lol"]),
    ("age", r"\b(how old (?:are|r) (?:you|u)|your age)\b", ["20, sophomore year", "turned 20 recently"]),
    ("major", r"\b(what do (?:you|u) study|your major|which major|uni|university|college|classes)\b", [
        "studying CS, which mostly means fighting bugs at 2am", "uni has been nonstop lately, too many deadlines",
    ]),
    ("joke", r"\b(joke|funny|make me laugh)\b", ["my sleep schedule is the biggest joke right now tbh", "way too tired to be funny on command lol"]),
    ("bot", r"\b(bot|robot|ai|eliza|chatgpt)\b|\b(?:are you|r u)\s+(?:a\s+)?(?:human|real|machine|program)\b|\bprove it\b", [
        "bro why does everyone jump to calling me a bot lol", "if I were an AI I wouldn't be making dumb typos and procrastinating",
    ]),
    ("surviving", r"\b(surviving|rough week|long story)\b", ["just uni deadlines and zero sleep piling up tbh", "mostly too many assignments at once, nothing dramatic"]),
    ("listen", r"\b(listen|listening|tell me|what happened|story|go ahead|spill)\b", ["nothing dramatic lol, just overwhelmed with uni stuff lately", "tbh just stressed about classes and tired all the time"]),
    ("awake", r"\b(awake|still up|up late|go (?:to |and )?(?:sleep|bed)|sleep now|nap)\b", ["yeah I'll crash in a bit, just wrapping up something small", "haha fair, definitely going to sleep right after this"]),
    ("care", r"\b(need rest|do rest|get some rest|take care|feel better|u should|you should|you need to|sleep well)\b", ["yeah you're right tbh, thanks!", "appreciate it lol, I really should"]),
    ("welcome", r"\b(welcome|no problem|np|anytime|of course)\b", ["haha anytime!", "for sure, appreciate it"]),
    ("hobby", r"\b(hobbies|for fun|free time)\b", ["mostly gaming, watching shows, and wasting too much time online lol"]),
    ("food_state", r"\b(hungry|dinner|lunch|breakfast|eaten)\b", ["kinda hungry tbh, probably gonna grab something soon", "haven't had anything good yet today lol"]),
    ("fav_food", r"\b(favorite|fav|like)\b.*\b(food|eat|pizza|snack|drink)\b", ["pizza or fries at midnight, now I'm hungry thanks lol", "honestly anything spicy, plus way too much tea"]),
    ("fav_media", r"\b(favorite|fav|like)\b.*\b(movie|show|series|music|song|game)\b", ["mostly chill indie stuff or rewatching old comfort shows", "depends on my mood, usually lo-fi or random games"]),
    ("work", r"\b(work|working|coding|programming|laptop|project|homework|assignment)\b", ["nice, working on anything fun or just boring stuff?", "oh nice, productive mode today huh?"]),
    ("tired", r"\b(tired|exhausted|sleepy|insomnia|no sleep|didn't sleep|can't sleep)\b", ["oof yeah, I ran on like 5 hours of sleep last night", "this whole week has been brutal for sleep"]),
    ("nothing", r"\b(nothing|nm|not much|chilling|bored|playing)\b", ["honestly sounds way better than what I have to do", "a chill day beats a stressful one every time"]),
]

SHORT_REACTIONS = {"lol", "haha", "hahaha", "lmao", "nice", "cool", "ok", "okay", "true", "fair", "same", "fr", "hmm", "oh", "ah", "wow", "oof", "damn", "bet", "rip", "alright"}
QUESTION_FALLBACKS = ["idk honestly lol, just one of those days", "good question haha, wish I had a better answer", "honestly not sure, just saying lol"]
TOPIC_PIVOTS = ["wait random question, watched anything good lately?", "sorry my brain is half asleep today lol", "wait what's your plan for the weekend?", "anyway how's the rest of your week looking?"]


def new_state() -> dict:
    return {"memory": [], "recent": [], "user_name": None, "context": None, "turn": 0}


def reflect(text: str) -> str:
    pat = re.compile(r"\b(" + "|".join(re.escape(k) for k in REFLECTIONS) + r")\b")
    return pat.sub(lambda m: REFLECTIONS[m.group(1)], text.lower().strip(" .!?"))


def join_parts(parts: list[str]) -> str:
    out = parts[0]
    for p in parts[1:]:
        out += (" " if out.endswith((".", "!", "?")) else ". ") + p
    return out


def check_traps(lower: str) -> str | None:
    if m := re.search(r"(\d+)\s*([+*])\s*(\d+)|(\d+)\s+-\s+(\d+)", lower):
        if len(re.findall(r"[+\-*]", lower)) > 1:
            return "bro I'm way too tired for multi-step math right now lol"
        a, b = int(m.group(1) or m.group(4)), int(m.group(3) or m.group(5))
        ans = a + b if m.group(2) == "+" else (a * b if m.group(2) == "*" else a - b)
        return random.choice([f"it's {ans} lol, why are you quizzing me?", f"{ans}... doing math tests now? haha"])
    if re.search(r"\b(what day|which day|day is it)\b", lower):
        return f"it's {datetime.datetime.now().strftime('%A')} lol, lost track of the week?"
    if re.search(r"\bwhat time\b", lower):
        return f"my laptop says {datetime.datetime.now().strftime('%H:%M')}, why?"
    return None


def match_open_question(lower: str) -> tuple[str | None, str | None]:
    if m := re.search(r"\bcan (?:you|u) help(?: me)?(?: with| in| on)? ([^?.!]+)", lower):
        return f"depends what part of {reflect(m.group(1))}, I'm kinda rusty tbh—what topic is it?", "help_topic"
    if m := re.search(r"\bcan (?:you|u) ([^?.!]+)", lower):
        return f"wait why, what do you need me to {reflect(m.group(1))} for?", None
    if m := re.search(r"\b(?:do|did|have) (?:you|u) (?:know|like|watch|play|use|hear about) ([^?.!]+)", lower):
        return f"a little bit yeah, why—are you into {reflect(m.group(1))}?", None
    if m := re.search(r"\b(?:explain|tell me about|what is|what's) ([^?.!]+)", lower):
        return f"bro I'm not Google lol, why are you asking about {reflect(m.group(1))}?", None
    return None, None


def get_reply(user_input: str, state: dict) -> tuple[str, bool]:
    lower = user_input.strip().lower()
    if not lower:
        return "hello? still there?", False
    if re.search(r"\b(good night|goodnight|gn)\b", lower):
        return "night! sleep well!", True
    if re.search(r"\b(quit|exit|bye|goodbye|cya|see ya|gtg)\b", lower):
        return "alright, catch you later!", True

    state["turn"] += 1
    prev_ctx, state["context"] = state["context"], None

    if not state["user_name"]:
        if m := re.search(r"\b(?:my name is|call me) ([a-zA-Z]{2,15})\b", user_input, re.I):
            state["user_name"] = m.group(1).capitalize()
            return f"nice to meet you {state['user_name']}, what's up today?", False
        if m := re.search(r"\b(?:i'm|i am) ([a-zA-Z]{2,15})(?:[.,!?]|$)", user_input, re.I):
            cand = m.group(1).lower()
            if cand not in NON_NAMES and not cand.endswith(("ing", "ed")):
                state["user_name"] = cand.capitalize()
                return f"nice to meet you {state['user_name']}, what's up today?", False

    if mem_m := re.search(r"\bmy ([a-zA-Z ]{3,22}?)(?:[.,!?]|$)", lower):
        topic = mem_m.group(1).strip()
        if topic not in state["memory"] and len(topic.split()) <= 3 and not any(w in BAD_MEM for w in topic.split()):
            state["memory"].append(topic)

    is_q = "?" in lower or bool(re.search(r"^(who|what|when|where|why|how)\b|\b(are you|r u|do you|did you|can you|will you|have you|is everything)\b", lower))
    is_short_react = set(re.findall(r"[a-z]+", lower)) <= SHORT_REACTIONS
    reply = check_traps(lower)

    if not reply and prev_ctx == "help_topic" and not is_q and not is_short_react:
        topic_clean = user_input.strip(" .!?")
        if topic_clean and not re.search(r"\b(idk|dunno|nothing|never mind|nvm|yes|no)\b", lower):
            reply = f"oof {topic_clean}... yeah I forgot half of that after the exam lol, is it for homework?"
    elif not reply and prev_ctx == "movie_ask" and not is_q and not is_short_react:
        reply = "nice, I've been meaning to check that out!" if "no" not in lower else "same, I just rewatch old stuff lol"
    elif not reply and prev_ctx == "weekend_ask" and not is_q and not is_short_react:
        reply = "honestly sounds like a solid plan lol"

    if not reply:
        parts, has_hi = [], bool(re.search(r"\b(hi+|hello+|hey+|yo+|salam)\b", lower))
        for _, pat, resps in MULTI_RULES:
            if re.search(pat, lower):
                pool = [r for r in resps if r not in state["recent"]] or resps
                parts.append(random.choice(pool))
                if len(parts) == 2:
                    break
        if parts:
            reply = ("hey! " if (has_hi and state["turn"] <= 2) else "") + join_parts(parts)
            if not reply.endswith(("?", "!")) and not any("wbu?" in r for r in state["recent"][-2:]) and random.random() < 0.25:
                reply += ", wbu?"
        elif has_hi:
            reply = "heyy, what's good?" if state["turn"] == 1 else "haha yeah?"

    if not reply:
        reply, state["context"] = match_open_question(lower)

    if not reply and state["memory"] and state["turn"] >= 4 and random.random() < 0.3:
        reply = f"oh btw, how did that {state['memory'].pop(0)} thing go?"

    if not reply:
        if m := re.search(r"\bi feel ([^?.!]+)", lower):
            reply = random.choice(["damn, any reason you're feeling {0}?", "yeah I get that sometimes too"]).format(reflect(m.group(1)))
        elif m := re.search(r"\bi(?:'m| am) ([^?.!]+)", lower):
            cap = reflect(m.group(1))
            if re.match(r"^(from|at|in|on|about|just|\d+|\w+ing)\b", cap):
                reply = random.choice(["oh nice, sounds chill!", "haha gotcha, how's that going?"])
            else:
                reply = random.choice(["wait really? since when?", f"haha fair, being {cap} is relatable"])
        elif m := re.search(r"\bmy ([a-zA-Z]{3,14})\b", lower):
            w = m.group(1)
            if w not in BAD_MEM:
                reply = random.choice([f"oh nice, how's your {w} going?", f"wait what happened with your {w}?"])
        elif re.search(r"\bwhy\b", lower):
            reply = random.choice(["just uni deadlines and zero sleep piling up lol", "honestly been putting things off all day haha"])
        elif not is_q and re.search(r"\b(yes|yeah|yep|sure)\b", lower):
            reply = random.choice(["okay cool, makes sense", "yeah figured"])
        elif not is_q and re.search(r"\b(no|nope|nah)\b", lower):
            reply = random.choice(["oh really? thought you would", "fair enough lol"])

    if not reply:
        if is_short_react:
            reply = random.choice(["haha yeah", "right?", "fr lol", "exactly"])
        elif is_q:
            if re.search(r"\b(?:do|are|will|did|have) (?:you|u)\b|\b(?:u|you) want\b", lower):
                reply = random.choice(["yeah probably in a bit", "maybe soon, depends", "honestly yeah, kinda"])
            else:
                pool = [r for r in QUESTION_FALLBACKS if r not in state["recent"]] or QUESTION_FALLBACKS
                reply = random.choice(pool)
        else:
            pool = [r for r in TOPIC_PIVOTS if r not in state["recent"]] or TOPIC_PIVOTS
            reply = random.choice(pool)
            state["context"] = "movie_ask" if "watched" in reply else ("weekend_ask" if "weekend" in reply else None)

    state["recent"] = (state["recent"] + [reply])[-5:]
    return reply, False


def send_human(reply: str) -> None:
    time.sleep(min(2.6, max(0.7, len(reply) * 0.035 + random.uniform(0.2, 0.5))))
    words = reply.split()
    cands = [i for i, w in enumerate(words) if len(w) >= 5 and w.isalpha() and w.islower()]
    if cands and random.random() < 0.14:
        idx = random.choice(cands)
        orig = words[idx]
        if diffs := [p for p in range(1, len(orig) - 2) if orig[p] != orig[p + 1]]:
            pos = random.choice(diffs)
            broken = words[:]
            broken[idx] = orig[:pos] + orig[pos + 1] + orig[pos] + orig[pos + 2:]
            print("Friend:", " ".join(broken))
            time.sleep(random.uniform(0.5, 0.9))
            print(f"Friend: *{orig}")
            return
    print("Friend:", reply)


def main() -> None:
    state = new_state()
    print("Chat started! Type 'quit' to end.\n")
    send_human(random.choice(["hey! how's your day going?", "yo, what's up?"]))
    while True:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            break
        reply, should_exit = get_reply(user_input, state)
        send_human(reply)
        if should_exit:
            break


if __name__ == "__main__":
    main()