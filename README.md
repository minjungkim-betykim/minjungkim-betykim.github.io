# 김민정 포트폴리오 (정적 사이트)

노션 「함께 일하고 싶은 사람이 되겠습니다」·「김민정의 Portfolio」 페이지를 바탕으로 만든 사이트입니다.

## 페이지
- `index.html` 홈 · `about.html` About me · `experience/<세부 항목>.html` Experience (왼쪽 목차의 세부 항목마다 한 페이지, 그 항목의 경험이 차례로 나옴)
- 왼쪽 목차와 분야 분류는 `build.py`의 `TOC`, 소개 문구는 `ABOUT_INTRO`·`STRENGTHS`·`RESULTS`·`ABOUT_EXPERIENCE`에서 고칩니다.
- 예전 주소(`work.html`, `work/…`, `projects/…`)는 새 페이지로 자동 이동합니다.

## 폴더 구조
- `build.py`: 사이트 정보, 경력, 프로젝트, 자격증, 스킬 데이터와 HTML 템플릿
- `content/work/*.html`: 업무 상세 페이지 본문 (11개)
- `content/projects/*.html`: 프로젝트 상세 페이지 본문 (12개)
- `assets/style.css`: 디자인
- `assets/site.js`: 움직임(첫 화면 커서, 스크롤 연출, 등장 애니메이션)
- `assets/img/`: 노션에서 받은 이미지
- `docs/`: **완성된 사이트** (빌드 결과물, 직접 고치지 마세요)

## 수정하고 다시 만들기
```bash
python3 build.py
```

## 미리보기
```bash
python3 -m http.server 8765 --directory docs
```
브라우저에서 http://localhost:8765 을 열면 됩니다.

## 무료로 배포하기
- **Netlify Drop**: https://app.netlify.com/drop 에 `docs` 폴더를 끌어다 놓으면 바로 주소가 생깁니다.
- **GitHub Pages**: 이 폴더를 GitHub 저장소에 올리고, Settings → Pages에서 Branch `main`, 폴더 `/docs`를 선택합니다.
