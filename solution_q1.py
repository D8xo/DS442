# ML=M_left, CL=CL_left, MR=MR_right, CR=CR_right, Boat="L" or "R"
def read_input():
    file_obj = open("input.txt", "r")
    raw = file_obj.read()
    file_obj.close()
    
    raw = raw.strip()

    chunks = raw.split(",")

    # whitespace and convert to int keep boat as string
    ml = int(chunks[0].strip())
    cl = int(chunks[1].strip())
    mr = int(chunks[2].strip())
    cr = int(chunks[3].strip())

    boat = chunks[4].strip()

    state = (ml, cl, mr, cr, boat)
    return state

# state is valid or not counts in range, totals add up, no side has C > M when M > 0
def is_valid(state):
    ml, cl, mr, cr, boat = state
    # unpack the 5 into variables
    ok = True

    if ml < 0 or cl < 0 or mr < 0 or cr < 0:
        ok = False
    elif ml > 3 or cl > 3 or mr > 3 or cr > 3:
        ok = False
    elif (ml + mr) != 3 or (cl + cr) != 3:
        ok = False
    elif (ml > 0 and cl > ml) or (mr > 0 and cr > mr):
        ok = False
    elif boat != "L" and boat != "R":
        ok = False

    return ok

# valid next states from the current state by trying each allowed boat move
# Returns a list of next state tuples
def get_successors(state):
    ml, cl, mr, cr, boat = state

    moves_m = [1, 2, 0, 0, 1]
    moves_c = [0, 0, 1, 2, 1]

    nxt = []
    i = 0

    while i < len(moves_m):
        dm = moves_m[i]
        dc = moves_c[i]

        new_ml = ml
        new_cl = cl
        new_mr = mr
        new_cr = cr
        new_boat = boat

        # apply the move depending on which side the boat is on
        if boat == "L":
            new_ml = ml - dm
            new_cl = cl - dc
            new_mr = mr + dm
            new_cr = cr + dc
            new_boat = "R"
        else:
            new_ml = ml + dm
            new_cl = cl + dc
            new_mr = mr - dm
            new_cr = cr - dc
            new_boat = "L"

        candidate = (new_ml, new_cl, new_mr, new_cr, new_boat)

        if is_valid(candidate):
            nxt.append(candidate)

        i = i + 1  

    return nxt

# Compares two states for equality other then tuple True if same, False if different
def same_state(a, b):
    same = True
    if a[0] != b[0] or a[1] != b[1] or a[2] != b[2] or a[3] != b[3] or a[4] != b[4]:
        same = False
    return same

# Returns True if item is already inside lst
def in_list(lst, item):
    i = 0
    found = False
    while i < len(lst):
        if same_state(lst[i], item):
            found = True
        i = i + 1
    return found

#Goal people on the right side and the boat is on the right.
def goal_test(state):
    ok = False
    if state[0] == 0 and state[1] == 0 and state[2] == 3 and state[3] == 3 and state[4] == "R":
        ok = True
    return ok

def bfs(start):
    queue = []
    idx = 0

    visited = []

    child_list = []
    parent_list = []

    queue.append(start)
    visited.append(start)

    expansions = 0
    debug_flag = 0

    found = False
    goal_state = None

    # queue is implemented with a list and an index pointer
    while idx < len(queue) and found == False:
        cur = queue[idx]
        idx = idx + 1
        # expansions counts how many states we remove from the queue and expand.
        expansions = expansions + 1

        if goal_test(cur):
            found = True
            goal_state = cur
        else:
            kids = get_successors(cur)

            i = 0
            while i < len(kids):
                debug_flag = debug_flag + 1
                nxt = kids[i]

                if in_list(visited, nxt) == False:
                    visited.append(nxt)
                    queue.append(nxt)

                    child_list.append(nxt)
                    parent_list.append(cur)

                i = i + 1

    path = []
    if found:
        node = goal_state
        path.append(node)

        done = False
        while done == False:
            if same_state(node, start):
                done = True
            else:
                j = 0
                parent = None
                got_one = False

                while j < len(child_list) and got_one == False:
                    if same_state(child_list[j], node):
                        parent = parent_list[j]
                        got_one = True
                    j = j + 1

                if got_one:
                    path.append(parent)
                    node = parent
                else:
                    done = True

        path.reverse()

    cost = 0
    if len(path) > 0:
        cost = len(path) - 1

    return path, cost, expansions

# stack list with pop to go deep first.
def dfs(start):
    stack = []
    visited = []

    child_list = []
    parent_list = []

    stack.append(start)

    expansions = 0
    debug_flag = 0

    found = False
    goal_state = None

    while len(stack) > 0 and found == False:
        cur = stack.pop()
        expansions = expansions + 1

        if in_list(visited, cur) == False:
            visited.append(cur)

            if goal_test(cur):
                found = True
                goal_state = cur
            else:
                kids = get_successors(cur)

                i = len(kids) - 1
                while i >= 0:
                    debug_flag = debug_flag + 1
                    nxt = kids[i]

                    if in_list(visited, nxt) == False:
                        stack.append(nxt)

                        child_list.append(nxt)
                        parent_list.append(cur)

                    i = i - 1

    path = []
    if found:
        node = goal_state
        path.append(node)

        done = False
        while done == False:
            if same_state(node, start):
                done = True
            else:
                j = 0
                parent = None
                got_one = False

                while j < len(child_list) and got_one == False:
                    if same_state(child_list[j], node):
                        parent = parent_list[j]
                        got_one = True
                    j = j + 1

                if got_one:
                    path.append(parent)
                    node = parent
                else:
                    done = True

        path.reverse()

    cost = 0
    if len(path) > 0:
        cost = len(path) - 1

    return path, cost, expansions

s = read_input()

path, cost, expansions = dfs(s)
print("The solution of Q1.1.a (DFS) is:")
print("Solution Path:", path)
print("Total cost =", cost)
print("Number of node expansions =", expansions)

path, cost, expansions = bfs(s)
print("The solution of Q1.1.b (BFS) is:")
print("Solution Path:", path)
print("Total cost =", cost)
print("Number of node expansions =", expansions)