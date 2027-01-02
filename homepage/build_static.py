"""서버 없이 올리는 '보여 주기용' 홈페이지를 만든다.

관리자 페이지 없이 홈페이지 한 장만 내보낸다. 문의창은 Formspree(https://formspree.io) 로 보내서
메일(koexpert@naver.com)로 받는다. 내용은 homepage/site_content/ 에 있는 사진·소개서를 쓴다.

    python homepage/build_static.py            # docs/ 폴더에 만든다 (GitHub Pages 용)
    python homepage/build_static.py 다른폴더    # 다른 폴더에 만든다

사진을 바꾸려면 site_content/photos/ 와 photos.json 을, 수업별 묶음(교육 후기)은 stories.json 을 바꾸고 다시 실행하면 된다.
회사소개서(brochure.pdf)는 templates/brochure.html 과 같은 사진·문구로 실행할 때마다 새로 만든다.
내용이 그대로면 다시 만들지 않는다. 만들려면 node 와 Playwright 가 필요하고, 없으면 site_content/brochure.pdf 를 그대로 쓴다.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path
from urllib.parse import unquote

from jinja2 import Environment, FileSystemLoader, select_autoescape

HERE = Path(__file__).resolve().parent
CONTENT = HERE / "site_content"
DEFAULT_OUT = HERE.parent / "docs"

# 문의창이 보내는 곳. Formspree 양식 주소 (받는 메일은 Formspree 쪽에서 정한다).
FORM_ENDPOINT = "https://formspree.io/f/xwlvodan"
# 카카오톡 알림 워커 주소 (homepage/kakao-worker/ 참고). 비워 두면 메일만 보낸다.
KAKAO_ENDPOINT = "https://koexpert-alert.koexpert.workers.dev/inquiry"
# 검색 등록 확인 코드. 네이버 서치어드바이저 / 구글 서치콘솔의 'HTML 태그' 방식 content 값. 비우면 넣지 않는다.
NAVER_SITE_VERIFICATION = "971a57149f5ea9038df211a780fb91f557d2ebfa"
GOOGLE_SITE_VERIFICATION = "2JvdOfg3wB9W9VD5iXJJLr4LAz-_-vdNUUpvhqZc-SY"
# 홈페이지 도메인. GitHub Pages 가 docs/CNAME 을 읽어 이 주소로 연결한다. 비우면 github.io 주소를 쓴다.
DOMAIN = "koexpert.co.kr"

FONT_CDN = '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
FONT_FILE = "fonts/PretendardVariable.woff2"  # 템플릿 안의 자리표시. build() 가 줄인 글꼴 파일 이름으로 바꾼다.
FONT_SRC = CONTENT / FONT_FILE  # 원본 글꼴
FONT_LOCAL = ('<link rel="preload" href="fonts/PretendardVariable.woff2" as="font" type="font/woff2" crossorigin>\n'
              '<style>@font-face{font-family:"Pretendard Variable";src:url("fonts/PretendardVariable.woff2") '
              'format("woff2-variations");font-weight:45 920;font-display:swap}</style>')

# 메일이 간 뒤 같은 내용을 카카오톡 알림 워커에도 보낸다. 실패해도 문의는 이미 메일로 갔으므로 조용히 넘긴다.
KAKAO_FETCH = ("""
      if (res.ok) { fetch('%s', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) }).catch(function () {}); }""" % KAKAO_ENDPOINT) if KAKAO_ENDPOINT else ""
# 서버 버전은 /api/inquiry 로 보냈다. 정적 버전은 Formspree 로 바로 보낸다.
SERVER_FETCH = re.compile(r"const res = await fetch\('/api/inquiry'.*?\);", re.S)
FORM_FETCH = """const payload = {
        _subject: '[홈페이지 문의] ' + d.기관명 + ' · ' + d.담당자,
        _replyto: d.이메일,
        _gotcha: d._gotcha,
        기관명: d.기관명, 담당자: d.담당자, 연락처: d.연락처, 이메일: d.이메일,
        관심분야: d.관심분야.join(', '), 운영형태: d.운영형태.join(', '),
        대상인원: d.대상인원, 희망시기: d.희망시기, 문의내용: d.문의내용,
      };
      const res = await fetch('%s', { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(payload) });%s""" % (FORM_ENDPOINT, KAKAO_FETCH)
SERVER_ERROR = "if (!res.ok || !out.ok) throw new Error(out.error || '');"
FORM_ERROR = "if (!res.ok || !out.ok) throw new Error((out.errors && out.errors[0] && out.errors[0].message) || out.error || '');"


def site_config() -> dict:
    sys.path.insert(0, str(HERE))
    from app import DEFAULT_SITE  # 바로가기·연락처는 서버 버전과 같은 기본값을 쓴다

    return json.loads(json.dumps(DEFAULT_SITE))


def render_index() -> str:
    env = Environment(loader=FileSystemLoader(str(HERE / "templates")), autoescape=select_autoescape(["html"]))
    photos = json.loads((CONTENT / "photos.json").read_text("utf-8")) if (CONTENT / "photos.json").exists() else []
    stories = json.loads((CONTENT / "stories.json").read_text("utf-8")) if (CONTENT / "stories.json").exists() else []
    brochure = {"name": "회사소개서.pdf"} if (CONTENT / "brochure.pdf").exists() else None
    sys.path.insert(0, str(HERE))
    from app import build_stories

    html = env.get_template("index.html").render(site=site_config(), photos=photos, stories=build_stories(stories, photos),
                                                 brochure=brochure, hero=None)

    if FONT_CDN not in html:
        raise SystemExit("템플릿에서 글꼴 링크를 찾지 못했습니다.")
    html = html.replace(FONT_CDN, FONT_LOCAL)
    # 서버 경로(/static/…)를 폴더 안 상대 경로로 바꾼다. 어느 주소 아래에 올려도 동작한다.
    html = html.replace('"/static/', '"static/').replace('url("/static/', 'url("static/').replace('"/photos/', '"photos/')
    html = html.replace('href="/brochure.pdf?download=1"', 'href="brochure.pdf"').replace('href="/brochure.pdf"', 'href="brochure.pdf"')

    tags = ""
    if NAVER_SITE_VERIFICATION:
        tags += f'<meta name="naver-site-verification" content="{NAVER_SITE_VERIFICATION}">\n'
    if GOOGLE_SITE_VERIFICATION:
        tags += f'<meta name="google-site-verification" content="{GOOGLE_SITE_VERIFICATION}">\n'
    if DOMAIN:
        tags += f'<link rel="canonical" href="https://{DOMAIN}/">\n'
    html = html.replace("</title>\n", "</title>\n" + tags, 1)

    html, n = SERVER_FETCH.subn(FORM_FETCH, html)
    if n != 1 or SERVER_ERROR not in html:
        raise SystemExit("문의창 전송 코드를 찾지 못했습니다. templates/index.html 이 바뀌었으면 build_static.py 도 맞춰 주세요.")
    html = html.replace(SERVER_ERROR, FORM_ERROR)
    return html


def render_privacy() -> str:
    env = Environment(loader=FileSystemLoader(str(HERE / "templates")), autoescape=select_autoescape(["html"]))
    sys.path.insert(0, str(HERE))
    from app import PRIVACY_EFFECTIVE

    html = env.get_template("privacy.html").render(site=site_config(), effective=PRIVACY_EFFECTIVE)
    html = html.replace('"/static/', '"static/')
    if DOMAIN:
        html = html.replace("</title>\n", f'</title>\n<link rel="canonical" href="https://{DOMAIN}/privacy.html">\n', 1)
    return html


def render_recruit() -> str:
    """강사·영업 파트너 모집 페이지."""
    env = Environment(loader=FileSystemLoader(str(HERE / "templates")), autoescape=select_autoescape(["html"]))
    html = env.get_template("recruit.html").render(site=site_config())
    html = html.replace('"/static/', '"static/')
    if DOMAIN:
        html = html.replace("</title>\n", f'</title>\n<link rel="canonical" href="https://{DOMAIN}/recruit.html">\n', 1)
    return html


def render_404() -> str:
    env = Environment(loader=FileSystemLoader(str(HERE / "templates")), autoescape=select_autoescape(["html"]))
    return env.get_template("404.html").render()


BROCHURE_PDF = CONTENT / "brochure.pdf"
BROCHURE_HASH = CONTENT / "brochure.hash"  # 소개서를 만든 내용의 지문. 같으면 다시 만들지 않는다.
HTML_TO_PDF = HERE / "tools" / "html_to_pdf.cjs"
BROCHURE_DATE = "2026.12"
# PDF 에는 굵기별 일반 글꼴을 넣는다. 가변 글꼴을 그대로 넣으면 크로미움이 글자마다 도형으로 바꿔 파일이 커진다.
BROCHURE_WEIGHTS = (400, 500, 600, 700, 800)  # 표지의 Date 칸. 소개서 내용을 크게 바꾸면 함께 바꾼다.
ASSET_REF = re.compile(r'(?:src|href)="((?:photos|static|fonts)/[^"]+)"|url\("((?:photos|static|fonts)/[^"]+)"\)')


def _link(url: str) -> dict:
    text = unquote(url).split("://", 1)[-1].rstrip("/")
    if text.startswith("www.youtube.com"):
        text = text[4:]
    return {"url": url, "text": text}


def render_brochure() -> str:
    """회사소개서 HTML. 경로는 site_content 폴더 기준 상대 경로다 (photos/…, static/…, fonts/…)."""
    env = Environment(loader=FileSystemLoader(str(HERE / "templates")), autoescape=select_autoescape(["html"]))
    photos = json.loads((CONTENT / "photos.json").read_text("utf-8")) if (CONTENT / "photos.json").exists() else []
    stories = json.loads((CONTENT / "stories.json").read_text("utf-8")) if (CONTENT / "stories.json").exists() else []
    sys.path.insert(0, str(HERE))
    from app import build_stories

    stories = build_stories(stories, photos)
    for st in stories:
        for p in st["photos"] + st.get("works", []):
            thumb = f"photos/{p['id']}_t.jpg"
            p["src"] = thumb if (CONTENT / thumb).exists() else f"photos/{p['id']}.jpg"
    site = site_config()
    img = {k: f"static/{k.replace('_', '-')}.png" for k in ("logo_h", "logo_h_white", "logo_v_white", "symbol_white")}
    return env.get_template("brochure.html").render(
        site=site, links={k: _link(v) for k, v in site["links"].items() if v}, stories=stories, img=img,
        fonts=[{"src": f"fonts/brochure-{w}.ttf", "weight": w} for w in BROCHURE_WEIGHTS], year=BROCHURE_DATE)


def brochure_stamp(html: str) -> str:
    """소개서 HTML 과 거기 쓰인 사진·로고·글꼴, PDF 변환 도구까지 합친 지문."""
    digest = hashlib.sha256(html.encode("utf-8"))
    for m in ASSET_REF.finditer(html):
        rel = m.group(1) or m.group(2)
        src = (HERE / rel) if rel.startswith("static/") else (CONTENT / rel)
        digest.update(rel.encode() + (src.read_bytes() if src.exists() else b""))
    digest.update(HTML_TO_PDF.read_bytes())
    digest.update(FONT_SRC.read_bytes())
    return digest.hexdigest()


def brochure_fonts(html: str, folder: Path) -> None:
    """소개서에 나오는 글자만 남긴 뒤, 굵기별 일반 글꼴(brochure-400.ttf …)로 만든다."""
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.flavor = None
    font = subset.load_font(str(FONT_SRC), opts)
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(set(html) | {chr(c) for c in range(0x20, 0x7F)})))
    sub.subset(font)
    base = io.BytesIO()
    font.flavor = None
    font.save(base)
    folder.mkdir(parents=True, exist_ok=True)
    for w in BROCHURE_WEIGHTS:
        inst = instancer.instantiateVariableFont(TTFont(io.BytesIO(base.getvalue())), {"wght": w})
        inst.save(str(folder / f"brochure-{w}.ttf"))


def make_brochure() -> bool:
    """site_content/brochure.pdf 를 지금 내용으로 새로 만든다. 새로 만들었으면 True."""
    html = render_brochure()
    stamp = brochure_stamp(html)
    if BROCHURE_PDF.exists() and BROCHURE_HASH.exists() and BROCHURE_HASH.read_text().strip() == stamp:
        return False
    try:
        import fontTools  # noqa: F401
    except ImportError:
        print("fonttools 가 없어 회사소개서를 새로 만들지 못했습니다. 예전 PDF 를 그대로 씁니다.")
        return False
    node = shutil.which("node")
    if not node:
        print("node 가 없어 회사소개서를 새로 만들지 못했습니다. 예전 PDF 를 그대로 씁니다.")
        return False
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        # 사진·로고·글꼴을 찾을 수 있게 기준 주소를 site_content 로 잡는다 (static 은 따로 연결).
        (tmp / "static").symlink_to(HERE / "static", target_is_directory=True)
        (tmp / "photos").symlink_to(CONTENT / "photos", target_is_directory=True)
        brochure_fonts(html, tmp / "fonts")
        (tmp / "brochure.html").write_text(html, "utf-8")
        pdf = tmp / "brochure.pdf"
        try:
            subprocess.run([node, str(HTML_TO_PDF), str(tmp / "brochure.html"), str(pdf)],
                           check=True, timeout=180, capture_output=True, text=True)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as err:
            detail = getattr(err, "stderr", "") or ""
            print(f"회사소개서를 새로 만들지 못했습니다. 예전 PDF 를 그대로 씁니다. {detail.strip()[:300]}")
            return False
        shutil.copy(pdf, BROCHURE_PDF)
    BROCHURE_HASH.write_text(stamp + "\n", "utf-8")
    return True


def subset_font(src: Path, texts: list[str]) -> bytes:
    """페이지에 실제로 나오는 글자만 남긴 글꼴을 만든다 (2MB → 100KB 안팎).

    방문자가 문의창에 치는 글자는 휴대폰 기본 글꼴로 보이도록 입력칸 글꼴을 따로 정해 두었다.
    fonttools 가 없으면 전체 글꼴을 그대로 쓴다.
    """
    try:
        from fontTools import subset
    except ImportError:
        print("fonttools 가 없어 글꼴을 줄이지 않았습니다. pip install 'fonttools[woff]' 후 다시 만드세요.")
        return src.read_bytes()
    chars = set("".join(texts))
    chars.update(chr(c) for c in range(0x20, 0x7F))  # 영문·숫자·기호 전부
    chars.update("·…“”‘’–—→←×○●※①②③④⑤⑥⑦⑧⑨₩°")
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    font = subset.load_font(str(src), opts)
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(chars)))
    sub.subset(font)
    buf = io.BytesIO()
    subset.save_font(font, buf, opts)
    return buf.getvalue()


def _sitemap_dates(path: Path) -> dict:
    """예전 sitemap.xml 에 적힌 페이지별 마지막 수정일."""
    if not path.exists():
        return {}
    found = re.findall(r"<loc>https?://[^/]+/([^<]*)</loc><lastmod>([0-9-]+)</lastmod>", path.read_text("utf-8"))
    return dict(found)


def build(out: Path = DEFAULT_OUT) -> Path:
    if make_brochure():
        print("회사소개서를 새로 만들었습니다: site_content/brochure.pdf")
    html = render_index()
    privacy = render_privacy()
    recruit = render_recruit()
    notfound = render_404()
    out.mkdir(parents=True, exist_ok=True)
    for sub in ("static", "photos", "fonts"):
        if (out / sub).exists():
            shutil.rmtree(out / sub)
    shutil.copytree(HERE / "static", out / "static")
    if (CONTENT / "photos").exists():
        shutil.copytree(CONTENT / "photos", out / "photos")
    # 글꼴: 네 페이지에 나오는 글자만 남기고, 내용이 바뀌면 파일 이름도 바뀌게 해서 예전 글꼴이 남지 않게 한다
    font = subset_font(FONT_SRC, [html, privacy, recruit, notfound])
    font_name = f"fonts/pretendard-{hashlib.sha256(font).hexdigest()[:10]}.woff2"
    (out / "fonts").mkdir(parents=True)
    (out / font_name).write_bytes(font)
    html = html.replace(FONT_FILE, font_name)
    privacy = privacy.replace(FONT_FILE, font_name)
    recruit = recruit.replace(FONT_FILE, font_name)
    notfound = notfound.replace("/" + FONT_FILE, "/" + font_name)
    # 검색 엔진에 알릴 '마지막 수정일': 내용이 바뀐 페이지만 오늘 날짜로, 그대로면 예전 날짜를 둔다
    previous = _sitemap_dates(out / "sitemap.xml")
    pages = {"": html.encode("utf-8"), "recruit.html": recruit.encode("utf-8"), "privacy.html": privacy.encode("utf-8")}
    if BROCHURE_PDF.exists():
        pages["brochure.pdf"] = BROCHURE_PDF.read_bytes()
    lastmod = {}
    for rel, data in pages.items():
        target = out / (rel or "index.html")
        same = target.exists() and target.read_bytes() == data
        lastmod[rel] = previous.get(rel) if same and previous.get(rel) else date.today().isoformat()
        target.write_bytes(data)
    (out / "404.html").write_text(notfound, "utf-8")
    (out / ".nojekyll").write_text("", "utf-8")  # GitHub Pages 가 파일을 그대로 올리게 한다
    if DOMAIN:
        (out / "CNAME").write_text(DOMAIN + "\n", "utf-8")
        # 검색 엔진용: 어디를 읽어도 되는지(robots)와 페이지 목록(sitemap)
        (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: https://{DOMAIN}/sitemap.xml\n", "utf-8")
        rows = [("", "monthly", "1.0"), ("recruit.html", "weekly", "0.8"), ("brochure.pdf", "yearly", "0.5"), ("privacy.html", "yearly", "0.3")]
        (out / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"  <url><loc>https://{DOMAIN}/{rel}</loc><lastmod>{lastmod[rel]}</lastmod>"
                      f"<changefreq>{freq}</changefreq><priority>{prio}</priority></url>\n"
                      for rel, freq, prio in rows if rel in lastmod)
            + "</urlset>\n", "utf-8")
    return out


if __name__ == "__main__":
    target = build(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT)
    print(f"만들었습니다: {target}")
