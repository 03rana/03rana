"""Make the Platane/snk snake one block longer for every contribution it eats.

Usage: python3 grow_snake.py snake.svg

snk draws a fixed-length snake where each body part replays the head's path a
little later. We add one part per eaten cell the same way, hidden until its
cell is eaten. If snk's output format changes, the file is left untouched.
"""
import re
import sys


def grow(svg):
    duration = int(re.search(r"\.s\{[^}]*?(\d+)ms", svg).group(1))
    parts = re.findall(r'<rect class="s s\d+"[^>]*/>', svg)
    tail = re.search(r' x="[^>]*', parts[-1]).group(0)

    # Delay between two consecutive body parts = one step of the snake. Head
    # keyframes sit at multiples of 1/steps, the last one a single step before
    # the end; percentages are rounded, so pick the step count that fits best.
    head = re.search(r"@keyframes s0\{(.*?\})\}", svg).group(1)
    times = [float(p) / 100 for p in re.findall(r"([\d.]+)%", head)]
    guess = 1 / (1 - max(t for t in times if t < 1))
    steps = min(
        range(int(guess * 0.95), int(guess * 1.05) + 2),
        key=lambda n: sum(abs(t * n - round(t * n)) for t in times),
    )
    step = duration / steps

    # When each coloured cell gets eaten, in % of the loop.
    eaten = sorted(float(p) for p in re.findall(r"@keyframes c\w+\{([\d.]+)%", svg))
    if not eaten or not parts:
        raise ValueError("no eaten cells or snake parts found")

    css, rects = [], []
    for n, at in enumerate(eaten):
        delay = (len(parts) + n) * step % duration - duration
        css.append(
            f"@keyframes g{n}{{0%,{at:g}%{{opacity:0}}{at + 0.02:.2f}%,98%{{opacity:1}}100%{{opacity:0}}}}"
            f".s.g{n}{{animation:s0 {duration}ms linear {delay:.0f}ms infinite,g{n} {duration}ms linear infinite}}"
        )
        rects.append(f'<rect class="s g{n}" opacity="0"{tail}>')
    svg = svg.replace("</style>", "".join(css) + "</style>", 1)
    # Draw the new parts underneath the original head and body.
    return svg.replace(parts[0], "".join(reversed(rects)) + parts[0], 1), len(eaten)


if __name__ == "__main__":
    path = sys.argv[1]
    try:
        with open(path, encoding="utf-8") as f:
            result, count = grow(f.read())
    except (AttributeError, IndexError, ValueError, ZeroDivisionError) as error:
        print(f"::warning::Snake growth skipped, unexpected snk output: {error}")
        sys.exit(0)
    with open(path, "w", encoding="utf-8") as f:
        f.write(result)
    print(f"Snake grows by {count} blocks")
