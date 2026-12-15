import os

# A state is 7 bytes, one per movable corner piece (the down-left-back
# corner never moves under U/R/F turns).  Byte k describes piece k as
# position*3 + axis, where axis says which way the piece's up/down
# sticker points: 0 = up/down axis, 1 = right/left axis, 2 = front/back
# axis.  A turn sends every (position, axis) code to a fixed new code,
# so applying a turn is one bytes.translate call.
#
# Corner positions, in order: URF, URB, ULB, ULF, DRF, DRB, DLF.
# Each table below lists, for codes 0..20, the code after that turn.
_RAW = (
    # U, U2, U'
    (9, 11, 10, 0, 2, 1, 3, 5, 4, 6, 8, 7, 12, 13, 14, 15, 16, 17, 18, 19, 20),
    (6, 7, 8, 9, 10, 11, 0, 1, 2, 3, 4, 5, 12, 13, 14, 15, 16, 17, 18, 19, 20),
    (3, 5, 4, 6, 8, 7, 9, 11, 10, 0, 2, 1, 12, 13, 14, 15, 16, 17, 18, 19, 20),
    # R, R2, R'
    (5, 4, 3, 17, 16, 15, 6, 7, 8, 9, 10, 11, 2, 1, 0, 14, 13, 12, 18, 19, 20),
    (15, 16, 17, 12, 13, 14, 6, 7, 8, 9, 10, 11, 3, 4, 5, 0, 1, 2, 18, 19, 20),
    (14, 13, 12, 2, 1, 0, 6, 7, 8, 9, 10, 11, 17, 16, 15, 5, 4, 3, 18, 19, 20),
    # F, F2, F'
    (13, 12, 14, 3, 4, 5, 6, 7, 8, 1, 0, 2, 19, 18, 20, 15, 16, 17, 10, 9, 11),
    (18, 19, 20, 3, 4, 5, 6, 7, 8, 12, 13, 14, 9, 10, 11, 15, 16, 17, 0, 1, 2),
    (10, 9, 11, 3, 4, 5, 6, 7, 8, 19, 18, 20, 1, 0, 2, 15, 16, 17, 13, 12, 14),
)
_PAD = bytes(235)
# Move id = face*3 + (quarter turns - 1); faces U=0, R=1, F=2.
TABLES = [bytes(t) + _PAD for t in _RAW]
FACE_TABLES = (TABLES[0:3], TABLES[3:6], TABLES[6:9])
SOLVED = bytes((0, 3, 6, 9, 12, 15, 18))
MOVE_ID = {
    b"U": 0, b"U2": 1, b"U'": 2,
    b"R": 3, b"R2": 4, b"R'": 5,
    b"F": 6, b"F2": 7, b"F'": 8,
}


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        tokens = fh.read().split()

    # Parse each scramble and merge neighbouring turns of one face
    # (U U -> U2, U U' -> nothing, and so on).  The merged length is an
    # upper bound on the answer, and the merged turns reach the same
    # state as the scramble as written.
    cases = []
    max_len = 0
    i = 1
    move_id = MOVE_ID
    for _ in range(int(tokens[0])):
        n = int(tokens[i])
        i += 1
        stack = []  # move ids, no two neighbours sharing a face
        for tok in tokens[i:i + n]:
            mid = move_id[tok]
            face, amt = divmod(mid, 3)
            if stack and stack[-1] // 3 == face:
                # Stored amounts are quarter turns minus one, on both sides.
                amt = (stack[-1] % 3 + amt + 2) % 4
                if amt:
                    stack[-1] = face * 3 + amt - 1
                else:
                    stack.pop()
            else:
                stack.append(mid)
        i += n
        cases.append(stack)
        if len(stack) > max_len:
            max_len = len(stack)

    # Distance table for every state within `depth` turns of solved,
    # by breadth-first search.  Four turns is enough: a scramble needs
    # at most 7 turns, so past the table only the cases 5, 6 and 7
    # remain, told apart by looking one and two turns ahead.  A batch
    # of short scrambles needs a shallower table.
    depth = max_len if max_len < 4 else 4
    table = {SOLVED: 0}
    frontier = [(SOLVED, -1)]
    for dist in range(1, depth + 1):
        new = []
        append = new.append
        for state, last_face in frontier:
            for face in range(3):
                if face == last_face:
                    continue
                for tbl in FACE_TABLES[face]:
                    nxt = state.translate(tbl)
                    if nxt not in table:
                        table[nxt] = dist
                        append((nxt, face))
        frontier = new

    answers = []
    cache = {}
    table_get = table.get
    tables = TABLES
    for stack in cases:
        length = len(stack)
        if length == 0:
            answers.append("0")
            continue
        state = SOLVED
        for mid in stack:
            state = state.translate(tables[mid])
        ans = cache.get(state)
        if ans is None:
            ans = table_get(state)
            if ans is None:
                if length == 5:
                    ans = 5
                else:
                    # Five turns exactly when some neighbour is in the
                    # table (its distance there can only be 4).
                    neighbours = []
                    for face in range(3):
                        for tbl in FACE_TABLES[face]:
                            nxt = state.translate(tbl)
                            if nxt in table:
                                ans = 5
                                break
                            neighbours.append((face, nxt))
                        if ans is not None:
                            break
                    if ans is None:
                        if length == 6:
                            ans = 6
                        else:
                            # Six exactly when some state two turns away
                            # (never the same face twice) is in the table;
                            # otherwise the scramble's own 7 turns are
                            # already optimal.
                            ans = 7
                            for face, nxt in neighbours:
                                for other in range(3):
                                    if other == face:
                                        continue
                                    for tbl in FACE_TABLES[other]:
                                        if nxt.translate(tbl) in table:
                                            ans = 6
                                            break
                                    if ans == 6:
                                        break
                                if ans == 6:
                                    break
            cache[state] = ans
        answers.append(str(ans))

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


main()
