"""Text From Dad.

Picks the single best dad-text from a small hand-written pool by scoring
each candidate for dad-voice, concrete detail, and punchiness, then writes
the winner to /output/entry.txt. Deterministic: same pool, same winner.
"""

import os

# Every candidate is written to sound like a real dad text: a short
# acknowledgement, then unsolicited but genuinely useful advice about
# something specific and checkable, signed off the same way every time.
CANDIDATES = [
    "Sounds good. Also, your left rear tire looks low in that photo. "
    "Don't just look at it, check the pressure. The gauge is in your glovebox. - Dad",
    "Good. Now check your oil before that trip. The dipstick is right there, "
    "it takes two minutes. Don't wait for a light to tell you. - Dad",
    "Saw the weather. Put a real jacket in the car, not that thin one. "
    "And top off the washer fluid while you're out there. - Dad",
    "Happy birthday. Now go put air in that spare too, not just the four on "
    "the ground. Nobody checks the spare until they need it. - Dad",
    "Nice grill. Don't leave it greasy overnight, you'll get raccoons. "
    "Scrape it hot and cover it when it cools. - Dad",
    "Call your mother. She won't ask, but she noticed. Two minutes, "
    "that's all it takes. - Dad",
]

# Words that mark concrete, checkable detail. A dad text that names a
# physical thing you can go look at beats a vague one every time. The
# bonus is capped below so a line cannot win just by stacking nouns.
CONCRETE_WORDS = (
    "tire", "pressure", "gauge", "glovebox", "oil", "dipstick", "spare",
    "jacket", "washer fluid", "grill", "photo", "air",
)

# The other half of dad-voice: the quiet emotional jab. Half of all dad
# texts are really about family, delivered sideways so it does not look
# like feelings. The first scoring pass missed this entirely and buried
# the "call your mother" line at the bottom, so it gets its own bonus.
FAMILY_MARKERS = ("mother", "mom", "birthday", "noticed", "won't ask", "proud")

# Openers that sound like a dad acknowledging your message before pivoting
# straight to the thing he actually texted about.
ACK_OPENERS = ("sounds good", "good.", "happy birthday", "nice", "saw")


def score_line(line: str) -> float:
    """Score one candidate. Higher is more dad.

    Hard rules first: the entry must be 1-160 characters and must end
    with the sign-off. Anything failing those scores negative infinity.
    """
    text = line.strip()
    if not (1 <= len(text) <= 160):
        return float("-inf")
    if not text.endswith("- Dad"):
        return float("-inf")

    lower = text.lower()
    score = 0.0

    # Dad-voice markers: an acknowledgement opener, then a pivot word
    # like "also" or "now" into the unsolicited advice.
    if lower.startswith(ACK_OPENERS):
        score += 2.0
    if " also," in lower or " now " in lower:
        score += 1.5

    # Concrete-detail bonus: one point per distinct checkable thing
    # named, capped at 3 so noun-stacking alone cannot carry a line.
    score += min(3.0, sum(1.0 for word in CONCRETE_WORDS if word in lower))

    # Family/warmth bonus: the sideways emotional jab, capped at 2.
    score += min(2.0, sum(1.0 for word in FAMILY_MARKERS if word in lower))

    # Second-person specificity: dad texts are about YOUR tire, YOUR
    # mother. A line that never says "you/your" is not talking to anyone.
    if " you" in lower or lower.startswith("call your"):
        score += 1.0

    # A direct instruction ("check", "put", "don't", "call") is the
    # backbone of a dad text. Reward imperatives, cap the bonus.
    imperatives = ("check", "put", "don't", "call", "top off", "scrape", "cover")
    score += min(3.0, sum(1.0 for verb in imperatives if verb in lower))

    # Punchiness: dad texts are short sentences. Reward lines built from
    # several tight sentences over one long run-on.
    sentences = [s for s in text.split(". ") if s.strip()]
    score += min(2.0, 0.5 * len(sentences))

    # Length sweet spot: long enough to carry the advice, short enough
    # to read like a text. Peak near 130 characters, taper both ways.
    score -= abs(len(text) - 130) / 40.0

    return score


def pick_best(candidates):
    """Return the highest-scoring candidate; ties break to the first seen."""
    scored = [(score_line(line), index, line) for index, line in enumerate(candidates)]
    scored.sort(key=lambda item: (-item[0], item[1]))
    return scored[0][2], scored


def main():
    winner, scored = pick_best(CANDIDATES)
    for score, _index, line in scored:
        print(f"{score:6.2f}  {len(line):3d} chars  {line[:60]}...")
    # Final gate check before anything touches disk: the output contract
    # is 1-160 UTF-8 characters of real text. Fail loudly rather than
    # write an entry that would be rejected downstream.
    assert 1 <= len(winner) <= 160, f"winner length {len(winner)} out of range"
    assert winner.strip(), "winner is whitespace only"
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(winner)
    os.chmod(path, 0o644)
    print("WINNER:", winner)


if __name__ == "__main__":
    main()
