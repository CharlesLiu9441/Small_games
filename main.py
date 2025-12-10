import tkinter
from tkinter import ttk, font
from tkinter import messagebox
import random
import math
import threading


def thread_it(func, *args, **kwargs):
    thread = threading.Thread(target=func, args=args, kwargs=kwargs)
    thread.daemon = True
    thread.start()


class Maze:
    def __init__(self):
        self.dxy = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        self.frame = ttk.Frame()
        self.maze_mp: list = []
        self.canvas_frame = tkinter.ttk.Frame(self.frame)
        self.m_canvas = tkinter.Canvas(
            self.canvas_frame
        )
        self.m_canvas.focus_set()
        self.plx = 1
        self.ply = 1
        self.setting_frame = tkinter.ttk.Frame(self.frame)
        self.setting_frame.pack(fill=tkinter.Y, side=tkinter.LEFT)
        self.msize_label = tkinter.ttk.Label(self.setting_frame, text="迷宫大小(2~64):", font=("Times", 10))
        self.msize_label.grid(row=0, column=0)
        self.msize_var = tkinter.IntVar()
        self.msize_var.set(10)
        self.msize_input = tkinter.Entry(
            self.setting_frame,
            validate="key",
            validatecommand=(
                self.setting_frame.register(self.input_num),
                "%P"
            ),
            textvariable=self.msize_var,
            width=7,
            font = ("Times", 10)
        )
        self.msize_input.grid(row=0, column=1)
        self.mseed_label = tkinter.ttk.Label(self.setting_frame, text="迷宫生成种子(留空随机):", font=("Times", 10))
        self.mseed_label.grid(row=1, column=0)
        self.mseed_var = tkinter.StringVar()
        self.mseed_input = tkinter.Entry(
            self.setting_frame,
            validate="key",
            validatecommand=(
                self.setting_frame.register(self.input_num2),
                "%P"
            ),
            textvariable=self.mseed_var,
            width=7, font=(None, 10)
        )
        self.mseed_input.grid(row=1, column=1)
        self.rm_button = tkinter.Button(self.setting_frame,
                                        text="生成",
                                        command=lambda: self.remaze(
                                            self.msize_var.get(),
                                            self.get_seed(self.mseed_var.get())
                                        ), font=("Times", 10)
                                        )
        self.rm_button.grid(row=2, column=0)
        self.canvas_frame.pack(fill=tkinter.Y, side=tkinter.RIGHT)
        self.m_size = 10
        self.minsize = max(2, int(255 / (self.m_size + 1)))
        self.m_canvas.config(
            width=(self.m_size * 2 + 1) * self.minsize,
            height=(self.m_size * 2 + 1) * self.minsize
        )
        self.m_canvas.configure(bg="lightcyan")
        self.maze_mp = self.random_mase(self.m_size, random.randint(-2147483648, 2147483648))
        self.m_canvas.pack()
        for i in range(len(self.maze_mp)):
            sj = 0
            for j in range(len(self.maze_mp[i])):
                if not self.maze_mp[i][j]:
                    if j > sj:
                        self.m_canvas.create_rectangle(
                            i * self.minsize + 2,
                            sj * self.minsize + 2,
                            i * self.minsize + self.minsize + 1,
                            (j - 1) * self.minsize + self.minsize + 1,
                            fill="darkcyan",
                            outline="darkcyan"
                        )
                    sj = j + 1
            self.m_canvas.create_rectangle(
                i * self.minsize + 2,
                sj * self.minsize + 2,
                i * self.minsize + self.minsize + 1,
                (len(self.maze_mp[i]) - 1) * self.minsize + self.minsize + 1,
                fill="darkcyan",
                outline="darkcyan"
            )
        self.m_canvas.create_rectangle(
            self.minsize + 2,
            self.minsize + 2,
            self.minsize * 2 + 1,
            self.minsize * 2 + 1,
            fill="red",
            outline="red"
        )
        self.m_canvas.create_rectangle(
            2 * self.m_size * self.minsize - self.minsize + 2,
            2 * self.m_size * self.minsize - self.minsize + 2,
            2 * self.m_size * self.minsize + 1,
            2 * self.m_size * self.minsize + 1,
            fill="lightgreen",
            outline="lightgreen"
        )
        self.m_canvas.bind("<Enter>", self.mfocus, add='+')
        self.m_canvas.bind("<Map>", self.mfocus, add='+')
        self.m_canvas.bind("<Visibility>", self.mfocus, add='+')
        self.m_canvas.bind("<KeyPress-w>", self.move_up, add='+')
        self.m_canvas.bind("<KeyPress-s>", self.move_down, add='+')
        self.m_canvas.bind("<KeyPress-a>", self.move_left, add='+')
        self.m_canvas.bind("<KeyPress-d>", self.move_right, add='+')

    def __str__(self):
        return "迷宫"

    @staticmethod
    def is_space(pos: tuple, msize: int):
        if (1 > pos[0] or pos[0] > (2 * msize) or 1 != pos[0] % 2) \
                or (1 > pos[1] or pos[1] > (msize * 2) or 1 != pos[1] % 2):
            return False
        return True

    @staticmethod
    def get_sides(pos: tuple):
        if pos[0] % 2 == 1:
            return [(pos[0], pos[1] + 1), (pos[0], pos[1] - 1)]
        else:
            return [(pos[0] + 1, pos[1]), (pos[0] - 1, pos[1])]

    def random_mase(self, size: int, seed: int):
        random.seed(seed)
        maze_map = []
        vis = []
        for i in range(2 * size + 1):
            tpmp = []
            tpvis = []
            for j in range(2 * size + 1):
                npos = 1
                tpvis += [False]
                if i % 2 and j % 2:
                    npos = 0
                tpmp += [npos]
            maze_map += [tpmp]
            vis += [tpvis]
        vis[1][1] = True
        walls = [(1, 2), (2, 1)]
        while len(walls):
            wallid = random.randint(0, len(walls) - 1)
            wall = walls[wallid]
            walls.pop(wallid)
            w1, w2 = self.get_sides(wall)
            if (not self.is_space(w1, size)) or (not self.is_space(w2, size)):
                continue
            if (vis[w1[0]][w1[1]] or vis[w2[0]][w2[1]]) \
                    and not (vis[w1[0]][w1[1]] and vis[w2[0]][w2[1]]):
                maze_map[wall[0]][wall[1]] = 0
                if vis[w1[0]][w1[1]]:
                    vis[w2[0]][w2[1]] = True
                    for dr in self.dxy:
                        walls.append((w2[0] + dr[0], w2[1] + dr[1]))
                elif vis[w2[0]][w2[1]]:
                    vis[w1[0]][w1[1]] = True
                    for dr in self.dxy:
                        walls.append((w1[0] + dr[0], w1[1] + dr[1]))

        return maze_map

    @staticmethod
    def input_num(s: str) -> bool:
        if s == "":
            return True
        if s.isdigit():
            it = int(s)
            if 1 > it or it > 64:
                messagebox.showerror("", "请输入2~64的整数")
            return 1 <= it <= 64
        else:
            messagebox.showerror("", "请输入整数")
            return False

    @staticmethod
    def input_num2(s: str) -> bool:
        if s == "":
            return True
        if not s.isdigit():
            messagebox.showerror("", "请输入整数")
            return False
        it = int(s)
        return -2147483648 <= it <= 2147483647

    def mfocus(self, event):
        self.m_canvas.focus_set()

    def move_up(self, event):
        self.move(0)

    def move_down(self, event):
        self.move(1)

    def move_left(self, event):
        self.move(2)

    def move_right(self, event):
        self.move(3)

    def move(self, tp):
        self.m_canvas.focus_set()
        dx, dy = self.dxy[tp]
        if self.maze_mp[self.plx + dx][self.ply + dy] == 1:
            return False
        elif self.maze_mp[self.plx + dx][self.ply + dy] == 2:
            pass  # ask math question
        elif self.maze_mp[self.plx + dx][self.ply + dy] == 0:
            self.m_canvas.create_rectangle(
                self.minsize * self.plx + 2,
                self.minsize * self.ply + 2,
                self.minsize + self.minsize * self.plx + 1,
                self.minsize + self.minsize * self.ply + 1,
                fill="lightcyan",
                outline="lightcyan"
            )
            self.plx = self.plx + dx
            self.ply = self.ply + dy
            self.m_canvas.create_rectangle(
                self.minsize * self.plx + 2,
                self.minsize * self.ply + 2,
                self.minsize + self.minsize * self.plx + 1,
                self.minsize + self.minsize * self.ply + 1,
                fill="red",
                outline="red"
            )
            if self.plx == self.m_size * 2 - 1 and self.ply == self.m_size * 2 - 1:
                messagebox.showinfo("", "你赢了！")
                self.remaze(self.m_size, random.randint(-2147483648, 2147483648))

    def remaze(self, m_size: int, seed: int):
        self.m_canvas.destroy()
        self.m_canvas = tkinter.Canvas(
            self.canvas_frame
        )
        self.m_canvas.pack()
        self.m_canvas.configure(bg="lightcyan")
        self.m_canvas.bind("<Enter>", self.mfocus, add='+')
        self.m_canvas.bind("<Map>", self.mfocus, add='+')
        self.m_canvas.bind("<Visibility>", self.mfocus, add='+')
        self.m_canvas.bind("<KeyPress-w>", self.move_up, add='+')
        self.m_canvas.bind("<KeyPress-s>", self.move_down, add='+')
        self.m_canvas.bind("<KeyPress-a>", self.move_left, add='+')
        self.m_canvas.bind("<KeyPress-d>", self.move_right, add='+')
        self.m_canvas.focus_set()
        self.rm_button['state'] = tkinter.DISABLED
        if m_size > 64:
            m_size = 64
            self.msize_var.set(64)
        if m_size < 2:
            m_size = 2
            self.msize_var.set(2)
        self.minsize = max(2,(255 / (m_size + 1)))#  int
        self.plx, self.ply = 1, 1
        self.maze_mp = []
        self.maze_mp = self.random_mase(m_size, seed)
        self.m_canvas.config(
            width=(m_size * 2 + 1) * self.minsize,
            height=(m_size * 2 + 1) * self.minsize
        )
        self.m_canvas.create_rectangle(
            0,
            0,
            (m_size * 2 + 1) * self.minsize,
            (m_size * 2 + 1) * self.minsize,
            fill="lightcyan",
            outline="lightcyan"
        )
        for i in range(len(self.maze_mp)):
            sj = 0
            for j in range(len(self.maze_mp[i])):
                if not self.maze_mp[i][j]:
                    if j > sj:
                        self.m_canvas.create_rectangle(
                            i * self.minsize + 2,
                            sj * self.minsize + 2,
                            i * self.minsize + self.minsize + 1,
                            (j - 1) * self.minsize + self.minsize + 1,
                            fill="darkcyan",
                            outline="darkcyan"
                        )
                    sj = j + 1
            self.m_canvas.create_rectangle(
                i * self.minsize + 2,
                sj * self.minsize + 2,
                i * self.minsize + self.minsize + 1,
                (len(self.maze_mp[i]) - 1) * self.minsize + self.minsize + 1,
                fill="darkcyan",
                outline="darkcyan"
            )
        self.m_canvas.create_rectangle(
            self.minsize + 2,
            self.minsize + 2,
            self.minsize * 2 + 1,
            self.minsize * 2 + 1,
            fill="red",
            outline="red")
        self.m_canvas.create_rectangle(
            2 * m_size * self.minsize - self.minsize + 2,
            2 * m_size * self.minsize - self.minsize + 2,
            2 * m_size * self.minsize + 1,
            2 * m_size * self.minsize + 1,
            fill="lightgreen",
            outline="lightgreen"
        )
        self.m_size = m_size
        self.rm_button['state'] = tkinter.NORMAL

    @staticmethod
    def get_seed(iseed: str):
        if not iseed.isdigit():
            return random.randint(-2147483648, 2147483648)
        return int(iseed)


