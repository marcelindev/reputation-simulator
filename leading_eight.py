# The "Leading Eight" social norms

GOOD, BAD = 1, 0  # reputation values
C, D = 0, 1  # actions: 0 = cooperate (help), 1 = defect (games_and_strategies)

# Initial reputation of all players under a Leading-Eight norm.
# Starting all players as GOOD is only documented for Standing (Leading1);
# the appropriate initial state for the other seven norms is an open question.
INITIAL_REPUTATION = GOOD

# Assessment d(own reputation, recipient reputation, action) -> new reputation.
# Common to all eight norms:
#   d(G,G,C)=G, d(B,G,C)=G, d(G,G,D)=B, d(B,G,D)=B, d(G,B,D)=G
# Free entries: a = d(G,B,C), b = d(B,B,C), c = d(B,B,D).
LEADING_EIGHT = {  # (a, b, c)
    "Leading1": (1, 1, 0),  # Standing
    "Leading2": (0, 1, 0),  # Consistent standing
    "Leading3": (1, 1, 1),  # Simple standing
    "Leading4": (1, 0, 1),
    "Leading5": (0, 1, 1),
    "Leading6": (0, 0, 1),  # Stern judging
    "Leading7": (1, 0, 0),  # Strict standing / Staying
    "Leading8": (0, 0, 0),  # Judging
}

LEADING_EIGHT_NAMES = ["Leading%d" % k for k in range(1, 9)]


def build_d(a, b, c):
    """Assessment table: d[(own, recipient)] = (new rep if C, new rep if D)."""
    return {
        (GOOD, GOOD): (GOOD, BAD),
        (BAD, GOOD): (GOOD, BAD),
        (GOOD, BAD): (a, GOOD),
        (BAD, BAD): (b, c),
    }


def to_binary(rep):
    """A reputation counts as good iff it is >= 0.5."""
    return GOOD if rep >= 0.5 else BAD


def new_reputation(d, own_rep, recipient_rep, action):
    return d[(to_binary(own_rep), to_binary(recipient_rep))][int(action)]


def action_rule(d):
    """Action rule p(own, recipient) matching assessment d:
    cooperate iff cooperating yields GOOD and defecting yields BAD, else defect.
    Not used by the simulator yet (strategies currently are plain discriminators)."""
    return {
        key: (C if (onC == GOOD and onD == BAD) else D)
        for key, (onC, onD) in d.items()
    }
