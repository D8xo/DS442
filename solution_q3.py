# Step cost uses Cost Model A 2 per missionary moved, 1 per cannibal moved.
# This file runs A* with h1, h2, and h3

def read_input():
    file_obj = open("input.txt", "r")
    raw = file_obj.read()
    file_obj.close()

    raw = raw.strip()

    chunks = raw.split(",")

    ml = int(chunks[0].strip())
    cl = int(chunks[1].strip())
    mr = int(chunks[2].strip())
    cr = int(chunks[3].strip())

    boat = chunks[4].strip()

    state = (ml, cl, mr, cr, boat)
    return state

# if state is legal counts bounds, totals correct, missionaries never outnumbered
def is_valid(state):
    ml, cl, mr, cr, boat = state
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

# Generates successor states using the 5 boat moves.
# list of (next_state, dm, dc) so A* can compute step costs.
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

        # apply move depending on boat side then flip boat other side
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
            nxt.append((candidate, dm, dc))
        i = i + 1  

    return nxt

# Cost Model A 2 per missionary moved, 1 per cannibal moved
def step_cost_model_a(dm, dc):
    cost = 0
    cost = cost + (2 * dm)
    cost = cost + (1 * dc)
    return cost

# Goal everyone moved to the right side and boat is on the right
def goal_test(state):
    ok = False
    if state[0] == 0 and state[1] == 0 and state[2] == 3 and state[3] == 3 and state[4] == "R":
        ok = True
    return ok

# ceiling division helper
def ceil_div(a, b):
    q = a // b
    r = a % b

    if r != 0:
        q = q + 1
    return q

#H1 from the assignment: 2*M_left + 1*C_left
def h1(state):
    ml = state[0]
    cl = state[1]

    val = (2 * ml) + (1 * cl)
    return val

# H2 from the assignment: ceil(h1 / 3)
def h2(state):
    base = h1(state)
    val = ceil_div(base, 3)
    return val

# H3 starts from h2 and adds 1 when boat is on R but people remain on L
def h3(state):
    base = h2(state)
    extra = 0

    ml = state[0]
    cl = state[1]

    if state[4] == "R" and (ml + cl) > 0:
        extra = 1

    return base + extra

# Linear search for a state in a list, returns index or -1
def find_state_index(lst, target):
    i = 0
    idx = -1
    while i < len(lst) and idx == -1:
        if lst[i] == target:
            idx = i
        i = i + 1
    return idx

# Picks and removes the entry with the smallest f-cost slow
def pick_min_f(states, g_costs, f_costs):
    i = 0
    best_i = 0
    while i < len(f_costs):
        if f_costs[i] < f_costs[best_i]:
            best_i = i
        i = i + 1

    st = states.pop(best_i)
    g = g_costs.pop(best_i)
    f = f_costs.pop(best_i)

    return st, g, f

# A* using h1 f = g + h1.
def astar_h1(start):
    frontier_states = []
    frontier_g = []
    frontier_f = []

    best_states = []
    best_g = []

    parent_child = []
    parent_parent = []

    expansions = 0

    frontier_states.append(start)
    frontier_g.append(0)
    frontier_f.append(h1(start)) 

    best_states.append(start)
    best_g.append(0)

    found = False
    goal_state = None
    goal_cost = 0

    while len(frontier_states) > 0 and found == False:
        cur, cur_g, cur_f = pick_min_f(frontier_states, frontier_g, frontier_f)
        expansions = expansions + 1
        # expansions counts how many states we pop from the frontier and expand
        if goal_test(cur):
            found = True
            goal_state = cur
            goal_cost = cur_g
        else:
            kids = get_successors(cur)

            i = 0
            while i < len(kids):

                nxt = kids[i][0]
                dm = kids[i][1]
                dc = kids[i][2]

                step = step_cost_model_a(dm, dc)
                new_g = cur_g + step
                new_f = new_g + h1(nxt)

                b_i = find_state_index(best_states, nxt)

                if b_i == -1:
                    best_states.append(nxt)
                    best_g.append(new_g)

                    frontier_states.append(nxt)
                    frontier_g.append(new_g)
                    frontier_f.append(new_f)

                    parent_child.append(nxt)
                    parent_parent.append(cur)
                else:
                    if new_g < best_g[b_i]:
                        best_g[b_i] = new_g

                        frontier_states.append(nxt)
                        frontier_g.append(new_g)
                        frontier_f.append(new_f)

                        parent_child.append(nxt)
                        parent_parent.append(cur)

                i = i + 1

    path = []
    if found:
        node = goal_state
        path.append(node)

        done = False
        while done == False:
            if node == start:
                done = True
            else:
                p = None
                j = 0
                got_one = False

                while j < len(parent_child) and got_one == False:
                    if parent_child[j] == node:
                        p = parent_parent[j]
                        got_one = True
                    j = j + 1

                if got_one:
                    path.append(p)
                    node = p
                else:
                    done = True

        path.reverse()

    return path, goal_cost, expansions

