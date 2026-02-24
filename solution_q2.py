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

# Goal everyone moved to the right side
def goal_test(state):
    ok = False
    if state[0] == 0 and state[1] == 0 and state[2] == 3 and state[3] == 3 and state[4] == "R":
        ok = True
    return ok

# Cost Model A 2 per missionary moved, 1 per cannibal moved
def step_cost_model_a(dm, dc):
    cost = 0
    cost = cost + (2 * dm)
    cost = cost + (1 * dc)
    return cost

# Cost Model B L to R costs 2, R to L costs 1
def step_cost_model_b(boat_before):
    cost = 0
    if boat_before == "L":
        cost = 2
    else:
        cost = 1
    return cost

# Linear search for a state in a list, returns index or -1
def find_state_index(lst, target):
    i = 0
    idx = -1
    while i < len(lst) and idx == -1:
        if lst[i] == target:
            idx = i
        i = i + 1
    return idx

# Finds and removes the entry with the smallest cost slow
def pick_min_pair(states, costs):
    i = 0
    best_i = 0
    while i < len(costs):
        if costs[i] < costs[best_i]:
            best_i = i
        i = i + 1
    st = states.pop(best_i)
    co = costs.pop(best_i)
    return st, co

# frontier_states/frontier_costs store list
# best_states/best_costs store best known g-cost for each visited state
# expansions counts how many states we pop and expand.
def ucs(start, mode):
    frontier_states = []
    frontier_costs = []

    best_states = []
    best_costs = []

    parent_child = []
    parent_parent = []

    expansions = 0

    frontier_states.append(start)
    frontier_costs.append(0)

    best_states.append(start)
    best_costs.append(0)

    found = False
    goal_state = None
    goal_cost = 0

    while len(frontier_states) > 0 and found == False:
        cur, cur_cost = pick_min_pair(frontier_states, frontier_costs)
        expansions = expansions + 1

        if goal_test(cur):
            found = True
            goal_state = cur
            goal_cost = cur_cost
        else:
            kids = get_successors(cur)

            i = 0
            while i < len(kids):

                nxt = kids[i][0]
                dm = kids[i][1]
                dc = kids[i][2]

                step = 0
                if mode == "A":
                    step = step_cost_model_a(dm, dc)
                else:
                    step = step_cost_model_b(cur[4])

                new_cost = cur_cost + step

                b_i = find_state_index(best_states, nxt)

                if b_i == -1:
                    best_states.append(nxt)
                    best_costs.append(new_cost)

                    frontier_states.append(nxt)
                    frontier_costs.append(new_cost)

                    parent_child.append(nxt)
                    parent_parent.append(cur)
                else:
                    if new_cost < best_costs[b_i]:
                        best_costs[b_i] = new_cost

                        frontier_states.append(nxt)
                        frontier_costs.append(new_cost)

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

path, cost, expansions = ucs(s, "A")
print("The solution of Q2.1 (UCS, cost model A) is:")
print("Solution Path:", path)
print("Total cost =", cost)
print("Number of node expansions =", expansions)

path, cost, expansions = ucs(s, "B")
print("The solution of Q2.1 (UCS, cost model B) is:")
print("Solution Path:", path)
print("Total cost =", cost)
print("Number of node expansions =", expansions)