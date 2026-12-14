"""김민정 포트폴리오 정적 사이트 빌드 스크립트.

사용법:  python3 build.py
결과물:  docs/ 폴더 (GitHub Pages에서 /docs 로 바로 배포 가능)

- 사이트 정보, 경력, 프로젝트 목록은 이 파일의 데이터에서 고치면 됩니다.
- 업무 상세 본문은 content/work/<slug>.html, 프로젝트 상세 본문은 content/projects/<slug>.html 에서 고치면 됩니다.
"""
import hashlib
import html
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
# CSS·JS가 바뀌면 주소 뒤 번호도 바뀌어 브라우저가 예전 파일을 쓰지 않음
VER = hashlib.md5(b"".join((ROOT / "assets" / f).read_bytes() for f in ("style.css", "site.js"))).hexdigest()[:8]

SITE = {
    "name": "김민정",
    "title": "김민정 | 그로스 마케터 포트폴리오",
    "description": "콘텐츠 기획부터 Paid Ads, CRM, 리서치까지. 데이터로 고객의 다음 행동을 설계하는 마케터 김민정의 포트폴리오입니다.",
    "email": "yoko02020202@naver.com",
    "instagram": "https://www.instagram.com/sty4to30/",
    "blog": "https://blog.naver.com/sty0430",
}

# ---------------------------------------------------------------- 경력
COMPANIES = [
    {
        "name": "카카오페이손해보험",
        "accent": "purple",
        "team": "그로스마케팅2팀",
        "period": "2026.03 – 2026.09",
        "intro": "휴대폰 · 자녀 · 해외여행 보험 상품의 마케팅을 담당했습니다. CRM 메시지 기획부터 광고 성과 분석, 인플루언서 협업까지 타깃과 매체별 성과를 바탕으로 전략을 세우고 실행했습니다.",
        "work": [
            ("kpi-crm", "💬", "CRM 메시지 운영", "타깃 세분화와 A/B 테스트로 휴대폰·자녀보험 전환 개선"),
            ("kpi-influencer", "💃🏻", "인플루언서 협업", "208만 조회 협업 콘텐츠를 광고·CRM으로 확장"),
            ("kpi-research", "🗒️", "리서치 & 마케팅 인사이트", "시장·소비자·경쟁사 리서치로 타깃 전략 도출"),
            ("kpi-voc", "👁️", "VOC 모니터링", "반복되는 고객 목소리에서 상품 개선 기회 발견"),
            ("kpi-viral", "🗣️", "커뮤니티 바이럴 운영", "해외장기체류·휴대폰·자녀보험 커뮤니티 바이럴과 전환 기여 검증"),
        ],
    },
    {
        "name": "필라이즈",
        "accent": "green",
        "team": "글로벌 그로스마케팅팀",
        "period": "2025.12 – 2026.03",
        "intro": "국내 초개인화 영양 관리 플랫폼 ‘필라이즈’와 북미 타깃 AI 식단 관리 앱 ‘mealo’의 마케팅을 담당했습니다.",
        "work": [
            ("pilyze-paid-ads", "📱", "퍼포먼스 광고", "가설 기반 소재 기획과 CPA 기준의 유지·중단·확장 판단"),
        ],
    },
    {
        "name": "카카오벤처스",
        "accent": "orange",
        "team": "커뮤니케이션팀",
        "period": "2024.07 – 2025.01",
        "intro": "포트폴리오사와 자사를 위한 브랜딩 콘텐츠를 기획·제작하고, SNS를 운영하며 데이터를 기반으로 콘텐츠를 디벨롭했습니다.",
        "work": [
            ("kv-branding", "💟", "브랜딩 콘텐츠", "SNS·브런치·유튜브 채널의 브랜딩 콘텐츠 기획과 제작"),
            ("kv-writing", "🔏", "신규 브런치 시리즈 ‘VC와 친해지기’", "예비 창업가 대상 브런치 시리즈 기획과 인터뷰·초안 작성"),
        ],
    },
]

# ---------------------------------------------------------------- 프로젝트 (노션 '참여 프로젝트' DB + 각 상세 페이지)
# slug, 기간, 이름, 구분, 수상, 팀원수, 기여도, 역할, 한 줄 소개
PROJECTS = [
    ("lina", "2025.12 – 2026.01", "라이나생명 2025 청년일경험 프로그램", "대외활동", "DIGITAL INNOVATOR", 3, 40, "프로젝트 리더 · 기획 전반과 제안서 제작, ‘라이나라이브’ 전담, 최종 발표", "상담 공백을 메워 체결률을 높이는 클릭투콜 전략"),
    ("apr", "2023.08", "APR 뷰티 마케팅 공모전", "공모전", "입상", 4, 30, "기획안 디자인 총괄, 인사이트 도출과 전략 기획 참여", "메디큐브의 Z세대 인지도 확장 전략"),
    ("banksalad", "2023.08", "뱅크샐러드 서비스기획 산학협력", "산학협력", "최우수상", 5, 30, "전략 기획 아이데이션 참여, 기획안 디자인 총괄, 최종 발표", "할인쿠폰에 게이미피케이션을 더한 ‘샐러드 키우기’"),
    ("peacock", "2023.02", "피코크 신제품 마케팅기획 산학협력", "산학협력", "우수상", 3, 30, "상황 분석과 IMC 전략 아이데이션 참여, 최종 발표", "냉동 생지를 꾸며 먹는 디저트로, ‘크꾸’ 캠페인"),
    ("parable", "2023.01", "연합학술제 × 패러블 엔터테인먼트", "연합학술제", "대상", 5, 20, "콘텐츠 기획 및 기획안 제작 참여", "스포티파이 신규 유튜브 채널 ‘SFY’"),
]

def exp_link(slug, root="", anchor=""):
    """경험 하나가 들어 있는 페이지 주소 (세부 항목 페이지 + 해당 경험 위치)"""
    sid = next(sid for _, _, subs in TOC for sid, _, slugs in subs if slug in slugs)
    return f"{root}experience/{sid}.html#{anchor or slug}"


# 홈 'Work' 카드 3장: (회사 이름, 이미지, 카드 제목, 연결할 경험 slug, 페이지 안 위치) — 이미지는 assets/img/ 파일명만 바꾸면 교체됨
HOME_WORK = [
    ("카카오페이손해보험", "home-kpi", "휴대폰보험 프로모션, 전년 동기 대비 매출 2.7배", "kpi-crm", "crm-promo"),
    ("카카오벤처스", "home-kv", "CVC 브랜딩 캠페인, ‘투자받고 싶은 CVC’ 1위", "kv-branding", ""),
    ("필라이즈", "home-pillyze", "북미 퍼포먼스 광고, 첫 유료 전환 확보", "pilyze-paid-ads", ""),
]

# 업무 카드에 쓸 대표 이미지 (없으면 글자 타일로 표시)
WORK_COVER = {
    "kpi-crm": "kpi-crm1", "kpi-influencer": "kpi-its1",
    "pilyze-paid-ads": "pz-ads1", "pilyze-ad-analysis": "pz-an1",
    "kv-sns": "kv-sns-1", "kv-new-content": "kv-nc-plan", "kv-support": "kv-mk1",
}