class Snake:
    def __init__(self):
        self.frame = ttk.Frame()
        self.scoref = tkinter.Frame(self.frame)
        self.scoref.pack(fill=tkinter.Y, side=tkinter.LEFT)
        self.scoret = tkinter.Label(self.scoref, text="分数:", font=("Times", 25))
        self.scoret.grid(column=0, row=0)
        self.score = tkinter.IntVar()
        self.lstd: int = -1
        self.scorev = tkinter.Label(self.scoref, text="0", textvariable=self.score, font=("Times", 25))
        self.score.set(0)
        self.scorev.grid(column=1, row=0)
        self.canvas = tkinter.Canvas(self.frame)
        self.pausetext = tkinter.StringVar()
        self.is_pause = tkinter.Label(self.frame,textvariable=self.pausetext, font=("Times", 36))
        self.is_pause.pack()
        self.pausetext.set("")
        self.snake: list = []
        self.size = 18
        self.used: list = [[0 for i in range(self.size)] for i in range(self.size)]
        self.recs = [
            [self.canvas.create_rectangle(y * 30, x * 30, y * 30 + 29, x * 30 + 29) for x in range(self.size)
             ] for y in range(self.size)
        ]
        self.canvas.pack(fill=tkinter.Y, side=tkinter.RIGHT)
        self.food: tuple = (-1, -1)
        self.snake_direction: int = 4
        self.direction_list: list = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        self.set()
        self.move()
        self.canvas.bind("<Enter>", self.mfocus, add='+')
        self.canvas.bind("<Map>", self.mfocus, add='+')
        self.canvas.bind("<Visibility>", self.mfocus, add='+')
        self.canvas.bind("<KeyPress-w>", self.move_up, add='+')
        self.canvas.bind("<KeyPress-s>", self.move_down, add='+')
        self.canvas.bind("<KeyPress-a>", self.move_left, add='+')
        self.canvas.bind("<KeyPress-d>", self.move_right, add='+')
        self.canvas.bind("<space>", self.change_pau, add='+')
        self.canvas.bind("<Escape>", self.change_pau, add='+')
        self.canvas.bind("<FocusOut>", self.pause, add='+')

    def change_pau(self, event):
        if self.snake_direction != 4:
            self.lstd = self.snake_direction
            self.snake_direction = 4
            self.pausetext.set("已暂停")
        else:
            self.snake_direction = self.lstd
            self.lstd = self.snake_direction
            self.pausetext.set("")

    def pause(self, event):
        if self.snake_direction != 4:
            self.lstd = self.snake_direction
            self.snake_direction = 4
            self.pausetext.set("已暂停")

    def dispause(self, event):
        if self.snake_direction == 4:
            self.snake_direction = self.lstd
            self.lstd = self.snake_direction
            self.pausetext.set("")

    def move_up(self, event):
        if self.lstd != 2 and self.snake_direction != 2:
            self.snake_direction = 0
            self.lstd = self.snake_direction
            self.pausetext.set("")

    def move_right(self, event):
        if self.lstd != 3 and self.snake_direction != 3:
            self.snake_direction = 1
            self.lstd = self.snake_direction
            self.pausetext.set("")

    def move_down(self, event):
        if self.lstd != 0 and self.snake_direction != 0:
            self.snake_direction = 2
            self.lstd = self.snake_direction
            self.pausetext.set("")

    def move_left(self, event):
        if self.lstd != 1 and self.snake_direction != 1:
            self.snake_direction = 3
            self.lstd = self.snake_direction
            self.pausetext.set("")

    def mfocus(self, event):
        self.canvas.focus_set()

    def __str__(self):
        return "贪吃蛇"

    def rand_food(self):
        empty = []
        for i in range(5, self.size - 5):
            for j in range(5, self.size - 5):
                if self.used[i][j]:
                    continue
                else:
                    empty += [(i, j)]
        if len(empty) == 0:
            messagebox.showinfo("", "你赢了")
            self.set()
        else:
            food = random.choice(empty)
            self.canvas.itemconfig(
                self.recs[food[0]][food[1]],
                fill="lightgreen",
                outline="lightgreen"
            )
            self.food = food

    def set(self):
        self.score.set(0)
        self.used = [[0 for i in range(self.size)] for i in range(self.size)]
        self.snake = [(1, 1), (1, 1), (1, 1)]
        self.used[self.snake[0][0]][self.snake[0][1]] = 1
        self.snake_direction = 4
        self.canvas.config(
            width=self.size * 30,
            height=self.size * 30
        )
        self.canvas.configure(bg="lightcyan")
        for i in range(self.size):
            for j in range(self.size):
                if i == 0 or j == 0 or i == self.size - 1 or j == self.size - 1:
                    self.canvas.itemconfig(self.recs[i][j], fill="darkcyan", outline="darkcyan")
                else:
                    self.canvas.itemconfig(self.recs[i][j], fill="lightcyan", outline="lightcyan")
        self.draw_snake()
        self.rand_food()

    def draw_snake(self):
        for s in self.snake:
            if s == self.snake[0]:
                self.canvas.itemconfig(self.recs[s[0]][s[1]], fill="red", outline="red")
            else:
                self.canvas.itemconfig(self.recs[s[0]][s[1]], fill="darkorange", outline="darkorange")

    def die(self):
        self.snake_direction = -1
        self.food = (-1, -1)
        messagebox.showinfo("", f"你失败了,得分：{self.score.get()}")
        self.set()

    def move(self):
        if self.snake_direction < 0 or self.snake_direction > 3:
            self.canvas.after(200, self.move)
            return
        self.snake.insert(
            0,
            (
                self.snake[0][0] + self.direction_list[self.snake_direction][0],
                self.snake[0][1] + self.direction_list[self.snake_direction][1]
            )
        )
        self.used[self.snake[0][0]][self.snake[0][1]] += 1
        if self.snake[0] == self.food:
            self.food = (-1, -1)
            self.score.set(self.score.get() + 1)
        else:
            self.canvas.itemconfig(
                self.recs[self.snake[-1][0]][self.snake[-1][1]],
                fill="lightcyan",
                outline="lightcyan"
            )
            self.used[self.snake[-1][0]][self.snake[-1][1]] = 0
            self.snake.pop(-1)
            self.draw_snake()
        if self.used[self.snake[0][0]][self.snake[0][1]] > 1:
            self.die()
        elif self.snake[0][0] >= self.size - 1 or \
                self.snake[0][1] >= self.size - 1 or \
                self.snake[0][0] <= 0 or \
                self.snake[0][1] <= 0:
            self.die()
        if self.food == (-1, -1):
            thread_it(self.rand_food)
        self.canvas.after(max(100 - self.score.get() * 2, 10), self.move)


