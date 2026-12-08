/* 김민정 포트폴리오 — 움직임 담당 (외부 라이브러리 없이) */
(() => {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const header = document.querySelector(".top");

  /* ---------- 상단: 스크롤하면 유리 배경, 어두운 화면 위에선 흰 글씨 ---------- */
  const darkEls = [...document.querySelectorAll("[data-theme=dark]")];
  let zones = [], headH = 0;
  const measure = () => {
    headH = header.offsetHeight;
    zones = darkEls.map(z => { const r = z.getBoundingClientRect(); return [r.top + scrollY, r.bottom + scrollY]; });
  };
  measure();
  addEventListener("resize", measure);
  addEventListener("load", measure);
  let lastScrolled = null, lastDark = null;
  function updateHeader() {
    const y = scrollY + headH / 2;
    const sc = scrollY > 8, dk = zones.some(([a, b]) => a <= y && b >= y);
    if (sc !== lastScrolled) header.classList.toggle("scrolled", lastScrolled = sc);   // 바뀔 때만 건드림
    if (dk !== lastDark) header.classList.toggle("on-dark", lastDark = dk);
  }

  /* ---------- 화면에 들어오면 아래에서 부드럽게 떠오르기 ---------- */
  const groups = [
    ".group-head", ".d-head", ".res-box", ".xlist li", ".ab-intro", ".ab-sec > h2", ".ab-strengths li", ".ab-results li", ".ab-exp li", ".ab-res", ".sub-g h3", ".cover", ".numbers > div", ".rows h2", ".exp li", ".go-links",
    ".list", ".prose > *", ".pager", ".works-head", ".wk", ".foot .kicker", ".foot .big", ".foot .links",
  ];
  const targets = [...document.querySelectorAll(groups.join(","))];
  document.querySelectorAll(".grid").forEach(g => targets.push(...g.querySelectorAll(".tile")));
  const io = new IntersectionObserver(entries => {
    entries.forEach(en => {
      if (!en.isIntersecting) return;
      en.target.classList.add("in");
      io.unobserve(en.target);
      if (en.target.matches(".numbers > div")) countUp(en.target.querySelector("b"));
    });
  }, { rootMargin: "0px 0px -8% 0px" });
  targets.forEach(el => {
    // 같은 줄에 나란히 있는 형제끼리 순서대로 조금씩 늦게
    const sibs = [...el.parentElement.children].filter(c => c.matches(".tile, .numbers > div, .wk, .exp li, .ab-results li, .ab-strengths li"));
    const i = sibs.indexOf(el);
    if (i > 0) el.style.setProperty("--d", `${(i % 4) * 0.08}s`);
    el.classList.add("rv");
    io.observe(el);
  });

  /* ---------- 왼쪽 목차: 화면보다 길면 아래까지 보이도록 붙는 위치 조정 ---------- */
  const tocNav = document.querySelector(".toc nav");
  if (tocNav) {
    const fit = () => {
      const head = document.querySelector(".top").offsetHeight;
      tocNav.style.setProperty("--toc-top", Math.min(head + 32, innerHeight - tocNav.offsetHeight) + "px");
    };
    addEventListener("resize", fit);
    fit();
  }

  /* ---------- Experience 페이지: 지금 보고 있는 항목을 왼쪽 목차에 표시 ---------- */
  const tocLinks = [...document.querySelectorAll('.toc li a[href^="#"]')];
  if (tocLinks.length) {
    const secs = tocLinks.map(t => document.querySelector(t.getAttribute("href")));
    let tops = [], cur = -1, queued = false;
    const measureToc = () => { tops = secs.map(sec => sec ? sec.getBoundingClientRect().top + scrollY : Infinity); };
    const mark = () => {
      queued = false;
      const line = scrollY + innerHeight * 0.35;
      let on = 0;
      tops.forEach((t, i) => { if (t < line) on = i; });
      if (on === cur) return;                       // 바뀔 때만 건드림
      if (cur >= 0) tocLinks[cur].classList.remove("on");
      tocLinks[on].classList.add("on");
      cur = on;
    };
    addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(mark); } }, { passive: true });
    addEventListener("resize", () => { measureToc(); mark(); });
    addEventListener("load", () => { measureToc(); mark(); });
    measureToc();
    mark();
  }

  /* ---------- 숫자 카운트업 ---------- */
  function countUp(b) {
    if (!b || reduce) return;
    const m = b.textContent.match(/^([\d.]+)(.*)$/);
    if (!m) return;
    const end = parseFloat(m[1]), dec = (m[1].split(".")[1] || "").length, rest = m[2];
    const t0 = performance.now(), dur = 1400;
    const step = now => {
      const p = Math.min(1, (now - t0) / dur), k = 1 - Math.pow(1 - p, 4);
      b.textContent = (end * k).toFixed(dec) + rest;
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  /* ---------- 홈: 영문 예고(글자 떨어지기) · 일하는 방식(단어 밝아지기) — 화면에 들어오면 자동 재생 ---------- */
  const split = (el, unit) => {
    let i = 0;
    const out = el.textContent.trim().split(/\s+/).map(word => {
      if (unit === "word") return `<span class="w" style="--i:${i++}">${word}</span>`;
      return `<span class="wd">${[...word].map(c => `<span class="lt" style="--i:${i++}">${c}</span>`).join("")}</span>`;
    });
    el.innerHTML = out.join(" ");
    return i;
  };
  // 글자가 떨어지며 자리 잡는 제목: 홈 영문 예고 + 각 페이지 큰 제목
  const drops = [...document.querySelectorAll(".lt-anim, .page-title")];
  drops.forEach(el => { el.classList.add("lt-anim"); split(el, "letter"); });
  const words = document.querySelector(".words");
  if (words) {
    // 줄 구성은 그대로 두고, 줄마다 단어를 나눠 순서 번호를 이어서 매김
    let n = 0;
    words.querySelectorAll(".words-text .line").forEach(line => {
      line.innerHTML = line.textContent.trim().split(/\s+/).map(w => `<span class="w" style="--i:${n++}">${w}</span>`).join(" ");
    });
    words.style.setProperty("--tail", `${n * 0.11 + 0.6}s`);
  }
  // 들어올 때마다 다시 재생 (완전히 벗어나면 초기화)
  const play = new IntersectionObserver(entries => {
    entries.forEach(en => {
      if (en.intersectionRatio >= 0.45) en.target.classList.add("in");
      else if (!en.isIntersecting) en.target.classList.remove("in");
    });
  }, { threshold: [0, 0.45] });
  [...drops, words].forEach(el => el && play.observe(el));

  /* ---------- 스크롤 감각 ---------- */
  const desktop = matchMedia("(min-width: 900px) and (pointer: fine)").matches && !reduce;
  const isHome = document.body.classList.contains("home");
  const maxY = () => document.documentElement.scrollHeight - innerHeight;
  const ease = t => t < .5 ? 4 * t ** 3 : 1 - Math.pow(-2 * t + 2, 3) / 2;   // 부드럽게 출발 → 부드럽게 멈춤

  const safari = document.documentElement.classList.contains("safari");
  // 사파리: 휠을 가로채 직접 스크롤하면 관성 스크롤과 충돌해 버벅임 → 브라우저 기본 스냅으로 대신 처리
  if (desktop && isHome && safari) document.documentElement.classList.add("snap");
  if (desktop && isHome && !safari) {
    // 홈: 한 번 굴리면 다음 화면까지 미끄러지듯 이동하고 멈춤 (풀페이지)
    const panels = [...document.querySelectorAll("[data-snap]")];
    let busy = false, lastWheel = 0, settle = false, lastAbs = 0;
    const glide = to => {
      to = Math.max(0, Math.min(maxY(), to));
      const from = scrollY, d = to - from;
      if (Math.abs(d) < 2) return;
      busy = true;
      const dur = Math.min(1000, 620 + Math.abs(d) * 0.3), t0 = performance.now();
      const step = now => {
        const p = Math.min(1, (now - t0) / dur);
        scrollTo(0, Math.round(from + d * ease(p)));
        if (p < 1) requestAnimationFrame(step); else { busy = false; settle = true; }
      };
      requestAnimationFrame(step);
    };
    const current = () => {
      let i = 0;
      panels.forEach((p, k) => { if (p.offsetTop <= scrollY + 4) i = k; });
      return i;
    };
    const go = dir => {
      const i = current(), p = panels[i], top = p.offsetTop, tall = p.offsetHeight > innerHeight + 4;
      if (tall) {                                  // 화면보다 긴 칸 안에서는 그냥 스크롤
        if (dir > 0 && top + p.offsetHeight > scrollY + innerHeight + 2) return false;
        if (dir < 0 && scrollY > top + 2) return false;
      }
      if (dir < 0 && scrollY > top + 2) { glide(top); return true; }
      const j = Math.max(0, Math.min(panels.length - 1, i + dir));
      if (j !== i) glide(panels[j].offsetTop);
      return true;
    };
    addEventListener("wheel", e => {
      if (e.ctrlKey) return;
      const now = performance.now(), abs = Math.abs(e.deltaY);
      const quiet = now - lastWheel > 160;
      const fresh = abs > lastAbs * 1.6 + 6;          // 관성은 점점 줄어듦 → 갑자기 커지면 새로 굴린 것
      lastWheel = now; lastAbs = abs;
      if (busy) { e.preventDefault(); return; }
      if (settle && !quiet && !fresh) { e.preventDefault(); return; }   // 트랙패드 관성은 무시
      settle = false;
      if (Math.abs(e.deltaY) < 3) return;
      if (go(e.deltaY > 0 ? 1 : -1)) e.preventDefault();
    }, { passive: false });
    addEventListener("keydown", e => {
      const k = { ArrowDown: 1, PageDown: 1, " ": 1, ArrowUp: -1, PageUp: -1 }[e.key];
      if (!k || busy || e.target.closest("input, textarea")) return;
      if (go(e.shiftKey && e.key === " " ? -1 : k)) e.preventDefault();
    });
    document.querySelectorAll('a[href="#contact"]').forEach(a => a.addEventListener("click", e => {
      e.preventDefault(); glide(document.getElementById("contact").offsetTop);
    }));
  }

  /* ---------- 홈 첫 화면: 스크롤하면 제목이 살짝 작아지며 물러남 ---------- */
  const heroH1 = document.querySelector(".hero h1");
  let lastP = -1;
  function updateHero() {
    if (!heroH1 || reduce) return;
    const p = Math.min(1, Math.max(0, scrollY / innerHeight));
    if (p === lastP) return;                         // 첫 화면을 벗어나면 더 이상 건드리지 않음
    lastP = p;
    heroH1.style.transform = `translate3d(0, ${-p * 80}px, 0) scale(${1 - p * 0.06})`;
    heroH1.style.opacity = 1 - p * 0.9;
  }

  let ticking = false;
  const onScroll = () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => { updateHeader(); updateHero(); ticking = false; });
  };
  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", onScroll);
  onScroll();

  /* ---------- 홈 첫 화면: 커서가 '고객의 행동 안'을 드래그 → 검은 바가 따라 칠해지고 글자는 흰색·Black으로 ---------- */
  const hero = document.querySelector(".hero");
  if (!hero) return;
  const sel = hero.querySelector(".sel");
  const chs = [...sel.textContent].map(c => `<span class="ch">${c}</span>`).join("");
  sel.innerHTML = `${chs}<span class="sel-top" aria-hidden="true">${chs}</span>`;
  if (reduce) { sel.classList.add("done"); return; }

  const run = () => {
    const cx = hero.querySelector(".cur-x"), cy = hero.querySelector(".cur-y");
    const cur = hero.querySelector(".cur"), ptr = cur.querySelector("svg");
    const top = sel.querySelector(".sel-top");
    const base = [...sel.children].filter(c => c.classList.contains("ch"));
    const over = [...top.children];
    const H = hero.getBoundingClientRect();
    const fs = parseFloat(getComputedStyle(sel).fontSize);
    // 다 칠해진 최종 모양을 먼저 재고, 그 폭으로 고정해 둔 채 애니메이션
    sel.classList.add("done");
    const S = sel.getBoundingClientRect();
    const ends = base.map(c => c.getBoundingClientRect().right - H.left);
    sel.classList.remove("done");
    sel.style.width = `${S.width}px`;

    const hot = 4;                                                   // hot: 커서 끝점 보정
    const xa = S.left - H.left - fs * 0.06 - hot, xb = S.right - H.left + fs * 0.06 - hot;
    const ya = S.top - H.top + S.height * 0.55;
    const x0 = xa - fs * 0.45, y0 = ya + fs * 0.4;                   // 글자 바로 앞, 살짝 아래에서 등장
    const f = (duration, delay, easing) => ({ duration, delay, easing, fill: "forwards" });

    const T = 450, MOVE = 520, PRESS = 140, DRAG = 1050;
    const tPress = T + MOVE, tDrag = tPress + PRESS, tUp = tDrag + DRAG, tOut = tUp + 600;
    const dragEase = "cubic-bezier(.45,0,.55,1)";

    cx.animate([{ transform: `translateX(${x0}px)` }, { transform: `translateX(${xa}px)` }], f(MOVE, T, "cubic-bezier(.3,0,.2,1)"));
    cy.animate([{ transform: `translateY(${y0}px)` }, { transform: `translateY(${ya}px)` }], f(MOVE, T, "cubic-bezier(.15,.6,.25,1)"));
    cur.animate([{ opacity: 0, transform: "scale(.6)" }, { opacity: 1, transform: "scale(1)" }], f(320, T, "cubic-bezier(.34,1.56,.64,1)"));

    ptr.animate([{ transform: "scale(1)" }, { transform: "scale(.82)" }], f(PRESS, tPress, "cubic-bezier(.3,0,.5,1)"));
    cx.animate([{ transform: `translateX(${xa}px)` }, { transform: `translateX(${xb}px)` }], f(DRAG, tDrag, dragEase));
    const cs = getComputedStyle(top), bt = parseFloat(cs.getPropertyValue("--bt")) * fs, bb = parseFloat(cs.getPropertyValue("--bb")) * fs;
    top.animate([{ clipPath: `inset(${bt}px 100% ${bb}px 0px)` }, { clipPath: `inset(${bt}px 0% ${bb}px 0px)` }], f(DRAG, tDrag, dragEase));
    base.forEach((c, i) => {
      if (!c.textContent.trim()) return;
      const at = Math.max(0, (ends[i] - fs * 0.45 - xa) / (xb - xa));
      [c, over[i]].forEach(el => el.animate([{ fontWeight: 100 }, { fontWeight: 900 }], f(480, tDrag + at * DRAG, "cubic-bezier(.2,.8,.2,1)")));
    });
    ptr.animate([{ transform: "scale(.82)" }, { transform: "scale(1)" }], f(420, tUp, "cubic-bezier(.34,1.8,.5,1)"));

    cx.animate([{ transform: `translateX(${xb}px)` }, { transform: `translateX(${xb + fs * 0.6}px)` }], f(900, tOut, "cubic-bezier(.4,0,.2,1)"));
    cy.animate([{ transform: `translateY(${ya}px)` }, { transform: `translateY(${ya + fs * 0.7}px)` }], f(900, tOut, "cubic-bezier(.4,0,.2,1)"));
    cur.animate([{ opacity: 1 }, { opacity: 0 }], f(600, tOut + 250, "ease-out"))
      .finished.then(() => { sel.classList.add("done"); sel.style.width = ""; });
  };
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(run);
})();

