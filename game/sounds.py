from settings import ROOT, clamp, pg


class Audio:
    def __init__(self):
        self.volumes = [0.46, 0.72]
        self.bank = {}
        self.track = -1
        self.enabled = bool(pg.mixer.get_init())
        if self.enabled:
            pg.mixer.set_num_channels(20)
            pg.mixer.set_reserved(1)
            for path in (ROOT / "assets").glob("*.ogg"):
                self.bank[path.stem] = pg.mixer.Sound(str(path))
            self.adjust(0, 0)

    def adjust(self, i, d):
        self.volumes[i] = clamp(round(self.volumes[i] + d, 2), 0, 1)
        for key, s in self.bank.items():
            s.set_volume(self.volumes[0 if key.startswith("music") else 1])

    def play(self, name):
        if self.enabled:
            self.bank[name].play()

    def music(self, n):
        if self.enabled and n != self.track:
            self.track = n
            pg.mixer.Channel(0).play(self.bank["music" + str(n)], -1, fade_ms=240)

    def radio(self, on):
        if self.enabled:
            pg.mixer.Channel(0).set_volume(0.24 if on else 1)

    def pause(self, on):
        if self.enabled:
            if on:
                pg.mixer.pause()
            else:
                pg.mixer.unpause()

    def stop_effects(self):
        self.radio(False)
        if self.enabled:
            for i in range(1, 20):
                pg.mixer.Channel(i).stop()
