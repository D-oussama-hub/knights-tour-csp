import tkinter as tk

from knight import TAILLE

CELL = 70
MARGIN = 30
DELAY = 30
MAX_TICKS = 1500


def center(x, y):
    return MARGIN + x * CELL + CELL // 2, MARGIN + y * CELL + CELL // 2


def show_solution(path, events, algo_name, stats, duree):
    root = tk.Tk()
    root.title(f"Knight's Tour - {algo_name}")

    size = TAILLE * CELL + 2 * MARGIN
    canvas = tk.Canvas(root, width=size, height=size,
                       bg="#eeeed2", highlightthickness=0)
    canvas.pack()

    info = tk.Label(root, font=("Arial", 11), text="")
    info.pack(pady=4)

    for i in range(TAILLE):
        c = MARGIN + i * CELL + CELL // 2
        for pos in (MARGIN // 2, MARGIN + TAILLE * CELL + MARGIN // 2):
            canvas.create_text(c, pos, text=str(i + 1), fill="#769656")
            canvas.create_text(pos, c, text=str(i + 1), fill="#769656")

    for y in range(TAILLE):
        for x in range(TAILLE):
            color = "#eeeed2" if (x + y) % 2 == 0 else "#769656"
            canvas.create_rectangle(MARGIN + x * CELL, MARGIN + y * CELL,
                                    MARGIN + (x + 1) * CELL,
                                    MARGIN + (y + 1) * CELL,
                                    fill=color, outline=color)

    start = (0, 0)
    sx, sy = center(*start)
    positions = [start]
    labels = [canvas.create_text(sx, sy, text="1", font=("Arial", 16))]
    knight_id = canvas.create_text(sx, sy, text="♞", font=("Arial", 36), fill="black")

    batch = max(1, len(events) // MAX_TICKS)

    def apply(event):
        kind, move = event
        if kind == "add":
            positions.append(move)
            cx, cy = center(*move)
            labels.append(canvas.create_text(cx, cy, text=str(len(positions)),
                                             font=("Arial", 16)))
        else:
            positions.pop()
            canvas.delete(labels.pop())
        cx, cy = center(*positions[-1])
        canvas.coords(knight_id, cx, cy)
        canvas.tag_raise(knight_id)

    def update_info(i):
        info.config(text=f"{algo_name} | cases : {len(positions)}/{TAILLE * TAILLE} | "
                         f"retours : {stats['retours']} | temps : {duree:.3f} s")

    def step(i):
        for event in events[i:i + batch]:
            apply(event)
        update_info(i + batch)
        if i + batch < len(events):
            root.after(DELAY, step, i + batch)

    if events:
        step(0)
    root.mainloop()