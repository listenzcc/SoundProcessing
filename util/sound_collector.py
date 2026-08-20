"""
File: sound_collector.py
Author: Chuncheng Zhang
Date: 2026-06-14
Copyright & Email: chuncheng.zhang@ia.ac.cn

Purpose:
    Collect playing sound in realtime.

Functions:
    1. Requirements and constants
    2. Function and class
    3. Play ground
    4. Pending
    5. Pending
"""


# %% ---- 2026-06-14 ------------------------
# Requirements and constants
import soundcard as sc
from threading import Thread, RLock
from .constants import *
from .easy_imports import *

# %% ---- 2026-06-14 ------------------------
# Function and class


class Collector(object):
    running = False
    buffer = []
    lock = None

    def __init__(self):
        loopbacks = sc.all_microphones(include_loopback=True)
        logger.info(f'{loopbacks=}')
        mic = loopbacks[0]
        self.mic = mic
        self.lock = RLock()
        logger.info(f'Using {self.mic=}')

    def start_collecting(self):
        self.t = Thread(target=self._start_collecting, daemon=True)
        self.t.start()

    def stop_collecting(self):
        self.running = False
        self.t.join()
        logger.info('Collecting is done')

    def _start_collecting(self):
        mic = self.mic
        with mic.recorder(samplerate=SAMPLERATE) as rec:
            self.buffer = []
            logger.info('Clear buffer')

            logger.info('Start collecting...')
            self.running = True
            while self.running:
                # d shape is (numframes, 2)
                d = rec.record(numframes=NUMFRAMES)
                print(d.shape)
                with self.lock:
                    self.buffer.append(d)

        logger.info(
            f'Stop collecting, buffer has {len(self.buffer)} elements.')

    def fetch_data(self, latest_n=PACKAGESPERSECOND):
        with self.lock:
            return self.buffer[-latest_n:]


# %% ---- 2026-06-14 ------------------------
# Play ground


# %% ---- 2026-06-14 ------------------------
# Pending


# %% ---- 2026-06-14 ------------------------
# Pending
