"""서버 없이 올리는 정적 홈페이지(build_static.py) 테스트."""
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "homepage"))
spec = importlib.util.spec_from_file_location("build_static", ROOT / "homepage" / "build_static.py")
build_static = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_static)


@pytest.fixture(autouse=True)
def _no_brochure_rebuild(monkeypatch):
    # 테스트가 site_content/brochure.pdf 를 고쳐 쓰지 않게 한다. 최신인지는 아래 테스트가 따로 본다.
    monkeypatch.setattr(build_static, "make_brochure", lambda: False)


def test_static_site_posts_to_formspree_and_has_no_server_paths(tmp_path):
    out = build_static.build(tmp_path / "site")
    html = (out / "index.html").read_text("utf-8")

    assert build_static.FORM_ENDPOINT in html and "'Accept': 'application/json'" in html
    assert "/api/inquiry" not in html
    assert "_subject: '[홈페이지 문의] '" in html and "_gotcha: d._gotcha" in html
    # 서버 전용 절대 경로가 남아 있으면 GitHub Pages 의 하위 주소에서 깨진다
    for bad in ('"/static/', 'url("/static/', '"/photos/', '"/brochure.pdf', "/admin", "cdn.jsdelivr.net"):
        assert bad not in html, bad
    font = re.search(r'url\("(fonts/pretendard-[0-9a-f]{10}\.woff2)"\)', html).group(1)
    assert (out / font).stat().st_size < 300_000  # 페이지 글자만 남긴 글꼴 (원본은 2MB)
    assert f'<link rel="preload" href="{font}"' in html
    assert 'href="brochure.pdf"' in html and "회사소개서" in html

    assert (out / ".nojekyll").exists()
    assert (out / "CNAME").read_text("utf-8").strip() == "koexpert.co.kr"
    assert "Sitemap: https://koexpert.co.kr/sitemap.xml" in (out / "robots.txt").read_text("utf-8")
    assert "<loc>https://koexpert.co.kr/</loc>" in (out / "sitemap.xml").read_text("utf-8")
    assert '<link rel="canonical" href="https://koexpert.co.kr/">' in html
    assert '<meta name="naver-site-verification" content="971a57149f5ea9038df211a780fb91f557d2ebfa">' in html
    assert '<meta name="google-site-verification" content="2JvdOfg3wB9W9VD5iXJJLr4LAz-_-vdNUUpvhqZc-SY">' in html
    for rel in ("static/logo-h.png", "brochure.pdf", "404.html"):
        assert (out / rel).exists(), rel
    # 사진 목록에 있는 사진은 전부 들어 있고, 홈페이지에서 가리킨다
    for p in build_static.json.loads((build_static.CONTENT / "photos.json").read_text("utf-8")):
        assert (out / "photos" / f"{p['id']}.jpg").exists() and (out / "photos" / f"{p['id']}_t.jpg").exists()
        assert f'photos/{p["id"]}_t.jpg' in html

    # 홈페이지에 넣지 않기로 한 것들
    assert "010-9891-9450" not in html
    assert "koexpert@naver.com" in html


def test_stories_group_photos_by_class():
    html = build_static.render_index()
    assert "3. 교육 후기" in html and 'href="#gallery">교육 후기<' in html
    assert "학생 작품" in html and "학교생활기록부 기재 예시" in html
    assert "학생 얼굴, 이름, 학교 이름은 가린 뒤 올립니다" in html
    # 모든 사진이 어느 한 수업에 묶여 있다 (빠진 사진은 '그 밖의 수업 현장'으로 간다)
    assert "그 밖의 수업 현장" not in html


def test_build_stories_drops_missing_and_collects_leftovers():
    from app import build_stories

    photos = [{"id": "a"}, {"id": "b"}, {"id": "c"}]
    out = build_stories([{"title": "수업", "photos": ["a", "zz"], "works": ["b"]}, {"title": "빈 수업", "photos": ["zz"]}], photos)
    assert [s["title"] for s in out] == ["수업", "그 밖의 수업 현장"]
    assert [p["id"] for p in out[0]["photos"]] == ["a"] and [p["id"] for p in out[0]["works"]] == ["b"]
    assert [p["id"] for p in out[1]["photos"]] == ["c"]


def test_privacy_policy_page_is_published_and_linked(tmp_path):
    out = build_static.build(tmp_path / "site")
    html = (out / "index.html").read_text("utf-8")
    assert html.count('href="privacy.html"') == 2  # 문의창 동의 칸과 맨 아래
    page = (out / "privacy.html").read_text("utf-8")
    for must in ("개인정보 보호책임자", "국외 이전", "Formspree, Inc.", "Cloudflare, Inc.", "보유 및 이용 기간",
                 "권익침해 구제", "koexpert@naver.com", "시행일: 2026년 12월 6일"):
        assert must in page, must
    assert '"/static/' not in page and "010-9891-9450" not in page
    assert "privacy.html" in (out / "sitemap.xml").read_text("utf-8")


