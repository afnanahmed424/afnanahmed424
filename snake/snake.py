import json, os, urllib.request
from PIL import Image, ImageDraw

USER = "afnanahmed424"
COLORS = ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]
SNAKE = "#f59e0b"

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
    return [[lvl[d["contributionLevel"]] for d in w["contributionDays"]] for w in weeks]

def sample_grid():
    import random
    random.seed(7)
    return [[random.choice([0,0,0,1,2,3]) if x > 38 else random.choice([0,0,0,0,1]) for y in range(7)] for x in range(53)]

def main():
    grid = fetch_grid() or sample_grid()
    W = len(grid); H = 7
    cell, gap, pad = 12, 3, 10
    iw, ih = pad*2 + W*(cell+gap), pad*2 + H*(cell+gap)
    path = []
    for x in range(W):
        ys = range(H) if x % 2 == 0 else range(H-1, -1, -1)
        for y in ys:
            path.append((x, y))
    eaten = set()
    snake = []
    length = 4
    frames = []
    for i, pos in enumerate(path):
        snake.append(pos)
        if grid[pos[0]][pos[1]] > 0 and pos not in eaten:
            eaten.add(pos); length += 1
        while len(snake) > length:
            snake.pop(0)
        if i % 2 == 0 or i == len(path)-1:
            im = Image.new("RGB", (iw, ih), "white"); d = ImageDraw.Draw(im)
            for x in range(W):
                for y in range(H):
                    c = "#ebedf0" if (x, y) in eaten else COLORS[grid[x][y]]
                    px, py = pad + x*(cell+gap), pad + y*(cell+gap)
                    d.rounded_rectangle((px, py, px+cell, py+cell), 3, fill=c)
            for j, (x, y) in enumerate(snake):
                px, py = pad + x*(cell+gap), pad + y*(cell+gap)
                d.rounded_rectangle((px, py, px+cell, py+cell), 3, fill=SNAKE if j == len(snake)-1 else "#fbbf24")
            frames.append(im)
    out = os.environ.get("OUT", "snake.gif")
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=70, loop=0)
    print("frames", len(frames), "final length", length)

if __name__ == "__main__":
    main()
