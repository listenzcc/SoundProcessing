import cv2
import time
import numpy as np
import soundcard as sc
import matplotlib.pyplot as plt

from threading import Thread

print("Speakers:")
for s in sc.all_speakers():
    print(type(s), s)

print()
print("Mics:")
for m in sc.all_microphones(include_loopback=True):
    print(type(m), m)

loopbacks = sc.all_microphones(include_loopback=True)

for dev in loopbacks:
    print(dev)

mic = loopbacks[0]

array = []

state = {
    'running': True,
}

# Make sure SAMPLERATE = NUMFRAMES x PACKAGESPERSECOND
SAMPLERATE = 44100
NUMFRAMES = 441
PACKAGESPERSECOND = 100
WINNAME = 'RealTimeSound'
PLOTTINGSECONDS = 3


print(f'{mic=}')


def recording_loop():
    with mic.recorder(samplerate=SAMPLERATE) as rec:
        print('Start')
        while state['running']:
            data = rec.record(numframes=NUMFRAMES)
            # print(data.shape)
            array.append(data)
        print('Stop')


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


def plot_spectrogram(ld):
    h = 600
    w = 1200

    signal = ld[:, 0]

    n_fft = 1024
    hop = 512

    if len(signal) < n_fft:
        return

    frames = []

    for i in range(
        0,
        len(signal) - n_fft,
        hop
    ):
        frame = signal[i:i+n_fft]

        frame = frame * np.hanning(n_fft)

        spec = np.abs(
            np.fft.rfft(frame)
        )

        frames.append(spec)

    if not frames:
        return

    spec = np.array(frames).T

    spec = np.log1p(spec)

    spec -= spec.min()

    if spec.max() > 0:
        spec /= spec.max()

    img = (spec * 255).astype(np.uint8)

    img = np.flipud(img)

    img = cv2.resize(
        img,
        (w, h),
        interpolation=cv2.INTER_LINEAR
    )

    img = cv2.applyColorMap(
        img,
        cv2.COLORMAP_TURBO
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
    cv2.waitKey(10)


def plotting_loop():
    # ld: latest data
    start_time = time.time()
    while state['running']:
        # time.sleep(1)
        if not array:
            continue

        ld = np.concatenate(array[-PLOTTINGSECONDS * PACKAGESPERSECOND:])
        # print(ld.shape)

        # plot_ld(ld)
        plot_spectrogram(ld)

        # False the state['running'] if WINNAME wnd doesn't exist
        visible = cv2.getWindowProperty(
            WINNAME,
            cv2.WND_PROP_VISIBLE
        )

        if visible < 1 and time.time() - start_time > 1:
            state['running'] = False
            return


t1 = Thread(target=recording_loop, daemon=True)
t1.start()
t2 = Thread(target=plotting_loop, daemon=True)
t2.start()

t1.join()
t2.join()

# time.sleep(60)

# Stop recording
state['running'] = False

exit(0)

data = np.concatenate(array)
print(data.shape, np.min(data), np.max(data))

# Play the sound
speaker = sc.default_speaker()
speaker.play(data, samplerate=SAMPLERATE)
