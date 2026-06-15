"""
File: realtime-waveform.py
Author: Chuncheng Zhang
Date: 2026-06-14
Copyright & Email: chuncheng.zhang@ia.ac.cn

Purpose:
    Real-time waveform display.

Functions:
    1. Requirements and constants
    2. Function and class
    3. Play ground
    4. Pending
    5. Pending
"""


# %% ---- 2026-06-14 ------------------------
# Requirements and constants
from threading import Thread
from util.constants import *
from util.easy_imports import *
from util.sound_collector import Collector

# %%
WINNAME = 'Realtime waveform'

# %% ---- 2026-06-14 ------------------------
# Function and class


def plot_ld_audacity(ld):
    h = 600
    w = 1200

    img = np.zeros((h, w, 3), dtype=np.uint8)

    center1 = h // 4
    center2 = 3 * h // 4

    scale = h * 0.2

    left = ld[:, 0]

    if ld.shape[1] > 1:
        right = ld[:, 1]
    else:
        right = left

    def draw_channel(signal, center, color):

        samples_per_pixel = max(
            1,
            len(signal) // w
        )

        for x in range(w):

            start = x * samples_per_pixel

            end = min(
                start + samples_per_pixel,
                len(signal)
            )

            if start >= len(signal):
                break

            chunk = signal[start:end]

            mn = np.min(chunk)
            mx = np.max(chunk)

            y1 = int(
                center - mx * scale
            )

            y2 = int(
                center - mn * scale
            )

            cv2.line(
                img,
                (x, y1),
                (x, y2),
                color,
                1
            )

        cv2.line(
            img,
            (0, center),
            (w, center),
            (40, 40, 40),
            1
        )

    draw_channel(
        left,
        center1,
        (0, 255, 0)
    )

    draw_channel(
        right,
        center2,
        (255, 255, 0)
    )

    cv2.putText(
        img,
        f"{len(ld)/SAMPLERATE:.2f}s",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255, 255, 255),
        2
    )

    cv2.imshow(
        WINNAME,
        img
    )

    cv2.waitKey(10)


def plot_ld(ld):
    # Display ld with cv2.imshow
    h = 600
    w = 1200

    img = np.zeros((h, w, 3), dtype=np.uint8)

    left = ld[:, 0]

    # 如果有双声道
    if ld.shape[1] > 1:
        right = ld[:, 1]
    else:
        right = left

    # 下采样到屏幕宽度
    idx = np.linspace(0, len(left) - 1, w).astype(np.int32)

    left = left[idx]
    right = right[idx]

    # 转换到屏幕坐标
    center1 = h // 4
    center2 = 3 * h // 4

    scale = h * 0.2

    pts1 = np.column_stack([
        np.arange(w),
        (center1 - left * scale).astype(np.int32)
    ])

    pts2 = np.column_stack([
        np.arange(w),
        (center2 - right * scale).astype(np.int32)
    ])

    cv2.polylines(
        img,
        [pts1.reshape(-1, 1, 2)],
        False,
        (0, 255, 0),
        1
    )

    cv2.polylines(
        img,
        [pts2.reshape(-1, 1, 2)],
        False,
        (255, 255, 0),
        1
    )

    cv2.putText(
        img,
        f"{len(ld)/SAMPLERATE:.2f}s",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255, 255, 255),
        2
    )

    cv2.imshow(WINNAME, img)
    cv2.waitKey(10)  # 10 ms

    return


def plotting_loop(collector: Collector):
    # ld: latest data
    start_time = time.time()
    seconds = 3
    latest_n = int(seconds * PACKAGESPERSECOND)
    while True:
        d = collector.fetch_data(latest_n=latest_n)
        if len(d) == 0:
            time.sleep(0.01)
            continue

        ld = np.concatenate(d)

        # plot_ld(ld)
        plot_ld_audacity(ld)

        visible = cv2.getWindowProperty(WINNAME, cv2.WND_PROP_VISIBLE)

        if visible < 1 and time.time() - start_time > 1:
            collector.stop_collecting()
            return


# %% ---- 2026-06-14 ------------------------
# Play ground
collector = Collector()

collector.start_collecting()

Thread(target=plotting_loop, args=(collector, ), daemon=False).start()

# input('Press enter to stop.')
# collector.stop_collecting()

exit(0)


# %% ---- 2026-06-14 ------------------------
# Pending


# %% ---- 2026-06-14 ------------------------
# Pending