/* 발표 자료 좌우 슬라이드: 화살표·키보드·스와이프, 현재 장 표시 */
document.querySelectorAll(".deck").forEach(function (deck) {
  var track = deck.querySelector(".deck-track"), no = deck.querySelector(".deck-no");
  var prev = deck.querySelector(".prev"), next = deck.querySelector(".next");
  var n = track.children.length;
  function cur() { return Math.round(track.scrollLeft / track.clientWidth); }
  function go(i) { i = Math.max(0, Math.min(n - 1, i)); track.scrollTo({ left: i * track.clientWidth, behavior: "smooth" }); }
  function sync() { var i = cur(); no.textContent = i + 1; prev.disabled = i === 0; next.disabled = i === n - 1; }
  prev.addEventListener("click", function () { go(cur() - 1); });
  next.addEventListener("click", function () { go(cur() + 1); });
  track.addEventListener("keydown", function (ev) {
    if (ev.key === "ArrowRight") { ev.preventDefault(); go(cur() + 1); }
    if (ev.key === "ArrowLeft") { ev.preventDefault(); go(cur() - 1); }
  });
  track.addEventListener("scroll", sync, { passive: true });
  sync();
});

/* Back to Top: 부드럽게 맨 위로 */
document.querySelectorAll(".to-top").forEach(function (a) {
  a.addEventListener("click", function (ev) { ev.preventDefault(); window.scrollTo({ top: 0, behavior: "smooth" }); });
});