# ---------------------------------------------------------------- 경험 분야 (About me 왼쪽 목차 = Experience 페이지 구성)
# (분야 id, 영문 이름, [(세부 id, 한글 이름, [업무·프로젝트 slug, ...]), ...])
TOC = [
    ("growth", "Growth Marketing", [
        ("ad-creative", "퍼포먼스 광고", ["pilyze-paid-ads"]),
        ("crm", "CRM 캠페인", ["kpi-crm"]),
    ]),
    ("insight", "Consumer Insight", [
        ("research", "시장·소비자 리서치", ["kpi-research"]),
        ("voc", "VOC 모니터링·분석", ["kpi-voc"]),
    ]),
    ("influencer", "Influencer Marketing", [
        ("influencer-kr", "인플루언서 협업", ["kpi-influencer"]),
    ]),
    ("contents", "Content Marketing", [
        ("viral", "커뮤니티 바이럴", ["kpi-viral"]),
        ("youtube", "신규 유튜브 채널 전략", ["parable"]),
    ]),
    ("brand", "Branding", [
        ("brand-content", "브랜딩 콘텐츠", ["kv-branding"]),
        ("writing", "글쓰기 및 에디팅", ["kv-writing"]),
    ]),
    ("strategy", "Marketing Strategy", [
        ("imc-peacock", "신제품 IMC 캠페인", ["peacock"]),
        ("imc-apr", "브랜드 인지도 향상 캠페인", ["apr"]),
    ]),
    ("service", "Service Planning", [
        ("service-banksalad", "대출비교서비스 게이미피케이션 기획", ["banksalad"]),
        ("tm", "TM 채널 이탈률 감소 전략 제안", ["lina"]),
    ]),
]
# 목차를 바꾸며 없어진 페이지 주소 → 새 주소 (예전 링크·즐겨찾기로 들어와도 열리도록)
OLD_SUBS = {"influencer-us": "influencer-kr", "meta-ads": "ad-creative",
    "brand-sns": "brand-content", "brand-youtube": "brand-content", "brand-recruit": "brand-content",
    "brand-proposal": "brand-content", "content-series": "writing",
    "imc": "imc-peacock", "imc-frank": "imc-peacock", "imc-dca": "imc-peacock", "service-proposal": "service-banksalad",
    "imc-maglab": "imc-peacock", "service-hanwha": "service-banksalad",
}

# 직무별 버전에서 목차에 숨길 세부 항목 (페이지는 만들어 두어 링크는 살아 있음)
HIDE = set()

# 경험마다 상단에 보여줄 역할과 핵심 성과: slug → ([역할], [(핵심 수치, 설명, 보조 설명)])
# 절대 매출액·광고비·CPA 금액은 쓰지 않고 상대적 성과만 표기
META = {
    "pilyze-paid-ads": (
        ["USP 정리와 컨셉별 목적·가설·메시지 설계",
         "이미지·영상 광고 소재 기획·제작 (인플루언서 협업 영상 재가공, AI 생성 영상)",
         "Meta·Google Ads 소재별 성과 추적과 유지·중단·확장 제안"],
        [("최초", "퍼포먼스 광고를 통한 유료 전환 유저 발생", ""),
         ("1월 2주차", "CPA(Trial 기준) 목표 조기 달성", "목표 기한 1/31"),
         ("500건+", "앱 설치", "단일 캠페인으로 달성")]),
    "kpi-crm": (
        ["타깃별 메시지 소구점 기획과 A/B 테스트 설계",
         "카카오 모먼트·GA4로 발송 성과와 퍼널 분석, 저효율 소재 교체와 고효율 타깃·메시지 확대",
         "상품 페이지 유입 후 미가입 고객 대상 행동 기반 리타겟팅 캠페인 운영"],
        [("2.7배", "휴대폰보험 프로모션 매출 성장에 기여", "전년 동기 대비"),
         ("약 41%", "초중학생보험 체결 중 CRM 기여\n(8/12~24)", "전체 14개 B2C 채널 중 체결 수 1위"),
         ("일 최고 체결", "휴대폰보험 프로모션 기간 중\nCRM 채널 일 최고 체결수 달성", "")]),
    "kpi-research": (
        ["시장·소비자·자사 고객·경쟁사 리서치",
         "초중학생보험 고객 서베이 문항·응답 구조 설계와 분석",
         "리서치 결과를 마케팅 전략으로 연결"],
        []),
    "kpi-voc": (
        ["네이버 카페·스레드·네이버 블로그 등 타깃 채널의 휴대폰·자녀·해외여행 보험 VOC 매일 모니터링",
         "모니터링 의견 시트 기록·분류와 팀 내 정리·공유",
         "반복되는 의견을 근거로 유관부서에 개선 제안"],
        []),
    "kpi-influencer": (
        ["협업 미팅 참여, 콘텐츠 기획안 검토와 휴대폰보험 핵심 메시지 의견 제시",
         "협업 콘텐츠를 활용한 Meta 광고 소재 기획·제작",
         "협업 콘텐츠 기반 CRM 메시지 기획·제작·발송"],
        [("208만", "협업 유튜브 콘텐츠 조회수", "2026.08.22 기준"),
         ("17.83%", "협업 콘텐츠 활용 CRM 클릭률", ""),
         ("2위", "Meta 배너 소재 클릭률·체결률", "10개 소재 중")]),
    "kpi-viral": (
        ["맘카페 지역별 커뮤니티 특성에 맞춘 정보성 바이럴 시나리오 기획",
         "리서치 기반 원고 방향 설정, 바이럴 대행사 3곳의 원고·일정 조율과 집행 관리",
         "콘텐츠 반응 분석, 체결·검색량 데이터와 연결한 기여 검증"],
        [("약 32%↑", "해외장기체류보험 일 체결\n(최고 반응 콘텐츠 확산일)", "캠페인 기간 일평균 대비"),
         ("약 4배", "해외장기체류보험 관련 검색량", "5월 대비 8월"),
         ("11.2만", "해외장기체류보험 바이럴 누적 조회", "")]),
    "kv-branding": (
        ["주간 스타트업 뉴스 기사 선정, 카드뉴스·브런치 제작",
         "비즈니스 팁 숏폼 제작, KV Podcast 11·12화 촬영·편집",
         "패밀리 인터뷰 기획안 제작과 촬영 보조"],
        [("1위", "창업자가 가장 선호하는 CVC", "스타트업 트렌드 리포트 2024 (스타트업얼라이언스·오픈서베이)"),
         ("최대 3배", "썸네일 개선 콘텐츠의 좋아요 수", "평균 콘텐츠 대비"),
         ("시리즈 최고", "담당 팟캐스트 회차 조회수", "")]),
    "kv-writing": (
        ["‘VC와 친해지기’ 시리즈 기획, 자료 수집, 구성원 인터뷰, 초안 작성"],
        []),
}
# slug → (분야 id, 영문 이름) — 상세 페이지 상단 링크에 씀
CATEGORY_OF = {slug: (cid, name) for cid, name, subs in TOC for _, _, slugs in subs for slug in slugs}
# slug → (세부 항목 id, 한글 이름) — 상세 페이지 목차에서 지금 항목 표시
SUB_OF = {slug: (sid, label) for _, _, subs in TOC for sid, label, slugs in subs for slug in slugs}

