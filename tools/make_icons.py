#!/usr/bin/env python3
"""구성기학 길방위 지도 PWA 아이콘 생성기.

팔방위(나침반 로즈) 디자인을 그려 icon-192.png / icon-512.png /
icon-maskable-512.png 를 만든다. 외부 폰트 없이 기하 도형만 사용.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

SS = 4  # 슈퍼샘플링 배율


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def radial_background(size, inner=(43, 36, 27), outer=(16, 13, 10)):
    img = Image.new("RGB", (size, size), outer)
    d = ImageDraw.Draw(img)
    steps = 96
    for i in range(steps, 0, -1):
        t = i / steps
        r = int(size * 0.72 * t)
        col = lerp(inner, outer, t)
        cx = cy = size // 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    return img


def point_polygon(cx, cy, angle_deg, length, half_width_deg=11.0, base=0.0):
    """나침반 로즈의 한 방향 꼭짓점(연)을 이루는 다각형 꼭짓점들."""
    a = math.radians(angle_deg - 90)  # 화면 좌표(위쪽이 0도)
    left = math.radians(angle_deg - 90 - half_width_deg)
    right = math.radians(angle_deg - 90 + half_width_deg)
    return [
        (cx + math.cos(left) * length * base, cy + math.sin(left) * length * base),
        (cx + math.cos(a) * length, cy + math.sin(a) * length),
        (cx + math.cos(right) * length * base, cy + math.sin(right) * length * base),
    ]


def draw_icon(px, maskable=False):
    size = px * SS
    img = radial_background(size).convert("RGBA")
    d = ImageDraw.Draw(img)
    cx = cy = size / 2

    # 마스커블은 안전 영역(지름 80%) 안에 들어오도록 내용을 줄인다.
    k = 0.78 if maskable else 1.0
    ring_r = size * 0.385 * k
    card_len = size * 0.315 * k
    north_len = size * 0.365 * k
    inter_len = size * 0.190 * k

    cream_light = (247, 238, 217, 255)
    cream_dark = (228, 213, 184, 255)
    amber_light = (240, 155, 64, 255)
    amber_dark = (196, 100, 20, 255)

    # 바깥 고리
    ring_w = max(2, int(size * 0.008))
    d.ellipse(
        [cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r],
        outline=(214, 199, 174, 210),
        width=ring_w,
    )

    # 8방위 로즈: 좌/우 반쪽을 다른 명도로 칠해 입체감을 준다.
    for i in range(8):
        angle = i * 45.0
        is_cardinal = i % 2 == 0
        length = (north_len if i == 0 else card_len) if is_cardinal else inter_len
        light = cream_light if is_cardinal else amber_light
        dark = cream_dark if is_cardinal else amber_dark
        hw = 24.0 if is_cardinal else 27.0

        base_l = point_polygon(cx, cy, angle - hw, length, 0, base=0.32)
        base_r = point_polygon(cx, cy, angle + hw, length, 0, base=0.32)
        tip = (cx + math.cos(math.radians(angle - 90)) * length,
               cy + math.sin(math.radians(angle - 90)) * length)
        d.polygon([(cx, cy), base_l[0], tip], fill=light)
        d.polygon([(cx, cy), tip, base_r[2]], fill=dark)

    # 중심 원
    core_r = size * 0.052 * k
    d.ellipse([cx - core_r, cy - core_r, cx + core_r, cy + core_r],
              fill=(180, 83, 9, 255), outline=(247, 238, 217, 255),
              width=max(2, int(size * 0.006)))
    dot_r = size * 0.014 * k
    d.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=cream_light)

    img = img.filter(ImageFilter.GaussianBlur(0.6 * SS))
    return img.resize((px, px), Image.LANCZOS)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.dirname(here)
    draw_icon(192).save(os.path.join(out, "icon-192.png"), "PNG", optimize=True)
    draw_icon(512).save(os.path.join(out, "icon-512.png"), "PNG", optimize=True)
    draw_icon(512, maskable=True).save(os.path.join(out, "icon-maskable-512.png"), "PNG", optimize=True)
    print("아이콘 생성 완료: icon-192.png, icon-512.png, icon-maskable-512.png")


if __name__ == "__main__":
    main()
