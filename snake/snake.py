import json, os, random, urllib.request
from PIL import Image, ImageDraw

USER = "afnanahmed424"
COLORS = ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]

def fetch_grid():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    q = {"query": "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{contributionLevel}}}}}}", "variables": {"u": USER}}
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps(q).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req))
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    lvl = {"NONE":0,"FIRST_QUARTILE":1,"SECOND_QUARTILE":2,"THIRD_QUARTILE":3,"FOURTH_QUARTILE":4}
    return [([lvl[d["contributionLevel"]] for d in w["contributionDays"]] + [0]*7)[:7] for w in weeks]

def sample_grid():
    random.seed(7)
    return [[random.choice([0,0,0,1,2,3]) if x > 38 else random.choice([0,0,0,0,1]) for y in range(7)] for x in range(53)]

def main():
    random.seed(3)
    grid = fetch_grid() or sample_grid()
    W = len(grid); H = 7
    cell, gap, pad = 12, 3, 10
    iw, ih = pad*2 + W*(cell+gap), pad*2 + H*(cell+gap)
    greens = {(x, y) for x in range(W) for y in range(H) if grid[x][y] > 0}
    eaten = set()
    snake = [(0, 3)]
    length = 4
    frames = []
    steps = 0
    while len(eaten) < len(greens) and steps < 6000:
        steps += 1
        x, y = snake[-1]
        opts = [(x+dx, y+dy) for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))
                if 0 <= x+dx < W and 0 <= y+dy < H and (x+dx, y+dy) not in snake[1:-1]]
        if not opts:
            opts = [(x+dx, y+dy) for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))
                    if 0 <= x+dx < W and 0 <= y+dy < H]
        food = [o for o in opts if o in greens and o not in eaten]
        if food and random.random() < 0.8:
            nxt = random.choice(food)
        elif random.random() < 0.55:
            nxt = random.choice(opts)
        else:
            rest = [g for g in greens if g not in eaten]
            def dist(o):
                return min(abs(o[0]-g[0]) + abs(o[1]-g[1]) for g in rest)
            opts.sort(key=dist)
            nxt = random.choice(opts[:2])
        snake.append(nxt)
        if nxt in greens and nxt not in eaten:
            eaten.add(nxt); length += 1
        while len(snake) > length:
            snake.pop(0)
        im = Image.new("RGB", (iw, ih), "white"); d = ImageDraw.Draw(im)
        for gx in range(W):
            for gy in range(H):
                c = "#ebedf0" if (gx, gy) in eaten else COLORS[grid[gx][gy]]
                px, py = pad + gx*(cell+gap), pad + gy*(cell+gap)
                d.rounded_rectangle((px, py, px+cell, py+cell), 3, fill=c)
        for j, (sx, sy) in enumerate(snake):
            px, py = pad + sx*(cell+gap), pad + sy*(cell+gap)
            d.rounded_rectangle((px, py, px+cell, py+cell), 3, fill="#f59e0b" if j == len(snake)-1 else "#fbbf24")
        frames.append(im)
    out = os.environ.get("OUT", "snake.gif")
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=110, loop=0)
    print("frames", len(frames), "eaten", len(eaten), "of", len(greens))

if __name__ == "__main__":
    main()