class Game2048:
    def __init__(self):
        self.frame = ttk.Frame()
        self.scoref = tkinter.Frame(self.frame)
        self.scoref.pack(fill=tkinter.Y, side=tkinter.LEFT)
        self.scoret = tkinter.Label(self.scoref, text="分数:", font=("Times", 25))
        self.scoret.grid(column=0, row=0)
        self.score = tkinter.IntVar()
        self.scorev = tkinter.Label(self.scoref, text="0", textvariable=self.score, font=("Times", 25))
        self.score.set(0)
        self.scorev.grid(column=1, row=0)
        self.mscoref = tkinter.Frame(self.frame)
        self.mscoref.pack(fill=tkinter.Y, side=tkinter.LEFT)
        self.mscoret = tkinter.Label(self.scoref, text="最高分数:", font=("Times", 25))
        self.mscoret.grid(column=0, row=1)
        self.mscore = tkinter.IntVar()
        self.mscorev = tkinter.Label(self.scoref, text="0", textvariable=self.mscore, font=("Times", 25))
        self.mscorev.grid(column=1, row=1)
        self.mp = [
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0]
        ]
        self.add_num()
        self.canvas = tkinter.Canvas(self.frame)
        self.canvas.configure(bg="lightcyan")
        self.canvas.config(
            width=480,
            height=480
        )
        self.canvas_grid = []
        for i in range(6):
            tpg = []
            for j in range(6):
                tpg += [self.canvas.create_rectangle(i * 80, j * 80, i * 80 + 79, j * 80 + 79, outline="darkcyan",
                                                     fill="darkcyan")]
            self.canvas_grid += [tpg]
        self.numbers = []
        for i in range(4):
            tpn = []
            for j in range(4):
                tpn += [self.canvas.create_text(i * 80 + 120, j * 80 + 120, fill="black")]
            self.numbers += [tpn]
        self.draw()
        self.canvas.pack(side=tkinter.RIGHT)
        self.canvas.bind("<Enter>", self.mfocus, add='+')
        self.canvas.bind("<Map>", self.mfocus, add='+')
        self.canvas.bind("<Visibility>", self.mfocus, add='+')
        self.canvas.bind("<KeyPress-w>", self.move_up, add='+')
        self.canvas.bind("<KeyPress-s>", self.move_down, add='+')
        self.canvas.bind("<KeyPress-a>", self.move_left, add='+')
        self.canvas.bind("<KeyPress-d>", self.move_right, add='+')

    def __str__(self):
        return "2048"

    def reset(self):
        self.mp = [
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0]
        ]
        self.score.set(0)
        self.add_num()
        self.draw()

    def mfocus(self, event):
        self.canvas.focus_set()

    def move_up(self, event):
        self.change(0)

    def move_left(self, event):
        self.change(1)

    def move_down(self, event):
        self.change(2)

    def move_right(self, event):
        self.change(3)

    @staticmethod
    def ntc(num: int):
        color16 = ["4", "a", "f"]
        stc = [(2, 0, 0), (2, 1, 0), (2, 2, 0), (1, 2, 0), (0, 2, 0), (0, 2, 1),
               (0, 2, 2), (0, 1, 2), (0, 0, 2), (1, 0, 2), (2, 0, 2), (2, 0, 1),
               (2, 1, 1), (2, 2, 1), (1, 2, 1), (1, 2, 2), (1, 1, 2), (2, 1, 2)]
        clv = (int(math.log2(num)) - 1) % len(stc)
        return "#" + "".join(color16[i] * 2 for i in stc[clv])

    def draw(self):
        for i in range(4):
            for j in range(4):
                if self.mp[i][j]:
                    self.canvas.itemconfig(self.canvas_grid[i + 1][j + 1], fill=self.ntc(self.mp[i][j]),
                                           outline=self.ntc(self.mp[i][j]))
                    self.canvas.itemconfig(
                        self.numbers[i][j],
                        text=str(self.mp[i][j]),
                        font=("Times", min(int(35 / len(str(self.mp[i][j])) * 3), 75), font.BOLD)
                    )
                else:
                    self.canvas.itemconfig(self.canvas_grid[i + 1][j + 1], fill="lightcyan", outline="lightcyan")
                    self.canvas.itemconfig(
                        self.numbers[i][j],
                        text="",
                    )

    def add_num(self):
        empty = []
        for i in range(4):
            for j in range(4):
                if not self.mp[i][j]:
                    empty += [(i, j)]
        if len(empty) == 0 and self.is_die():
            messagebox.showinfo("", "你失败了")
            self.reset()
            return
        if len(empty) == 0:
            return
        add_pos = random.choice(empty)
        add_val = random.choice([2, 4])
        self.mp[add_pos[0]][add_pos[1]] = add_val

    def is_die(self):
        spos = [
            [(0, 0), (1, 0), (2, 0), (3, 0)],
            [(0, 0), (0, 1), (0, 2), (0, 3)],
            [(0, 3), (1, 3), (2, 3), (3, 3)],
            [(3, 0), (3, 1), (3, 2), (3, 3)]
        ]
        dr = [
            (0, 1),
            (1, 0),
            (0, -1),
            (-1, 0)
        ]
        die: bool = True
        for direction in range(4):
            if not die:
                break
            for st in spos[direction]:
                if not die:
                    break
                for i in range(3):
                    npos: tuple = (st[0] + dr[direction][0] * i, st[1] + dr[direction][1] * i)
                    if self.mp[npos[0]][npos[1]] == 0:
                        continue
                    lastpos: tuple = (npos[0] + dr[direction][0], npos[1] + dr[direction][1])
                    if self.mp[npos[0]][npos[1]] == self.mp[lastpos[0]][lastpos[1]]:
                        die = False
                        break
        return die

    def change(self, direction: int):  # direction: 0=up 1=left 2=down 3=right
        spos = [
            [(0, 0), (1, 0), (2, 0), (3, 0)],
            [(0, 0), (0, 1), (0, 2), (0, 3)],
            [(0, 3), (1, 3), (2, 3), (3, 3)],
            [(3, 0), (3, 1), (3, 2), (3, 3)]
        ]
        dr = [
            (0, 1),
            (1, 0),
            (0, -1),
            (-1, 0)
        ]
        for st in spos[direction]:
            for i in range(4):
                npos: tuple = (st[0] + dr[direction][0] * i, st[1] + dr[direction][1] * i)
                if self.mp[npos[0]][npos[1]] == 0:
                    continue
                for j in range(1, i + 1):
                    newpos: tuple = (npos[0] - dr[direction][0] * j, npos[1] - dr[direction][1] * j)
                    lastpos: tuple = (npos[0] - dr[direction][0] * (j - 1), npos[1] - dr[direction][1] * (j - 1))
                    if self.mp[newpos[0]][newpos[1]] == 0:
                        self.mp[newpos[0]][newpos[1]] = self.mp[lastpos[0]][lastpos[1]]
                        self.mp[lastpos[0]][lastpos[1]] = 0
                    elif self.mp[newpos[0]][newpos[1]] != self.mp[lastpos[0]][lastpos[1]]:
                        break
        self.draw()
        for st in spos[direction]:
            for i in range(3):
                npos: tuple = (st[0] + dr[direction][0] * i, st[1] + dr[direction][1] * i)
                if self.mp[npos[0]][npos[1]] == 0:
                    continue
                lastpos: tuple = (npos[0] + dr[direction][0], npos[1] + dr[direction][1])
                if self.mp[npos[0]][npos[1]] == self.mp[lastpos[0]][lastpos[1]]:
                    self.mp[npos[0]][npos[1]] *= 2
                    self.score.set(self.score.get() + self.mp[npos[0]][npos[1]])
                    self.mscore.set(max(self.score.get(),self.mscore.get()))
                    self.mp[lastpos[0]][lastpos[1]] = 0
        self.draw()
        for st in spos[direction]:
            for i in range(4):
                npos: tuple = (st[0] + dr[direction][0] * i, st[1] + dr[direction][1] * i)
                if self.mp[npos[0]][npos[1]] == 0:
                    continue
                for j in range(1, i + 1):
                    newpos: tuple = (npos[0] - dr[direction][0] * j, npos[1] - dr[direction][1] * j)
                    lastpos: tuple = (npos[0] - dr[direction][0] * (j - 1), npos[1] - dr[direction][1] * (j - 1))
                    if self.mp[newpos[0]][newpos[1]] == 0:
                        self.mp[newpos[0]][newpos[1]] = self.mp[lastpos[0]][lastpos[1]]
                        self.mp[lastpos[0]][lastpos[1]] = 0
                    elif self.mp[newpos[0]][newpos[1]] != self.mp[lastpos[0]][lastpos[1]]:
                        break
        self.add_num()
        self.draw()


mods = [Maze, Snake, Game2048]
if __name__ == '__main__':
    w = tkinter.Tk()
    w.title("小游戏")
    w.iconbitmap("./icon.ico")
    w.wm_attributes('-alpha', 1)
    w.minsize(720, 540)
    gameTabs = ttk.Notebook(w)
    for mod in mods:
        m = mod()
        gameTabs.pack(fill=tkinter.BOTH, expand='yes')
        gameTabs.add(m.frame, text=str(m))
    w.mainloop()