def test_share_preview_and_consistency():
    html = build_static.render_index()
    assert 'content="https://koexpert.co.kr/static/og-image.jpg"' in html and 'summary_large_image' in html
    assert (build_static.HERE / "static" / "og-image.jpg").exists()
    assert "<li>진로탐색</li>" in html and "<li>쇼호스트</li>" in html
    assert "결과보고서 · 수료증 제공" not in html and "생기부 예시 제공" in html


def test_search_title_structured_data_and_404(tmp_path):
    out = build_static.build(tmp_path / "site")
    html = (out / "index.html").read_text("utf-8")
    assert "<title>한국엑스퍼트교육원 | 부산 진로·취업·AI 교육 학교 출강</title>" in html
    data = [json.loads(s) for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
    org, website = data
    assert org["@type"] == "EducationalOrganization" and org["email"] == "koexpert@naver.com"
    assert "telephone" not in org
    # 구글 검색 결과 위에 보이는 사이트 이름
    assert website["@type"] == "WebSite" and website["name"] == "한국엑스퍼트교육원"
    assert website["url"] == "https://koexpert.co.kr/"
    page = (out / "404.html").read_text("utf-8")
    font = re.search(r'url\("(/fonts/pretendard-[0-9a-f]{10}\.woff2)"\)', page).group(1)
    assert (out / font.lstrip("/")).exists()
    assert 'href="/"' in page and 'noindex' in page and '"/static/logo-h.png"' in page
    # 작은 회색 글씨도 읽기 쉬운 진하기 (흰 바탕 대비 4.5 이상)
    assert "--ink-3: #677382;" in html
    for logo in ("logo-h.png", "logo-h-white.png", "symbol-white.png"):
        assert (out / "static" / logo).stat().st_size < 40_000, logo


def test_brochure_follows_site_content():
    html = build_static.render_brochure()
    # 홈페이지와 같은 문구: 생기부 예시, 새 태그, 교육 후기 수업
    assert html.count("학교생활기록부 기재 예시") >= 3 and "생활기록부 기재 예시를 드립니다" in html
    assert "<li>진로탐색</li>" in html and "<li>쇼호스트</li>" in html
    for st in json.loads((build_static.CONTENT / "stories.json").read_text("utf-8")):
        assert st["title"] in html, st["title"]
    assert "5. 교육 후기" in html and "5. 활동 사진" not in html
    assert "학생 얼굴, 이름, 학교 이름은 가렸습니다." in html
    assert "www.gangsaitda.com" in html
    assert "010-" not in html  # 교육원 전화번호는 싣지 않는다
    # 사진은 작은 사본을 써서 PDF 를 가볍게 한다
    for src in re.findall(r'src="(photos/[^"]+)"', html):
        assert src.endswith("_t.jpg"), src
        assert (build_static.CONTENT / src).exists(), src


def test_committed_brochure_pdf_is_up_to_date():
    # 템플릿·사진·문구를 바꾸고 build_static.py 를 다시 돌리지 않았으면 여기서 걸린다
    stamp = build_static.brochure_stamp(build_static.render_brochure())
    assert build_static.BROCHURE_HASH.read_text().strip() == stamp
    pdf = build_static.BROCHURE_PDF.read_bytes()
    assert pdf.startswith(b"%PDF") and len(pdf) < 3_000_000


def test_keyboard_focus_is_visible(tmp_path):
    out = build_static.build(tmp_path / "site")
    for name in ("index.html", "privacy.html", "404.html"):
        html = (out / name).read_text("utf-8")
        assert re.search(r":focus-visible \{ outline: 3px solid", html), name


def test_blog_link_is_easy_to_find(tmp_path):
    out = build_static.build(tmp_path / "site")
    html = (out / "index.html").read_text("utf-8")
    blog = build_static.site_config()["links"]["blog"]
    assert html.count(f'href="{blog}"') >= 3  # 교육 후기 아래 버튼, 바로 연락하기, 맨 아래
    assert "네이버 블로그에서 수업 후기 더 보기" in html
    assert "min-height: 44px" in html  # 휴대폰에서 누르기 쉬운 크기


def test_sitemap_has_lastmod_and_keeps_it_when_nothing_changed(tmp_path):
    out = build_static.build(tmp_path / "site")
    first = (out / "sitemap.xml").read_text("utf-8")
    assert first.count("<lastmod>") == 4
    (out / "sitemap.xml").write_text(re.sub(r"<lastmod>[0-9-]+</lastmod>", "<lastmod>2026-01-01</lastmod>", first), "utf-8")
    again = build_static.build(out)
    assert (again / "sitemap.xml").read_text("utf-8").count("<lastmod>2026-01-01</lastmod>") == 4


def test_brochure_pdf_uses_real_fonts_and_is_light():
    pdf = build_static.BROCHURE_PDF.read_bytes()
    assert len(pdf) < 1_600_000
    assert b"/Type3" not in pdf  # 가변 글꼴이 글자마다 도형으로 바뀌면 파일이 커진다
