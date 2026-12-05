"""활동 사진의 얼굴을 모자이크 처리한다.

    python homepage/tools/blur_faces.py 원본.jpg 결과.jpg [--box x,y,w,h ...] [--skip x,y,w,h ...] [--debug]

- OpenCV 얼굴 검출(정면·측면)로 찾은 얼굴을 모자이크한다.
- 못 찾은 얼굴은 --box 로 직접 좌표(왼쪽 x, 위 y, 너비, 높이)를 넣는다.
- 가리지 말아야 할 영역(예: 강사)은 --skip 으로 뺀다. 검출 박스의 중심이 skip 영역 안에 있으면 건너뛴다.
- --debug 를 주면 결과 대신 검출 박스를 초록 선으로 그린 그림을 저장해 좌표를 확인할 수 있다.
"""
from __future__ import annotations

import argparse
import sys

import cv2
import numpy as np


def detect(img) -> list[tuple[int, int, int, int]]:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)
    boxes: list[tuple[int, int, int, int]] = []
    for name, flip in (("haarcascade_frontalface_default.xml", False), ("haarcascade_frontalface_alt2.xml", False),
                       ("haarcascade_profileface.xml", False), ("haarcascade_profileface.xml", True)):
        clf = cv2.CascadeClassifier(cv2.data.haarcascades + name)
        src = cv2.flip(gray, 1) if flip else gray
        for (x, y, w, h) in clf.detectMultiScale(src, scaleFactor=1.08, minNeighbors=4, minSize=(28, 28)):
            if flip:
                x = src.shape[1] - x - w
            boxes.append((int(x), int(y), int(w), int(h)))
    return merge(boxes)


def merge(boxes):
    """겹치는 박스는 하나로 합친다."""
    out: list[list[int]] = []
    for b in boxes:
        bx, by, bw, bh = b
        for o in out:
            ox, oy, ow, oh = o
            ix = max(0, min(bx + bw, ox + ow) - max(bx, ox))
            iy = max(0, min(by + bh, oy + oh) - max(by, oy))
            if ix * iy > 0.3 * min(bw * bh, ow * oh):
                nx, ny = min(bx, ox), min(by, oy)
                o[:] = [nx, ny, max(bx + bw, ox + ow) - nx, max(by + bh, oy + oh) - ny]
                break
        else:
            out.append([bx, by, bw, bh])
    return [tuple(o) for o in out]


def pixelate(img, box, pad=0.25):
    x, y, w, h = box
    px, py = int(w * pad), int(h * pad)
    x0, y0 = max(0, x - px), max(0, y - py)
    x1, y1 = min(img.shape[1], x + w + px), min(img.shape[0], y + h + py)
    roi = img[y0:y1, x0:x1]
    if roi.size == 0:
        return
    cells = max(4, min(roi.shape[1], roi.shape[0]) // 9)
    small = cv2.resize(roi, (max(1, roi.shape[1] // cells), max(1, roi.shape[0] // cells)), interpolation=cv2.INTER_LINEAR)
    big = cv2.resize(small, (roi.shape[1], roi.shape[0]), interpolation=cv2.INTER_NEAREST)
    big = cv2.GaussianBlur(big, (0, 0), 3)
    # 타원 모양으로 자연스럽게 섞는다
    mask = np.zeros(roi.shape[:2], dtype=np.float32)
    cv2.ellipse(mask, ((roi.shape[1]) // 2, (roi.shape[0]) // 2), (roi.shape[1] // 2, roi.shape[0] // 2), 0, 0, 360, 1.0, -1)
    mask = cv2.GaussianBlur(mask, (0, 0), max(1, cells // 2))[..., None]
    img[y0:y1, x0:x1] = (big * mask + roi * (1 - mask)).astype(np.uint8)


def parse_box(s: str):
    x, y, w, h = (int(v) for v in s.split(","))
    return (x, y, w, h)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--box", action="append", default=[], type=parse_box, help="직접 가릴 영역 x,y,w,h")
    ap.add_argument("--skip", action="append", default=[], type=parse_box, help="가리지 않을 영역 x,y,w,h")
    ap.add_argument("--debug", action="store_true")
    a = ap.parse_args()

    img = cv2.imread(a.src)
    if img is None:
        print("이미지를 읽지 못했습니다:", a.src, file=sys.stderr)
        return 1
    found = detect(img)
    kept = []
    for (x, y, w, h) in found:
        cx, cy = x + w / 2, y + h / 2
        if any(sx <= cx <= sx + sw and sy <= cy <= sy + sh for (sx, sy, sw, sh) in a.skip):
            continue
        kept.append((x, y, w, h))
    boxes = kept + list(a.box)

    if a.debug:
        for i, (x, y, w, h) in enumerate(found):
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(img, f"{i}:{x},{y},{w},{h}", (x, max(12, y - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
        for (x, y, w, h) in a.box:
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 255), 2)
    else:
        for b in boxes:
            pixelate(img, b)
    cv2.imwrite(a.dst, img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"검출 {len(found)}개, 처리 {len(boxes)}개 → {a.dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