# ---------------------------------------------------------------- 소개 페이지
ABOUT_INTRO = [
    "소비자의 반응을 발견하고, 콘텐츠와 마케팅 캠페인으로 연결해 성과를 만듭니다. 소비자 조사와 VOC 분석을 통해 인사이트를 찾고, 이를 바탕으로 콘텐츠와 카피를 기획하며 퍼포먼스 광고와 CRM 캠페인을 운영합니다.",
    "금융·보험, 헬스케어 등 다양한 산업에서 콘텐츠 마케팅, 퍼포먼스 광고, CRM을 경험했습니다.\n새로운 산업과 제품을 빠르게 이해하고, 고객의 관심이 실제 행동과 전환으로 이어지는 과정을 고민합니다.",
]
ABOUT_PROFILE = {
    "name": "김민정 (Minjung Kim)",
    "email": "yoko02020202@naver.com",
    "phone": "010-9394-8705",
}
# (역량, 설명)
STRENGTHS = [
    ("소비자 인사이트 발굴 및 분석", "설문조사, VOC, 검색 데이터와 고객 반응을 분석해 마케팅 기회와 타깃을 발견하는 역량"),
    ("콘텐츠 및 캠페인 기획·실행", "소비자 특성에 맞는 메시지와 광고 소재를 기획하고, 콘텐츠부터 캠페인 운영까지 연결하는 역량"),
    ("데이터 기반 성과 개선", "GA4 등 분석 도구를 활용해 광고와 CRM의 유입·클릭·전환 흐름을 측정하고 개선하는 역량"),
]
# 주요 성과 — 마케팅 업무 영역별: (영문 영역, [(핵심 수치, 결과 설명, 회사, 다이어그램, (연결할 경험 slug, 페이지 안 위치))])
# 다이어그램: x=이전 대비 배수 막대, down=절감률 막대, rate=비율 원형, count=건수 점(1점=50건), first=0→1
# 절대 매출액·광고비·CPA 금액은 쓰지 않고 상대적 성과만 표기
RESULTS_LEAD = "소비자의 반응을 분석해 기회를 발견하고, 적합한 콘텐츠와 캠페인을 실행하며, 데이터로 성과를 개선합니다."
RESULTS = [
    ("CRM & Campaign", [
        ("매출 2.7배", "휴대폰보험 프로모션에서 전년 동기 대비 매출 성장에 기여", "카카오페이손해보험", ("x", 2.7, "전년", "올해"), ("kpi-crm", "crm-promo")),
        ("CPA 약 30%↓", "시즌성 CRM 캠페인 개선으로 기존 캠페인 대비 절감", "카카오페이손해보험", ("down", 30), ("kpi-crm", "")),
        ("CTR 17%+", "고객 세그먼트별 메시지 최적화로 CRM 메시지 클릭률 달성", "카카오페이손해보험", ("rate", 17), ("kpi-crm", "")),
    ]),
    ("Performance Marketing", [
        ("첫 유료 결제", "광고 운영 초기부터 합류해, 기존에 없던 광고 유입 기반 유료 결제 성과를 처음 만듦", "Pillyze", ("first", "광고 유입 유료 결제"), ("pilyze-paid-ads", "")),
        ("CPA 약 30%↓", "광고 타깃 세분화와 소재 A/B 테스트로 기존 대비 절감", "Pillyze", ("down", 30), ("pilyze-paid-ads", "")),
        ("앱 설치 500+", "K-pop 콘텐츠를 활용한 단일 광고 캠페인으로 확보", "Pillyze", ("count", 500), ("pilyze-paid-ads", "")),
    ]),
    ("Content Marketing", [
        ("조회수 3.6배", "스타트업·테크 콘텐츠 기획으로 평균 콘텐츠 조회수 대비 기록", "카카오벤처스", ("x", 3.6), ("kv-branding", "")),
        ("신규 시리즈 런칭", "예비 창업가 대상 브런치 시리즈 ‘VC와 친해지기’를 기획·발행해, 평소 드물던 댓글 반응과 사내외 긍정적 평가를 얻음", "카카오벤처스", ("first", "신규 브런치 시리즈"), ("kv-writing", "")),
    ]),
]
# (기간, 회사 / 팀, 설명)
ABOUT_EXPERIENCE = [
    ("2026.03 – 2026.09", "카카오페이손해보험", "그로스마케팅2팀",
     "보험 상품의 고객 유입과 전환을 높이기 위한 CRM 캠페인 기획 및 운영. 소비자 설문조사와 VOC 분석을 통해 타깃 및 메시지 인사이트를 발굴하고, GA4 기반 전환 퍼널 분석과 캠페인 성과 개선 수행. 휴대폰보험 프로모션의 시기별·타깃별 CRM 전략 기획 및 운영."),
    ("2025.12 – 2026.03", "Pillyze (mealo)", "글로벌 그로스마케팅팀",
     "북미 시장 대상 헬스케어 앱의 퍼포먼스 광고 및 글로벌 마케팅 운영. Meta 광고 캠페인과 소재 A/B 테스트, 타깃 세분화를 통한 광고 효율 개선. Amplitude, Meta ads 등 분석 도구를 활용해 사용자 유입부터 온보딩까지의 이탈 구간을 분석하고 콘텐츠 및 광고 전략 개선."),
    ("2024.07 – 2025.01", "카카오벤처스", "커뮤니케이션팀",
     "스타트업 및 투자 포트폴리오 관련 콘텐츠 기획·제작. Weekly Startup News를 비롯해 투자사와 포트폴리오 기업의 소식을 유튜브, 인스타그램과 같은 SNS 및 브런치 콘텐츠로 제작. IT·테크 트렌드 및 SEO를 반영해 콘텐츠 제목과 썸네일 기획, 창업자 대상 설문조사 및 커뮤니케이션 업무 수행."),
]

ACTIVITIES = [
    ("25.11 – 26.01", "라이나생명 2025 청년일경험 프로그램"),
    ("23.12 – 24.05", "서강대 한국어교육원 한국어도우미 (요르단·헝가리)"),
    ("22.09 – 23.08", "서강대 마케팅 학회 M.A.R.T. 38기 (Contents Manager)"),
    ("22.08 – 22.11", "커리어잇 마케팅 서포터즈 1기"),
    ("22.08 – 22.10", "베이커리어 서포터즈 3기"),
    ("22.03 – 22.07", "글로벌한국학 포럼 디자인 팀원"),
    ("22.03 – 22.06", "서강챈스 교육봉사"),
    ("20.03 – 20.12", "로타랙트 봉사동아리"),
]

EDUCATION = [
    ("2022.03 – 2026.08", "서강대학교 글로벌한국학과 (편입) · 3.82/4.5"),
    ("2020.03 – 2022.02", "인천대학교 패션산업학과 (중퇴) · 4.19/4.5"),
]

CERTS = [
    ("2026.08", "ADsP"),
    ("2025.12", "GA4"),
    ("2025.02", "OPIc IH"),
    ("2024.02", "HSK 5급"),
    ("2023.06", "컴퓨터활용능력 2급"),
    ("2022.03", "GTQ 1급"),
    ("2021.07", "GTQi 1급"),
]

SKILLS = [
    ("PowerPoint", "발표 자료, 제안서 구성 및 디자인"),
    ("Notion", "프로젝트 관리, 문서 정리, 업무 템플릿 제작"),
    ("Figma", "카드뉴스, Paid Ads 이미지 제작"),
    ("Photoshop · Illustrator", "GTQ·GTQi 1급 · 편집, 합성, 굿즈 제작"),
    ("Premiere Pro", "컷편집, 자막, 숏폼 제작"),
    ("Word · Excel", "문서 편집, 함수·차트 (컴활 2급)"),
]

# ---------------------------------------------------------------- 템플릿
e = html.escape

NAV = [("about", "About me", "about.html"), ("work", "Experience", f"experience/{TOC[0][2][0][0]}.html")]

IG_ICON = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.5" cy="6.5" r="1.2" fill="currentColor"/></svg>'


def page(title, body, root="", description=None, active="", home=False, footer=True):
    desc = e(description or SITE["description"])
    nav = "".join(
        f'<a href="{root}{href}"{" class=\"on\"" if key == active else ""}>{label}</a>'
        for key, label, href in NAV
    )
    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex, nofollow"><!-- 검색엔진에 노출하지 않음: 링크를 아는 사람만 들어오게 -->
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://minjungkim-betykim.github.io/assets/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='24' fill='%230a0a0a'/><text x='50' y='68' font-size='52' text-anchor='middle' fill='white' font-family='sans-serif' font-weight='800'>m<tspan fill='%23888' font-weight='300'>/</tspan></text></svg>">
<script>(function(d){{d.classList.add("js");if(/^((?!chrome|chromium|crios|fxios|edg|android).)*safari/i.test(navigator.userAgent))d.classList.add("safari")}})(document.documentElement)</script>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="{root}assets/style.css?v={VER}">
</head>
<body class="{"home" if home else ""}">
<header class="top">
  <a class="logo" href="{root}index.html" aria-label="김민정 홈">minjung<i>/</i>kim</a>
  <nav>{nav}<a class="pill" href="{"#contact" if footer else root + "about.html#contact"}">연락하기</a></nav>