# A* using h2 priority is f = g + h2.
def astar_h2(start):
    frontier_states = []
    frontier_g = []
    frontier_f = []

    best_states = []
    best_g = []

    parent_child = []
    parent_parent = []

    expansions = 0

    frontier_states.append(start)
    frontier_g.append(0)
    frontier_f.append(h2(start))

    best_states.append(start)
    best_g.append(0)

    found = False
    goal_state = None
    goal_cost = 0

    while len(frontier_states) > 0 and found == False:
        cur, cur_g, cur_f = pick_min_f(frontier_states, frontier_g, frontier_f)
        expansions = expansions + 1

        if goal_test(cur):
            found = True
            goal_state = cur
            goal_cost = cur_g
        else:
            kids = get_successors(cur)

            i = 0
            while i < len(kids):
                nxt = kids[i][0]
                dm = kids[i][1]
                dc = kids[i][2]

                step = step_cost_model_a(dm, dc)
                new_g = cur_g + step
                new_f = new_g + h2(nxt)

                b_i = find_state_index(best_states, nxt)

                if b_i == -1:
                    best_states.append(nxt)
                    best_g.append(new_g)

                    frontier_states.append(nxt)
                    frontier_g.append(new_g)
                    frontier_f.append(new_f)

                    parent_child.append(nxt)
                    parent_parent.append(cur)
                else:
                    if new_g < best_g[b_i]:
                        best_g[b_i] = new_g

                        frontier_states.append(nxt)
                        frontier_g.append(new_g)
                        frontier_f.append(new_f)

                        parent_child.append(nxt)
                        parent_parent.append(cur)

                i = i + 1

    path = []
    if found:
        node = goal_state
        path.append(node)

        done = False
        while done == False:
            if node == start:
                done = True
            else:
                p = None
                j = 0
                got_one = False

                while j < len(parent_child) and got_one == False:
                    if parent_child[j] == node:
                        p = parent_parent[j]
                        got_one = True
                    j = j + 1

                if got_one:
                    path.append(p)
                    node = p
                else:
                    done = True

        path.reverse()

    return path, goal_cost, expansions

# A* using h3: priority is f = g + h3.
def astar_h3(start):
    frontier_states = []
    frontier_g = []
    frontier_f = []

    best_states = []
    best_g = []

    parent_child = []
    parent_parent = []

    expansions = 0

    frontier_states.append(start)
    frontier_g.append(0)
    frontier_f.append(h3(start))

    best_states.append(start)
    best_g.append(0)

    found = False
    goal_state = None
    goal_cost = 0

    while len(frontier_states) > 0 and found == False:
        cur, cur_g, cur_f = pick_min_f(frontier_states, frontier_g, frontier_f)
        expansions = expansions + 1

        if goal_test(cur):
            found = True
            goal_state = cur
            goal_cost = cur_g
        else:
            kids = get_successors(cur)

            i = 0
            while i < len(kids):

                nxt = kids[i][0]
                dm = kids[i][1]
                dc = kids[i][2]

                step = step_cost_model_a(dm, dc)
                new_g = cur_g + step
                new_f = new_g + h3(nxt)

                b_i = find_state_index(best_states, nxt)

                if b_i == -1:
                    best_states.append(nxt)
                    best_g.append(new_g)

                    frontier_states.append(nxt)
                    frontier_g.append(new_g)
                    frontier_f.append(new_f)

                    parent_child.append(nxt)
                    parent_parent.append(cur)
                else:
                    if new_g < best_g[b_i]:
                        best_g[b_i] = new_g

                        frontier_states.append(nxt)
                        frontier_g.append(new_g)
                        frontier_f.append(new_f)

                        parent_child.append(nxt)
                        parent_parent.append(cur)

                i = i + 1

    path = []
    if found:
        node = goal_state
        path.append(node)

        done = False
        while done == False:
            if node == start:
                done = True
            else:
                p = None
                j = 0
                got_one = False

                while j < len(parent_child) and got_one == False:
                    if parent_child[j] == node:
                        p = parent_parent[j]
                        got_one = True
                    j = j + 1

                if got_one:
                    path.append(p)
                    node = p
                else:
                    done = True

        path.reverse()

    return path, goal_cost, expansions

s = read_input()

path, cost, expansions = astar_h1(s)
print("The solution of Q3.1 (Heuristic 1) is:")
print("Solution Path:", path)
print("Total cost =", cost)
print("Number of node expansions =", expansions)

path, cost, expansions = astar_h2(s)
print("The solution of Q3.1 (Heuristic 2) is:")
print("Solution Path:", path)
print("Total cost =", cost)
print("Number of node expansions =", expansions)

path, cost, expansions = astar_h3(s)
print("The solution of Q3.1 (Heuristic 3) is:")
print("Solution Path:", path)
print("Total cost =", cost)
print("Number of node expansions =", expansions)