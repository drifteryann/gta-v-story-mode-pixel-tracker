import ctypes
import time
import winsound
import os
import mss
import numpy as np

# ================== 核心配置 ==================
FOV_SIZE = 70                  # 缩小到 70x70，减少远距离背景干扰
KP = 0.25                      # 核心力度：先从低值起步彻底防飘！不飘但跟不上就慢慢往上加(0.35 -> 0.45)
MOVE_INTERVAL = 0.020          # 每次移动后等待 20ms 让画面刷新，根治“磁铁排斥/画圈”
MAX_STEP = 20                  # 单次最大步长
DEADZONE = 2.0                 # 中心死区 (像素)
MIN_PIXELS = 3                 # 降至 3 像素，专治远距离敌人被十字线遮挡丢失目标
AIM_OFFSET_Y = 0               # 远距离目标很小，直接锁中心不偏移

# 虚拟键码
VK_LALT = 0xA4                 # 左 Alt (按住锁定) — 若冲突可改鼠标侧键 0x05 或 0x06
VK_RALT = 0xA5                 # 右 Alt (全局暂停/恢复)
VK_END = 0x23                  # END 键 (退出)

MOUSEEVENTF_MOVE = 0x0001

# ================== 初始化底层 API ==================
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
winmm = ctypes.windll.winmm

user32.SetProcessDPIAware()
winmm.timeBeginPeriod(1)
kernel32.SetPriorityClass(kernel32.GetCurrentProcess(), 0x00000080)

cx = user32.GetSystemMetrics(0) // 2
cy = user32.GetSystemMetrics(1) // 2
half = FOV_SIZE // 2

MONITOR_BOX = {"top": cy - half, "left": cx - half, "width": FOV_SIZE, "height": FOV_SIZE}

# ================== 工具函数 ==================
def is_key_pressed(vk_code):
    return (user32.GetAsyncKeyState(vk_code) & 0x8000) != 0

def move_mouse(dx, dy):
    ix = int(round(dx))
    iy = int(round(dy))
    if ix != 0 or iy != 0:
        user32.mouse_event(MOUSEEVENTF_MOVE, ix, iy, 0, 0)

def get_locked_offset(sct):
    img = np.array(sct.grab(MONITOR_BOX))
    b = img[:, :, 0].astype(np.int16)
    g = img[:, :, 1].astype(np.int16)
    r = img[:, :, 2].astype(np.int16)

    mask = (r > 180) & (g > 70) & ((r - b) > 45)
    ys, xs = np.where(mask)

    if len(xs) < MIN_PIXELS:
        return None

    dx_arr = xs - half
    dy_arr = ys - half

    # 中心加权，锁死离准星最近的目标
    dist_sq = dx_arr * dx_arr + dy_arr * dy_arr
    weights = 1.0 / (dist_sq + 40.0)
    w_sum = np.sum(weights)

    dx = np.sum(dx_arr * weights) / w_sum
    dy = np.sum(dy_arr * weights) / w_sum + AIM_OFFSET_Y
    return dx, dy

def print_status(running):
    os.system('cls')
    print("==========================================")
    print("   Thermal Anti-Drift Lock (v6.1)         ")
    print("==========================================")
    print(f" 感应范围     : {FOV_SIZE}x{FOV_SIZE} | 力度 KP={KP} | 间隔={int(MOVE_INTERVAL*1000)}ms")
    print(f" 当前运行状态 : {'[运行中]' if running else '[已暂停]'}")
    print("------------------------------------------")
    print(" [按住 左 Alt]: 稳态死锁目标 (手动开枪)")
    print(" [右 Alt]     : 暂停 / 恢复")
    print(" [END]        : 退出程序")
    print("==========================================")

# ================== 主循环 ==================
def main():
    running = True
    ralt_was_down = False

    print_status(running)

    try:
        with mss.MSS() as sct:
            while True:
                if is_key_pressed(VK_END):
                    winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS)
                    print("\n[提示] 检测到 END 键，程序正常退出。")
                    break

                ralt_down = is_key_pressed(VK_RALT)
                if ralt_down and not ralt_was_down:
                    running = not running
                    winsound.Beep(800 if running else 400, 80)
                    print_status(running)
                ralt_was_down = ralt_down

                if running and is_key_pressed(VK_LALT):
                    offset = get_locked_offset(sct)
                    if offset is not None:
                        dx, dy = offset
                        if abs(dx) > DEADZONE or abs(dy) > DEADZONE:
                            move_x = max(-MAX_STEP, min(MAX_STEP, dx * KP))
                            move_y = max(-MAX_STEP, min(MAX_STEP, dy * KP))
                            move_mouse(move_x, move_y)
                            # 移动后等待画面刷新，防止同一帧重复拉枪导致画圈
                            time.sleep(MOVE_INTERVAL)
                            continue
                    time.sleep(0.003)
                else:
                    time.sleep(0.005)
    except Exception as e:
        print(f"\n[运行出错] {e}")
    finally:
        winmm.timeEndPeriod(1)

if __name__ == "__main__":
    main()