</header>
{body}
{FOOTER.replace("<!--PDF-->", f'<li><a class="main" href="assets/files/{SITE["pdf"]}" target="_blank" rel="noopener">PDF 포트폴리오 보기 <small>새 탭에서 열기</small></a></li>' if SITE.get("pdf") else "") if footer else MINI_FOOTER}
<script src="{root}assets/site.js?v={VER}"></script>
</body>
</html>
"""
    # 이미지 디코딩을 스크롤과 분리 (사파리 버벅임 완화)
    return re.sub(r'<img (?![^>]*decoding=)', '<img decoding="async" ', html)


FOOTER = f"""<footer class="foot" id="contact" data-theme="dark" data-snap>
  <p class="kicker">Contact</p>
  <p class="big">다음 성장의 답도,<br><span>고객의 행동에서 함께 찾고 싶습니다.</span></p>
  <ul class="links">
    <li><a class="main" href="mailto:{SITE['email']}">메일 보내기 <small>{SITE['email']}</small></a></li>
    <li><a class="main" href="sms:{ABOUT_PROFILE['phone'].replace('-', '')}">문자 보내기 <small>{ABOUT_PROFILE['phone']}</small></a></li>
    <!--PDF-->
  </ul>
  <p class="copy">© 2026 {SITE['name']} · 이 블로그는 PC 화면에 최적화되어 있습니다.</p>
</footer>"""


# Experience 페이지 맨 아래: 맨 위로 가기 + 한 줄 서명
MINI_FOOTER = """<footer class="mini-foot">
  <a class="to-top" href="#">Back to Top</a>
  <p>Portfolio of Minjung Kim</p>
</footer>"""


# 홈 가운데 문단: ([줄, ...], 아래 한 줄) — 마지막 줄은 굵게
WORDS = (["궁금한 건 그냥 넘기지 못합니다.", "왜 멈췄는지, 왜 떠났는지.", "답이 나올 때까지 데이터를 열고, 고치고, 다시 봅니다."],
         "광고를 돌릴 때도, CRM을 운영할 때도, 콘텐츠를 만들 때도 일하는 방식은 같았습니다.")


def all_work():
    for c in COMPANIES:
        for w in c["work"]:
            yield c, w


def render_index():
    period = {c["name"]: c["period"] for c in COMPANIES}
    team = {c["name"]: c["team"].split(" · ")[0] for c in COMPANIES}
    def card(name, img, title, link, anchor, cover=None, head=None, tag=None):
        href = exp_link(link, anchor=anchor)
        src = img if img.startswith("http") else f"assets/img/{img}.jpg"
        if cover:  # 이미지 + 통일 필터 + 키워드 커버 → 제목 → 한 줄 설명 → 태그
            kicker, word, tone = cover
            bg = f'<img src="{src}" alt="" decoding="async">' if img else ""
            return (f'<a class="wk wk-c" href="{href}"><span class="media cover{" has-img" if img else ""} tone-{tone}">'
                    f'{bg}<em>{e(kicker)}</em><span class="cv-word">{e(word)}</span></span>'
                    f'<strong>{e(head)}</strong><p class="wk-desc">{e(title)}</p>'
                    f'<span class="wk-tag">{e(tag)}<time>{e(period[name])}</time></span></a>')
        src = img if img.startswith("http") else f"assets/img/{img}.jpg"
        return (f'<a class="wk" href="{href}"><span class="media"><img src="{src}" alt="" decoding="async"></span>'
                f'<strong>{e(title)}</strong><span class="wk-meta"><b>{e(name)}</b> {e(team[name])}<time>{e(period[name])}</time></span></a>')
    work_cards = "".join(card(*w) for w in HOME_WORK)
    lines, words_tail = SITE.get("words", WORDS)
    words = "".join(f'<span class="line{" strong" if k == len(lines) - 1 else ""}">{e(x)}</span>' for k, x in enumerate(lines))
    cursor = ('<div class="cur-x" aria-hidden="true"><div class="cur-y"><div class="cur">'
              '<svg viewBox="0 0 26 26"><path d="M4 2.6v18.6l5-4.6 3.2 7 3-1.4-3.1-6.8 6.8-.4z" fill="#0a0a0a" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>'
              '<b>Minjung</b></div></div></div>')
    body = f"""
<main>
<section class="hero" data-snap>
  <h1><span class="ln">답은 늘</span><span class="ln"><span class="sel">고객의 행동 안</span>에</span><span class="ln">있다고 믿습니다.</span></h1>
  {cursor}
  <div class="hero-foot">
    <p class="pc-note">이 블로그는 PC 화면에 최적화되어 있습니다.</p>
    <span class="scroll-cue">Scroll <i></i></span>
  </div>
</section>

<section class="teaser" data-theme="dark" data-snap>
  <p class="label">{e(SITE.get("teaser_label", "About this blog"))}</p>
  <h2 class="lt-anim">{e(SITE.get("teaser", "Growth lives in behavior."))}</h2>
</section>

<section class="words" data-theme="dark" data-snap>
  <p class="words-text">{words}</p>
  <p class="words-tail">{e(words_tail)}</p>
</section>

<section class="works" data-snap>
  <div class="works-head">
    <h2>Work</h2>
    <a class="explore" href="experience/{TOC[0][2][0][0]}.html">Explore</a>
  </div>
  <div class="works-grid">{work_cards}</div>
</section>
</main>
"""
    return page(SITE["title"], body, home=True)


def toc_html(current=None):
    """왼쪽 목차: 영문 분야(굵게) + 한글 세부 항목(얇게). 누르면 그 항목 페이지로 바로 이동 (experience/ 안에서 씀)"""
    out = []
    for cid, name, subs in TOC:
        subs = [x for x in subs if x[0] not in HIDE]
        if not subs:
            continue
        items = "".join(
            f'<li><a href="{sid}.html"{" class=\"on\"" if sid == current else ""}>{e(label)}</a></li>'
            for sid, label, _ in subs
        )
        if len(subs) == 1:  # 세부 항목이 하나뿐이면 분야 이름만 두고, 누르면 바로 그 페이지로
            on = ' on' if subs[0][0] == current else ''
            out.append(f'<div class="toc-g"><a class="toc-h{on}" href="{subs[0][0]}.html">{e(name)}</a></div>')
            continue
        out.append(f'<div class="toc-g"><a class="toc-h" href="{subs[0][0]}.html">{e(name)}</a><ul>{items}</ul></div>')
    return f'<aside class="toc"><nav aria-label="마케팅 활동 목차">{"".join(out)}</nav></aside>'


def exp_label(slug):
    """경험 slug → 왼쪽 목차에 쓰는 이름"""
    return next(label for _, _, subs in TOC for _, label, slugs in subs if slug in slugs)


def viz_html(v):
    """About 주요 성과 카드의 작은 다이어그램 (화면에 들어오면 움직임)"""
    kind = v[0]
    if kind == "x":
        n = v[1]
        return (f'<div class="vz vz-bars"><p><em>{e(v[2]) if len(v) > 2 else "이전"}</em><i style="--w:{100 / n:.1f}%"></i><s>1</s></p>'
                f'<p class="on"><em>{e(v[3]) if len(v) > 3 else "이후"}</em><i style="--w:100%"></i><s>{n:g}배</s></p></div>')
    if kind == "down":
        n = v[1]
        return (f'<div class="vz vz-bars"><p><em>기존</em><i style="--w:100%"></i><s>100</s></p>'
                f'<p class="on"><em>개선</em><i style="--w:{100 - n}%"></i><s>−{n}%</s></p></div>')
    if kind == "rate":
        n = v[1]
        return (f'<div class="vz vz-rate"><svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="16" pathLength="100"/>'
                f'<circle class="fg" cx="20" cy="20" r="16" pathLength="100" style="--p:{n}"/></svg><s>{n}%</s></div>')
    if kind == "count":
        n = v[1]
        dots = "".join(f'<i style="--j:{j}"></i>' for j in range(n // 50))
        return f'<div class="vz vz-dots"><div>{dots}</div><s>● 1개 = 50건</s></div>'
    if kind == "first":
        return f'<div class="vz vz-first"><s>0</s><i></i><b>1</b><em>{e(v[1])}</em></div>'
    return ""


def render_about():
    pad = '<div class="vz" aria-hidden="true"></div>'  # 그래픽 없는 카드도 옆 카드와 글자 높이 맞춤
    P = ABOUT_PROFILE
    intro = "".join(f"<p>{e(t).replace(chr(10), '<br>')}</p>" for t in ABOUT_INTRO)
    results = "".join(
        f'<div class="ab-res"><h3><i>{i:02d}</i>{e(kind)}</h3>'
        + '<p class="ab-go">' + "".join(f'<a href="{exp_link(sl)}">{e(exp_label(sl))} →</a>' for sl in dict.fromkeys(x[4][0] for x in items)) + '</p><ul>'
        + "".join(f'<li><b>{e(n)}</b>{"" if SITE.get("simple_results") else (viz_html(v) or (pad if any(viz_html(x[3]) for x in items) else ""))}<span>{e(t).replace(chr(10), "<br>")}</span></li>' for n, t, c, v, _ in items)
        + "</ul></div>"
        for i, (kind, items) in enumerate(RESULTS, 1)
    )
    strengths = "".join(
        f'<li style="--k:{i}"><i>{i + 1:02d}</i><b>{e(t)}</b><span>{e(d)}</span></li>' for i, (t, d) in enumerate(STRENGTHS)
    )
    exp = "".join(
        f'<li><time>{e(d)}</time><div><h3>{e(c)}<span> / {e(t)}</span></h3><p>{e(x)}</p></div></li>'
        for d, c, t, x in ABOUT_EXPERIENCE
    )
    tel = P["phone"].replace("-", "")
    pdf_link = f'<a class="ab-pdf" href="assets/files/{SITE["pdf"]}" target="_blank" rel="noopener">PDF 포트폴리오 보기 →</a>' if SITE.get("pdf") else ""
    body = f"""
