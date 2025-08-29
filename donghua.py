import pygame
from math import *
pygame.init()

class Ball(pygame.sprite.Sprite):
    def __init__(self, r=50):
        # r => 半径
        pygame.sprite.Sprite.__init__(self)
        # 生成有 Alpha 的模式的 Surface
        self.image = pygame.Surface((r * 2, r * 2)).convert_alpha()
        # 颜色还是 (0, 0, 0, 255)，现在将原来的颜色替换成全透明的颜色
        self.image.fill((0, 0, 0, 0))
        self.rect = self.image.get_rect()
        # 不过似乎 .convert_alpha() 之后的 Surface 就不能直接用 0x 设置颜色了
        pygame.draw.circle(self.image, (100, 128, 156), self.rect.center, r)
        # 计算好圆的起始位置和结束位置
        self.rect.center = self.x1, _ = (GRID * 5, HEIGHT // 2)
        self.x2 = WIDTH - GRID * 5
        # 一共花费 total_t 帧，total_t 为两秒半（动画时长两秒半）
        self.total_t = int(2.5 * FPS)
        self.t = -1
    
    def draw(self):
        screen.blit(self.image, self.rect)
    
    def start(self):
        if self.t > -1:
            # 已经开始，不能重复开始
            return
        self.rect.centerx = self.x1
        self.t = 0
        self.do()
    
    def do(self):
        x2, tt = self.x2, self.total_t
        self.do4()
        self.t += 1
        if self.t >= tt:
            # 动画执行完毕，该走人了
            # 走人前搞点事情
            def last_frame():
                self.t = -1
                self.rect.centerx = x2
            add_task(last_frame, 1)
            return
        add_task(self.do, 1)
    
    def do1(self):
        x1, x2, t, tt = self.x1, self.x2, self.t, self.total_t
        self.rect.centerx = x1 + (x2 - x1) * (t / tt)
    
    def do2(self):
        x1, x2, t, tt = self.x1, self.x2, self.t, self.total_t
        self.rect.centerx = x1 + (x2 - x1) * (t / tt) ** 3
    
    def do3(self):
        x1, x2, t, tt = self.x1, self.x2, self.t, self.total_t
        self.rect.centerx = x1 + (x2 - x1) * (t / tt) ** (1 / 2)
    
    def do4(self):
        x1, x2, t, tt = self.x1, self.x2, self.t, self.total_t
        self.rect.centerx = x1 + (x2 - x1) * (sin((t / tt) * pi - pi / 2) / 2 + 0.5)

tasks = []
def add_task(func, interval):
    # 在 interval 帧后执行 func()
    tasks.append((func, (counter + interval) % (300 * FPS)))
    # 按执行时间排序
    tasks.sort(key=lambda x: x[1])

def draw_bg():
    # 画窗口背景
    # 先给 screen 涂上背景颜色
    screen.fill(0xe0e0e0)
    # 每 GRID x GRID
    # 所以不管是 x 还是 y 都需要每 GRID 像素画一条直线
    for x in range(0, WIDTH, GRID):
        pygame.draw.line(screen, 0xafafaf, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, GRID):
        pygame.draw.line(screen, 0xafafaf, (0, y), (WIDTH, y))

# 将窗口每 GRID x GRID 作为一个格子
# 这里用常量是为了方便调整
GRID = 30
FPS = 60
# 设置初始窗口大小，程序会根据 SIZE WIDTH HEIGHT 来计算有关窗口大小的部分
SIZE = WIDTH, HEIGHT = (1500, 500)
# 设置窗口可以调整大小
screen = pygame.display.set_mode(SIZE, pygame.RESIZABLE)
ball = Ball()

counter = 0
clock = pygame.time.Clock()
running = True
while running:
    clock.tick(FPS)
    draw_bg()
    ball.draw()
    # 因为已经完成排序了，所以执行过的任务一定排在未执行的任务前面，只需记录执行了几个一会儿删了即可
    executed = 0
    for task in tasks:
        if task[1] == counter:
            # 是时候执行任务了
            task[0]()
            executed += 1
    for i in range(executed):
        tasks.pop(0)
        # 若你对为何一直 .pop(0) 感到疑惑，这边建议多锻炼大脑
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.WINDOWRESIZED:
            # 用户调整了窗口大小，程序应及时记录新的窗口大小
            SIZE = WIDTH, HEIGHT = screen.get_size()
            ball = Ball()
        elif event.type == pygame.MOUSEBUTTONUP:
            # 小球开始滚动！
            ball.start()
    pygame.display.flip()
    # 真好！又活过了一帧（）
    counter += 1
    counter %= 300 * FPS
pygame.quit()
