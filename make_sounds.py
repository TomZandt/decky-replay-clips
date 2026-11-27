import math, struct, wave
R = 44100
def tone(freq, dur, vol=0.35, fade=0.015):
    n = int(R * dur); out = []
    for i in range(n):
        t = i / R
        env = min(1, t / fade, (dur - t) / fade) * math.exp(-1.5 * t / dur)
        out.append(vol * env * math.sin(2 * math.pi * freq * t))
    return out
def gap(d): return [0.0] * int(R * d)
def save(name, samples):
    with wave.open(f"sounds/{name}.wav", "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32767)) for s in samples))
save("start", tone(660, .11) + gap(.03) + tone(880, .16))
save("stop", tone(880, .11) + gap(.03) + tone(520, .2))
save("save", tone(784, .09) + tone(988, .09) + tone(1319, .22))
save("error", tone(220, .16, .4) + gap(.05) + tone(180, .24, .4))