<main class="about">
  <h1 class="page-title flush">About me</h1>

  <section class="ab-intro">
    <div class="ab-text">{intro}</div>
    <div class="ab-profile">
      <strong>{e(P['name'])}</strong>
      <a href="mailto:{P['email']}">{e(P['email'])}</a>
      <a href="tel:{tel}">{e(P['phone'])}</a>
    </div>
  </section>

  <section class="ab-sec"><h2>Core Skills</h2><ol class="ab-strengths ab-flow">{strengths}</ol></section>
  <section class="ab-sec"><h2>Key Results</h2><p class="ab-lead">{e(RESULTS_LEAD)}</p><div class="ab-results{" simple" if SITE.get("simple_results") else ""}">{results}</div></section>
  <section class="ab-sec"><h2>Experience</h2><ul class="ab-exp">{exp}</ul></section>
</main>
"""
    return page(f"About me | {SITE['name']}", body, active="about")


def experience_items():
    """slug → 경험 한 건의 머리말·본문 정보"""
    out = {}
    for c in COMPANIES:
        for slug, emo, title, summary in c["work"]:
            roles, results = META.get(slug, ([], []))
            out[slug] = dict(title=title, lead=summary, info=[c["name"], c["team"], c["period"]], cover=None,
                             roles=roles, results=results,
                             body=(ROOT / "content" / "work" / f"{slug}.html").read_text(encoding="utf-8"))
    for slug, period, name, kind, award, team, contrib, role, lead in PROJECTS:
        body = (ROOT / "content" / "projects" / f"{slug}.html").read_text(encoding="utf-8")
        out[slug] = dict(title=name, lead=lead, info=[name, kind, period], cover=f"../assets/img/pj-{slug}.jpg",
                         roles=[], results=[(award, f"{kind} 수상", f"팀 {team}명 · 기여도 {contrib}% · {role}")], body=body)
    return out


# 발표 자료 바로 아래 회색 작은 안내 문구
DECK_NOTE = {"parable": "발표 자료를 넘기며 시리즈별 회차 구성과 업로드 편성표를 포함한 전체 기획안을 볼 수 있습니다."}


def exp_block(slug, it, heading):
    """경험 한 건: 가운데 머리말(제목·정보·한 줄 소개) + 대표 이미지 + 본문"""
    info_html = '<span class="dot">·</span>'.join(f"<span>{e(x)}</span>" for x in it["info"] if x)
    cover = f'<figure class="cover"><img src="{it["cover"]}" alt="" loading="lazy"></figure>' if it["cover"] else ""
    pages = sorted((ROOT / "assets" / "deck" / slug).glob("*.jpg"))
    if pages:
        n = len(pages)
        slides = "".join(
            f'<li><img src="../assets/deck/{slug}/{pg.name}" alt="{e(it["title"])} {k} / {n}"'
            f'{" loading=\"lazy\"" if k > 2 else ""} width="1600" height="900"></li>'
            for k, pg in enumerate(pages, 1))
        cover = f"""<figure class="deck" aria-label="발표 자료 {n}장">
      <div class="deck-view"><ul class="deck-track" tabindex="0">{slides}</ul>
        <button class="deck-btn prev" type="button" aria-label="이전 장">‹</button>
        <button class="deck-btn next" type="button" aria-label="다음 장">›</button></div>
      <figcaption><span class="deck-no">1</span> / {n}</figcaption>
    </figure>"""
        if slug in DECK_NOTE:
            cover += f'\n    <p class="deck-note">* {e(DECK_NOTE[slug])}</p>'
    res = "".join(f'<div><b>{e(n)}</b><span>{e(t).replace(chr(10), "<br>")}</span>{f"<small>{e(x)}</small>" if x else ""}</div>'
                  for n, t, x in it["results"])
    res = f'<div class="res-box">{res}</div>' if res else ""
    roles = "".join(f"<li>{e(r)}</li>" for r in it["roles"])
    roles = f'<div class="d-role"><p class="d-label">Role</p><ul>{roles}</ul></div>' if roles else ""
    body = re.sub(r'<h2((?: id="[^"]*")?)>((?:Campaign|Research|Content|Part) \d)', r'<h2 class="part"\1>\2', it["body"])
    if 'class="part"' in body:  # 여러 경험 뒤에 오는 정리 섹션도 구분
        body = body.replace("<h2>Learnings</h2>", '<h2 class="part">Learnings</h2>')
        body = body.replace("<h2>Insight</h2>", '<h2 class="part">Insight</h2>')
    return f"""
  <section class="xi" id="{slug}">
    <header class="d-head">
      {heading}
      <p class="d-info">{info_html}</p>
    </header>
    {res}
    {cover}
    <article class="prose">
{roles}
{body}
    </article>
  </section>"""


def render_experience():
    """왼쪽 목차의 세부 항목마다 페이지 하나: experience/<세부 항목>.html"""
    items = experience_items()
    every = [(cid, cname, sid, label, slugs) for cid, cname, ss in TOC for sid, label, slugs in ss]
    subs = [x for x in every if x[2] not in HIDE]  # 목차·이전/다음 이동에 보이는 항목
    for cid, cname, sid, label, slugs in every:
        i = subs.index((cid, cname, sid, label, slugs)) if sid not in HIDE else None
        if len(slugs) == 1:
            it = items[slugs[0]]
            # 상단 제목 = 왼쪽 목차의 세부 항목 이름 (명칭 통일)
            blocks = exp_block(slugs[0], it, f'<p class="d-kicker">{e(cname)}</p>\n      <h1>{e(label)}</h1>')
            title = label
        else:
            head = f"""
  <header class="x-head">
    <p class="d-kicker">{e(cname)}</p>
    <h1>{e(label)}</h1>
    <p class="d-info">{len(slugs)}개의 경험</p>
  </header>"""
            blocks = head + "".join(
                exp_block(sl, items[sl], f'<p class="x-no">{k:02d} / {len(slugs):02d}</p>\n      <h2>{e(items[sl]["title"])}</h2>')
                for k, sl in enumerate(slugs, 1))
            title = label
        prev_ = subs[i - 1] if i is not None and i > 0 else None
        next_ = subs[i + 1] if i is not None and i + 1 < len(subs) else None
        pager = '<nav class="pager">'
        pager += f'<a href="{prev_[2]}.html"><small>← {e(prev_[1])}</small>{e(prev_[3])}</a>' if prev_ else "<span></span>"
        pager += f'<a class="r" href="{next_[2]}.html"><small>{e(next_[1])} →</small>{e(next_[3])}</a>' if next_ else "<span></span>"
        pager += "</nav>"
        body = f"""
<div class="with-toc">
{toc_html(current=sid)}
<main class="detail">{blocks}
  {pager}
</main>
</div>
"""
        (OUT / "experience" / f"{sid}.html").write_text(
            page(f"{title} | {SITE['name']}", body, root="../", description=items[slugs[0]]["lead"], active="work", footer=False),
            encoding="utf-8",
        )


def redirect(to, title="Experience"):
    return (f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={to}">'
            f'<link rel="canonical" href="{to}"><title>{e(title)} | 김민정</title></head><body><a href="{to}">이동</a></body></html>\n')


# ---------------------------------------------------------------- 직무별 버전
# 기본 버전(docs/)은 위 데이터 그대로. 아래 버전은 docs/<키>/ 에 따로 만들어짐 (상세 본문은 모두 공유)
# order: 목차 분야 순서 · hide: 목차에서 숨길 세부 항목 · 나머지는 지정한 것만 기본값을 덮어씀
def _r(num, desc, slug, anchor="", viz=("none",)):
    return (num, desc, "", viz, (slug, anchor))

VERSIONS = {
    # 그로스 버전 (토스인컴 Marketing Manager (Growth) 지원용): 퍼포먼스 버전과 같은 형식·수치, CRM·퍼널 중심으로 재배치
    "growth": dict(
        title="김민정 | 그로스 마케터 포트폴리오",
        pdf="minjung-kim-growth-portfolio.pdf",
        order=["growth", "insight", "contents", "influencer", "service", "brand", "strategy"],
        # 목차 묶음을 새로 짬: (분야 id, 보여줄 이름, [세부 항목 id]) — 나머지 항목은 목차에서 숨김
        toc=[("growth", "Growth Marketing", ["crm", "ad-creative"]),
             ("insight", "Consumer Insight", ["voc", "research"]),
             ("contents", "Data-driven Content", ["influencer-kr", "viral", "brand-content"])],
        teaser_label="Growth Marketing · CRM · Funnel",
        words=(["어디서 이탈하는지 퍼널로 찾고,", "누구에게 무엇을 말할지 세그먼트로 정하고,", "체결·CPA로 판단해 다음 액션을 정합니다."],
               "CRM으로 휴대폰보험 프로모션 매출 2.7배(전년 동기 대비), 퍼포먼스 광고로 북미 앱의 첫 유료 전환을 만들었습니다."),
        intro=["고객을 세그먼트로 나누고, 전환으로 이어지는 CRM 캠페인을 설계합니다.\n퍼널 단계별 이탈 지점을 찾아 A/B 테스트로 메시지와 타깃을 개선하고,\n반복되는 VOC를 근거로 서비스·프로모션 개선을 제안해 왔습니다.",
               "보험·헬스케어 앱·VC에서 CRM, 퍼포먼스 광고, 콘텐츠를 운영했습니다.\n체결·CPA·매출 같은 비즈니스 지표를 먼저 보고, 열람·클릭은 원인을 찾는 보조 지표로 씁니다."],
        lead="고객을 세그먼트로 나누고, CRM과 광고로 실행하며, 퍼널 전환 지표로 성과를 개선합니다.",
        skills=[
            ("퍼널 진단과 성과 측정", "GA4·카카오 모먼트로 발송→열람→클릭→유입→체결 퍼널을 측정해 이탈 구간과 저효율 소재를 찾음"),
            ("세그먼트·메시지 설계와 A/B 테스트", "연령·행동 기준 세그먼트별로 소구점을 나눠 테스트하고, 체결 효율을 기준으로 확대하거나 교체함"),
            ("VOC·리서치 기반 개선 제안", "반복 VOC와 442명 서베이를 근거로 서비스·프로모션 개선을 제안, 제안 중 2건이 실제 변경으로 이어짐"),
        ],
        home=[
            # (회사, 이미지, 한 줄 설명, 링크, 앵커, 커버(키커, 키워드, 톤), 제목, 태그) — 퍼포먼스 버전과 같은 카드 형식
            ("카카오페이손해보험", "perf-kpi", "휴대폰보험 프로모션, 전년 동기 대비 매출 2.7배", "kpi-crm", "crm-promo",
             ("KakaoPay Insurance", "CRM Promotion", "blue"), "휴대폰보험 프로모션", "CRM Mkt"),
            ("필라이즈", "perf-pillyze", "북미 퍼포먼스 광고, 첫 유료 전환 확보", "pilyze-paid-ads", "",
             ("Pillyze · North America", "Performance Ads", "violet"), "필라이즈 북미 광고", "Performance Mkt"),
            ("카카오페이손해보험", "voc-premium-try", "반복 VOC 근거 제안 2건, 서비스·프로모션 변경으로 연결", "kpi-voc", "",
             ("KakaoPay Insurance", "VOC → Product", "warm"), "VOC 기반 개선 제안", "Consumer Insight"),
        ],
        simple_results=True,
        results=lambda R: [
            ("CRM & Funnel", [  # 퍼포먼스 버전과 같은 문구
                _r("매출 2.7배", "휴대폰보험 프로모션, 전년 동기 대비 매출 성장에 기여", "kpi-crm", "crm-promo"),
                _r("체결 기여 약 41%", "초중학생보험 캠페인 기간 체결 중 CRM 기여, 14개 B2C 채널 중 체결 수 1위", "kpi-crm", "crm-school"),
            ]),
            ("Performance Marketing", [
                _r("첫 유료 전환", "필라이즈 북미 퍼포먼스 광고로 첫 유료 전환 유저 확보", "pilyze-paid-ads"),
                _r("CPA 목표 조기 달성", "1월 말 목표였던 Trial 기준 CPA를 1월 2주차에 달성", "pilyze-paid-ads"),
                _r("CPA 약 13%↓", "USP(‘AI 기능으로 식단관리로 인한 번거로움 해소’)를 담은 영상 소재, 이미지 소재 대비", "pilyze-paid-ads"),
            ]),
            ("Consumer Insight", [
                _r("442명 서베이", "초중학생보험 고객 서베이를 설계해, 선호 1위 문구를 카카오페이 앱 손보 탭 배너·상품 진입 페이지 메인 멘트로 적용", "kpi-research", "survey"),
                _r("VOC 제안 2건 반영", "반복되는 VOC를 근거로 한 제안이 실제 서비스·프로모션 변경으로 이어짐", "kpi-voc"),
            ]),
        ],
        # 경력 요약: 담당 범위 → 방법 → 결과 (기간은 그대로)
        about_exp=[
            ("2026.03 – 2026.09", "카카오페이손해보험", "그로스마케팅2팀",
             "휴대폰·자녀보험 CRM 채널 단독 담당(카카오페이 앱 상품 페이지 랜딩) · 세그먼트별 소구점 A/B 테스트, GA4 퍼널 분석으로 소재 교체·확대, 미가입 고객 행동 기반 리타겟팅, 서베이 기반 손보 탭 배너 문구 선정 · 휴대폰보험 프로모션 매출 2.7배(전년 동기 대비), 초중학생보험 체결 CRM 기여 약 41%(14개 B2C 채널 중 체결 수 1위)"),
            ("2025.12 – 2026.03", "Pillyze (mealo)", "글로벌 그로스마케팅팀",
             "북미 타깃 AI 식단 관리 앱 퍼포먼스 광고 운영 · USP 기반 소재 가설 설계, Meta·Google Ads 소재 A/B 테스트와 CPA 기준 유지·중단·확장 제안, Amplitude로 유입→온보딩 이탈 구간 분석 · 광고 유입 첫 유료 전환 확보, Trial 기준 CPA 목표 조기 달성"),
            ("2024.07 – 2025.01", "카카오벤처스", "커뮤니케이션팀",
             "스타트업·투자 콘텐츠 기획·제작(유튜브·인스타그램·브런치) · IT·테크 트렌드와 SEO를 반영한 제목·썸네일 기획, 창업자 대상 설문 운영 · 썸네일 개선 콘텐츠 좋아요 최대 3배(평균 대비), 신규 브런치 시리즈 ‘VC와 친해지기’ 런칭"),
        ],
        # 상세 페이지 상단 Role·핵심 성과: 이 버전에서만 담당 범위 중심으로 바꿔 씀 (수치는 그대로)
        meta={
            "kpi-crm": (
                ["휴대폰·자녀보험 CRM 채널 단독 담당(카카오페이 앱 상품 페이지 랜딩): 타깃 세그먼트, 메시지 소구점, A/B 테스트 설계",
                 "카카오 모먼트·GA4로 발송→체결 퍼널 분석, 저효율 소재 교체와 고효율 타깃·메시지 확대",
                 "상품 페이지 유입 후 미가입 고객 대상 행동 기반 리타겟팅 운영"],
                META["kpi-crm"][1]),
            "kpi-influencer": (META["kpi-influencer"][0],
                               [META["kpi-influencer"][1][i] for i in (2, 1, 0)]),  # 체결과 가까운 지표 먼저
            "kv-branding": ([*META["kv-branding"][0][:2], "패밀리 인터뷰 기획안 제작 (촬영 지원)"], META["kv-branding"][1]),
        },
    ),
    "performance": dict(
        title="김민정 | 퍼포먼스 마케터 포트폴리오",
        order=["growth", "insight", "contents", "influencer", "service", "brand", "strategy"],
        toc=[("growth", "Performance Marketing", ["ad-creative", "crm"]),
             ("contents", "Data-driven Content", ["viral", "influencer-kr", "brand-content"]),
             ("insight", "Consumer Insight", ["research", "voc"])],
        intro0="제품의 USP에서 광고 소재의 가설을 세우고, 데이터로 검증해 전환 효율을 높입니다.\nMeta·Google Ads 퍼포먼스 광고와 CRM 캠페인을 운영하며 이미지·영상(AI 생성 영상 포함) 소재를 기획·제작하고,\n소재별 성과를 근거로 유지·중단·확장을 판단해 왔습니다.",
        pdf="minjung-kim-performance-portfolio.pdf",
        lead="제품 USP로 소재를 기획하고, 광고와 CRM으로 실행하며, 데이터로 효율을 개선합니다.",
        strengths=[2, 1, 0],
        home=[
            # (회사, 이미지, 한 줄 설명, 링크, 앵커, 커버(키커, 키워드, 톤), 제목, 태그)
            ("필라이즈", "perf-pillyze", "북미 퍼포먼스 광고, 첫 유료 전환 확보", "pilyze-paid-ads", "",
             ("Pillyze · North America", "Performance Ads", "violet"), "필라이즈 북미 광고", "Performance Mkt"),
            ("카카오페이손해보험", "perf-kpi", "휴대폰보험 프로모션, 전년 동기 대비 매출 2.7배", "kpi-crm", "crm-promo",
             ("KakaoPay Insurance", "CRM Promotion", "blue"), "휴대폰보험 프로모션", "CRM Mkt"),
            ("카카오페이손해보험", "https://i.ytimg.com/vi/teUTpVh-vGE/maxresdefault.jpg", "잇섭 협업 소재, Meta 배너 10개 중 클릭률·체결률 2위", "kpi-influencer", "",
             ("KakaoPay Insurance × 잇섭", "Creator Collab", "warm"), "인플루언서 협업", "Influencer · Meta Ads"),
        ],
        simple_results=True,
        results=lambda R: [
            ("Performance Marketing", [
                _r("첫 유료 전환", "필라이즈 북미 퍼포먼스 광고로 첫 유료 전환 유저 확보", "pilyze-paid-ads"),
                _r("CPA 목표 조기 달성", "1월 말 목표였던 Trial 기준 CPA를 1월 2주차에 달성", "pilyze-paid-ads"),
            ]),
            ("CRM & Campaign", [
                _r("매출 2.7배", "휴대폰보험 프로모션, 전년 동기 대비 매출 성장에 기여", "kpi-crm", "crm-promo"),
                _r("체결 기여 약 41%", "초중학생보험 캠페인 기간 체결 중 CRM 기여, 14개 B2C 채널 중 체결 수 1위", "kpi-crm", "crm-school"),
            ]),
            ("Creative Testing", [
                _r("CPA 약 13%↓", "USP(‘AI 기능으로 식단관리로 인한 번거로움 해소’)를 담은 영상 소재, 이미지 소재 대비", "pilyze-paid-ads"),
                _r("10개 중 2위", "잇섭 협업 콘텐츠로 만든 Meta 배너, 클릭률·체결률 모두 2위", "kpi-influencer"),
            ]),
        ],
    ),
    # 디지털 마케팅 버전 (예전 주소 /content/ → /digital/ 로 자동 이동)
    "digital": dict(
        alias="content",
        title="김민정 | 디지털 마케터 포트폴리오",
        description="브랜드 채널 운영부터 콘텐츠 기획, 인플루언서 협업까지. 고객의 반응에서 이야기를 찾아 채널에 맞게 전하는 디지털 마케터 김민정의 포트폴리오입니다.",
        teaser="Content that moves people.",
        order=["contents", "brand", "influencer", "insight", "growth", "strategy", "service"],
        # (새 세부 항목 id, 이름, 가져올 세부 항목 id) 처럼 쓰면 기존 본문을 새 이름의 페이지로 만듦
        toc=[("brand", "Brand Content & Channel", ["brand-content", ("brand-channel", "브랜드 채널 운영", "writing")]),
             ("influencer", "Influencer & Viral", ["influencer-kr", "viral"]),
             ("growth", "Performance Marketing", ["ad-creative", "crm"]),
             ("insight", "Consumer Insight", ["voc", "research"])],
        intro0="고객이 반응하는 이야기를 찾아 콘텐츠로 만들고, 데이터로 다듬습니다. 브랜딩 콘텐츠, 인플루언서 협업, 커뮤니티 바이럴을 기획·운영하며 채널마다 반응하는 요소를 찾아 포맷과 메시지를 개선해 왔습니다.",
        lead="고객의 반응에서 이야기를 찾고, 채널에 맞는 콘텐츠로 실행하며, 데이터로 성과를 개선합니다.",
        strengths=[1, 0, 2],
        home=[
            ("카카오벤처스", "home-kv", "CVC 브랜딩 캠페인, ‘투자받고 싶은 CVC’ 1위", "kv-branding", "",
             ("Kakao Ventures", "Brand Content", "violet"), "브랜딩 콘텐츠", "Brand Content"),
            ("카카오페이손해보험", "https://i.ytimg.com/vi/teUTpVh-vGE/maxresdefault.jpg", "잇섭 협업 소재, Meta 배너 10개 중 클릭률·체결률 2위", "kpi-influencer", "",
             ("KakaoPay Insurance × 잇섭", "Creator Collab", "warm"), "인플루언서 협업", "Influencer · Meta Ads"),
            ("카카오페이손해보험", "home-kpi", "해외장기체류보험 바이럴, 확산일 일 체결 약 32%↑", "kpi-viral", "",
             ("KakaoPay Insurance", "Community Viral", "blue"), "커뮤니티 바이럴", "Viral Mkt"),
        ],
        simple_results=True,
        results=lambda R: [
            ("Brand Content & Channel", [
                ("조회수 3.6배", "스타트업·테크 콘텐츠 기획으로 평균 콘텐츠 조회수 대비 기록", "", ("x", 3.6), ("kv-branding", "")),
                ("좋아요 최대 3배", "썸네일 소재 기준을 개선한 인스타그램 콘텐츠, 평균 콘텐츠 대비", "", ("x", 3), ("kv-branding", "")),
                R[2][1][1],
            ]),
            ("Influencer & Viral", [
                _r("208만", "IT 유튜버 잇섭 협업 콘텐츠 조회수, 광고·CRM 소재로 2차 활용", "kpi-influencer"),
                _r("17.83%", "협업 콘텐츠를 활용한 CRM 메시지 클릭률", "kpi-influencer", "", ("rate", 17.83)),
                _r("약 32%↑", "최고 반응 바이럴 콘텐츠 확산일, 해외장기체류보험 일 체결 (캠페인 기간 일평균 대비)", "kpi-viral"),
            ]),
            ("CRM & Campaign", [  # 퍼포먼스 버전과 같은 문구
                _r("매출 2.7배", "휴대폰보험 프로모션, 전년 동기 대비 매출 성장에 기여", "kpi-crm", "crm-promo"),
                _r("체결 기여 약 41%", "초중학생보험 캠페인 기간 체결 중 CRM 기여, 14개 B2C 채널 중 체결 수 1위", "kpi-crm", "crm-school"),
            ]),
        ],
    ),
    "pr": dict(
        title="김민정 | PR·브랜드 커뮤니케이션 포트폴리오",
        order=["brand", "contents", "influencer", "strategy", "insight", "growth", "service"],
        hide={"service-banksalad", "tm", "ad-creative"},
        intro0="브랜드가 하고 싶은 말을 고객이 듣고 싶은 이야기로 바꾸는 일을 합니다. VC 브랜딩 콘텐츠와 브런치 시리즈를 기획·발행하고, 인플루언서 협업과 커뮤니티 바이럴로 브랜드 메시지를 확산해 왔습니다.",
        lead="브랜드 메시지를 고객의 언어로 바꾸고, 채널에 맞게 확산하며, 반응으로 검증합니다.",
        strengths=[1, 0, 2],
        home=[
            ("카카오벤처스", "home-kv", "CVC 브랜딩 캠페인, ‘투자받고 싶은 CVC’ 1위", "kv-branding", ""),
            ("카카오벤처스", "kv-nc-plan", "예비 창업가 대상 브런치 시리즈 ‘VC와 친해지기’ 런칭", "kv-writing", ""),
            ("카카오페이손해보험", "kpi-its-meta", "IT 유튜버 잇섭 협업, 208만 조회 콘텐츠를 광고·CRM으로 확장", "kpi-influencer", ""),
        ],
        results=lambda R: [
            ("Branding & PR", [
                _r("CVC 1위", "창업자가 가장 선호하는 CVC (스타트업 트렌드 리포트 2024), 브랜딩 콘텐츠 운영으로 기여", "kv-branding"),
                ("조회수 3.6배", "스타트업·테크 콘텐츠 기획으로 평균 콘텐츠 조회수 대비 기록", "", ("x", 3.6), ("kv-branding", "")),
                R[2][1][1],
            ]),
            ("Influencer & Community", [
                _r("208만", "IT 유튜버 잇섭 협업 콘텐츠 조회수, 광고·CRM 소재로 2차 활용", "kpi-influencer"),
                _r("11.2만", "해외장기체류보험 커뮤니티 바이럴 누적 조회 (212건 발행)", "kpi-viral"),
                _r("13만+", "휴대폰·자녀보험 카페 바이럴 누적 조회 (360건 운영)", "kpi-viral"),
            ]),
            ("Campaign Planning", [
                _r("대상", "연합학술제 · 스포티파이 신규 유튜브 채널 전략", "parable"),
                _r("우수상", "피코크 신제품 IMC 캠페인 (산학협력)", "peacock"),
                _r("입상", "APR 브랜드 인지도 향상 캠페인 (공모전)", "apr"),
            ]),
        ],
    ),
}


def build_version(key, v):
    """기본 데이터를 잠시 바꿔 docs/<key>/ 에 한 벌 더 만들고, 원래대로 돌려놓음"""
    g = globals()
    keep = {k: g[k] for k in ("OUT", "TOC", "HIDE", "NAV", "HOME_WORK", "RESULTS", "RESULTS_LEAD", "STRENGTHS", "ABOUT_INTRO", "SITE", "META", "ABOUT_EXPERIENCE")}
    try:
        g["OUT"] = keep["OUT"] / key
        g["TOC"] = sorted(keep["TOC"], key=lambda c: v["order"].index(c[0]))
        g["HIDE"] = set(v.get("hide", ()))
        if "toc" in v:  # 목차를 직접 묶은 버전: 나머지 세부 항목은 숨김 분야로 뒤에 붙여 페이지만 만들어 둠
            sub = {sid: (sid, label, slugs) for _, _, ss in keep["TOC"] for sid, label, slugs in ss}
            pick = lambda i: sub[i] if isinstance(i, str) else (i[0], i[1], sub[i[2]][2])  # (새 id, 새 이름, 원래 id)
            used = [i for _, _, ids in v["toc"] for i in ids if isinstance(i, str)]
            rest = [sid for sid in sub if sid not in used]
            g["TOC"] = [(cid, name, [pick(i) for i in ids]) for cid, name, ids in v["toc"]] + [
                (cid + "-etc", name, [x for x in ss if x[0] in rest]) for cid, name, ss in keep["TOC"] if any(x[0] in rest for x in ss)]
            g["HIDE"] = set(rest)
        g["NAV"] = [("about", "About me", "about.html"), ("work", "Experience", f"experience/{g['TOC'][0][2][0][0]}.html")]
        g["HOME_WORK"] = v.get("home", keep["HOME_WORK"])
        g["RESULTS"] = v["results"](keep["RESULTS"]) if "results" in v else keep["RESULTS"]
        g["RESULTS_LEAD"] = v.get("lead", keep["RESULTS_LEAD"])
        g["STRENGTHS"] = [keep["STRENGTHS"][i] for i in v["strengths"]] if "strengths" in v else keep["STRENGTHS"]
        g["ABOUT_INTRO"] = v.get("intro") or [v.get("intro0", keep["ABOUT_INTRO"][0])] + keep["ABOUT_INTRO"][1:]
        g["META"] = dict(keep["META"], **v.get("meta", {}))  # 이 버전에서만 바꿔 쓰는 역할·핵심 성과
        g["ABOUT_EXPERIENCE"] = v.get("about_exp", keep["ABOUT_EXPERIENCE"])
        if "skills" in v:  # 역량 문구를 통째로 바꿔 쓰는 버전
            g["STRENGTHS"] = v["skills"]
        g["SITE"] = dict(keep["SITE"], title=v.get("title", keep["SITE"]["title"]), pdf=v.get("pdf"), simple_results=v.get("simple_results", False),
                         **{k: v[k] for k in ("description", "teaser", "teaser_label", "words") if k in v})
        (g["OUT"] / "experience").mkdir(parents=True)
        (g["OUT"] / "index.html").write_text(render_index(), encoding="utf-8")
        (g["OUT"] / "about.html").write_text(render_about(), encoding="utf-8")
        render_experience()
        # 한 폴더 깊이 들어갔으니 assets 경로를 한 단계 위로
        for f in g["OUT"].rglob("*.html"):
            t = re.sub(r'((?:src|href)=")((?:\.\./)*)assets/', r'\1../\2assets/', f.read_text(encoding="utf-8"))
            f.write_text(t, encoding="utf-8")
    finally:
        g.update(keep)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    for d in ("work", "projects", "experience"):
        (OUT / d).mkdir(parents=True)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / ".nojekyll").write_text("")
    (OUT / "index.html").write_text(render_index(), encoding="utf-8")
    (OUT / "about.html").write_text(render_about(), encoding="utf-8")
    render_experience()
    # 예전 주소로 들어와도 새 경험 페이지로 이동
    for old, new in OLD_SUBS.items():
        (OUT / "experience" / f"{old}.html").write_text(redirect(f"{new}.html"), encoding="utf-8")
    first = f"experience/{TOC[0][2][0][0]}.html"
    for name in ("work.html", "projects.html"):
        (OUT / name).write_text(redirect(first), encoding="utf-8")
    for slug in CATEGORY_OF:
        folder = "work" if any(slug == w[0] for c in COMPANIES for w in c["work"]) else "projects"
        (OUT / folder / f"{slug}.html").write_text(redirect(exp_link(slug, "../")), encoding="utf-8")
    for key, v in VERSIONS.items():
        build_version(key, v)
        if v.get("alias"):  # 예전 주소(docs/<alias>/…) → 새 주소로 자동 이동 (#위치 유지)
            for f in (OUT / key).rglob("*.html"):
                rel = f.relative_to(OUT / key)
                to = "../" * len(rel.parts) + f"{key}/{rel.as_posix()}"
                dst = OUT / v["alias"] / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text(redirect(to).replace("</head>", f'<script>location.replace("{to}"+location.hash)</script></head>'), encoding="utf-8")
    print(f"빌드 완료 → {OUT} (+ {', '.join(VERSIONS)})")


if __name__ == "__main__":
    main()
