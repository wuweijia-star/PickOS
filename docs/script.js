
(() => {

  /* -2. 触屏 / 手机端判定：只在电脑端保留“橡皮筋”拖拽回弹，手机上整体关闭 */
  const ELASTIC_OFF_MQ = window.matchMedia
    ? window.matchMedia('(hover: none) and (pointer: coarse), (max-width: 900px)')
    : null;
  function elasticOff() { return ELASTIC_OFF_MQ ? ELASTIC_OFF_MQ.matches : false; }

  /* -1. 开场幕布 */
  (function setupIntro() {
    const veil = document.getElementById('introVeil');
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const mobile = matchMedia('(max-width: 900px)').matches;

    const finish = () => {
      if (veil) veil.classList.add('is-done');
      document.documentElement.classList.remove('intro-active');
      document.dispatchEvent(new CustomEvent('intro:done'));
    };

    if (!veil || reduce) {
      setTimeout(finish, 0);
      return;
    }
    if (mobile) {
      document.documentElement.classList.add('intro-active');
      setTimeout(() => {
        veil.classList.add('is-leaving');
        setTimeout(finish, 700);
      }, 2000);
      return;
    }

    document.documentElement.classList.add('intro-active');
    setTimeout(() => {
      veil.classList.add('is-leaving');
      setTimeout(finish, 700);
    }, 1050 + 1200);
  })();

  /* 0 版权年份自动更新 */
  (function updateCopyYear() {
    const el = document.getElementById('copyYear');
    if (!el) return;
    const startYear = 2026;
    const now = new Date().getFullYear();
    el.textContent = now > startYear ? `${startYear}-${now}` : `${startYear}`;
  })();

  /*0.5 液态滚动条：滚动时显现，停止 ~900ms 后自动隐藏 */
  (function setupLiquidScrollbar() {
    const root = document.documentElement;
    let hideTimer = null;
    const show = () => {
      if (!root.classList.contains('is-scrolling')) {
        root.classList.add('is-scrolling');
      }
      if (hideTimer) clearTimeout(hideTimer);
      hideTimer = setTimeout(() => {
        root.classList.remove('is-scrolling');
        hideTimer = null;
      }, 900);
    };
    window.addEventListener('scroll', show, { passive: true });
    window.addEventListener('wheel', show, { passive: true });
    window.addEventListener('touchmove', show, { passive: true });
    window.addEventListener('keydown', (e) => {
      if (['ArrowUp','ArrowDown','PageUp','PageDown','Home','End',' '].includes(e.key)) show();
    });
  })();

  /* 1. 光标 */
  const dot = document.getElementById('cursorDot');
  const ring = document.getElementById('cursorRing');
  let mx = window.innerWidth / 2, my = window.innerHeight / 2;
  let rx = mx, ry = my;
  window.addEventListener('mousemove', (e) => {
    mx = e.clientX; my = e.clientY;
    dot.style.opacity = '1'; ring.style.opacity = '1';
    dot.style.left = mx + 'px'; dot.style.top = my + 'px';
  });
  function animateCursor() {
    rx += (mx - rx) * 0.18;
    ry += (my - ry) * 0.18;
    ring.style.left = rx + 'px';
    ring.style.top = ry + 'px';
    requestAnimationFrame(animateCursor);
  }
  animateCursor();
  function popEl(el, s = 0.94) {
    if (!el || !el.animate) return;
    el.animate([
      { transform: 'scale(1)' },
      { transform: `scale(${s})` },
      { transform: 'scale(1.04)' },
      { transform: 'scale(1)' }
    ], {
      duration: 360,
      easing: 'cubic-bezier(0.34, 1.75, 0.64, 1)'
    });
  }
  function bindCursorHover(root = document) {
    root.querySelectorAll('a, button, summary, .bento-card, .reason-btn, .magnetic, .nav-link, .more-item, .more-trigger, .subject-tab, .score-card, .import-drop').forEach(el => {
      if (el.dataset.cursorBound) return;
      el.dataset.cursorBound = '1';
      el.addEventListener('mouseenter', () => document.body.classList.add('cursor-hover'));
      el.addEventListener('mouseleave', () => document.body.classList.remove('cursor-hover'));
    });
  }
  bindCursorHover();
  /* 2. 磁性按钮 */
  const magnets = [...document.querySelectorAll('.magnetic')].map(el => ({
    el,
    x: 0, y: 0,
    tx: 0, ty: 0,
    scale: 1, tscale: 1
  }));
  const MAG_RADIUS = 175;
  const MAG_MAX = 22;
  let magLoopRaf = null;
  function updateMagnetTargets(mouseX, mouseY) {
    magnets.forEach(m => {
      const r = m.el.getBoundingClientRect();
      const cx = r.left + r.width / 2;
      const cy = r.top + r.height / 2;
      const dx = mouseX - cx;
      const dy = mouseY - cy;
      const dist = Math.hypot(dx, dy);
      if (dist < MAG_RADIUS) {
        const strength = Math.pow(1 - dist / MAG_RADIUS, 1.25);
        const pull = 0.34 + 0.58 * strength;
        m.tx = Math.max(-MAG_MAX, Math.min(MAG_MAX, dx * 0.28 * pull));
        m.ty = Math.max(-MAG_MAX, Math.min(MAG_MAX, dy * 0.34 * pull));
        m.tscale = 1 + 0.055 * strength;
      } else {
        m.tx = 0;
        m.ty = 0;
        m.tscale = 1;
      }
    });
  }
  function magnetLoop() {
    let active = false;
    magnets.forEach(m => {
      m.x += (m.tx - m.x) * 0.18;
      m.y += (m.ty - m.y) * 0.18;
      m.scale += (m.tscale - m.scale) * 0.18;
      if (Math.abs(m.x) < 0.05 && Math.abs(m.y) < 0.05 && Math.abs(m.scale - 1) < 0.001) {
        m.x = 0; m.y = 0; m.scale = 1;
        m.el.style.transform = '';
      } else {
        m.el.style.transform = `translate3d(${m.x.toFixed(2)}px, ${m.y.toFixed(2)}px, 0) scale(${m.scale.toFixed(4)})`;
        active = true;
      }
    });
    if (active) {
      magLoopRaf = requestAnimationFrame(magnetLoop);
    } else { magLoopRaf = null; }
  }
  function kickMagnetLoop() {
    if (!magLoopRaf) { magLoopRaf = requestAnimationFrame(magnetLoop); }
  }
  window.addEventListener('mousemove', (e) => {
    updateMagnetTargets(e.clientX, e.clientY);
    kickMagnetLoop();
  }, { passive: true });
  window.addEventListener('mouseleave', () => {
    magnets.forEach(m => { m.tx = 0; m.ty = 0; m.tscale = 1; });
    kickMagnetLoop();
  });
  /* 3. 导航胶囊 */
  const navLinksWrap = document.getElementById('navLinks');
  const navPill = document.getElementById('navPill');
  const navLinks = [...navLinksWrap.querySelectorAll('.nav-link')];
  const demoSection = document.getElementById('demo');
  let activeNavLink = null;
  let isProgrammaticScroll = false;
  let programmaticTimer = null;
  let scrollDebounceTimer = null;
  const pill = {
    l: 0, r: 0, vl: 0, vr: 0,
    sy: 1, sx: 1, vsy: 0,
    startSy: 1, startSx: 1,
    targetL: 0, targetR: 0,
    phase: 'idle', dir: 1,
    startL: 0, startR: 0,
    spanL: 0, spanR: 0,
    spanT: 0, spanDur: 100,
    raf: null, lastT: 0
  };
  function applyPillStyles() {
    const width = Math.max(0, pill.r - pill.l);
    navPill.style.left = `${pill.l}px`;
    navPill.style.width = `${width}px`;
    navPill.style.transform = `scaleY(${pill.sy.toFixed(4)}) scaleX(${pill.sx.toFixed(4)})`;
  }
  function getPillMetrics(target) {
    const wrapRect = navLinksWrap.getBoundingClientRect();
    const rect = target.getBoundingClientRect();
    const left = rect.left - wrapRect.left;
    return { left, right: left + rect.width, width: rect.width };
  }
  function stopPillRaf() {
    if (pill.raf) {
      cancelAnimationFrame(pill.raf);
      pill.raf = null;
    }
  }
  function setPillInstant(target) {
    if (!target) return;
    stopPillRaf();
    const m = getPillMetrics(target);
    pill.l = m.left; pill.r = m.right;
    pill.vl = 0; pill.vr = 0;
    pill.sy = 1; pill.sx = 1; pill.vsy = 0;
    pill.targetL = m.left; pill.targetR = m.right;
    pill.phase = 'idle';
    applyPillStyles();
    navPill.classList.add('visible');
    navLinks.forEach(link => link.classList.toggle('is-active', link === target));
  }
  function hidePill() {
    stopPillRaf();
    navPill.classList.remove('visible');
    activeNavLink = null;
    navLinks.forEach(link => link.classList.remove('is-active'));
  }
  function stepSpring(pos, vel, target, k, c, h, dir, maxOut, maxIn, wallK) {
    const err = pos - target;
    const dirErr = err * dir;
    let acc = -k * err - c * vel;
    if (dirErr > maxOut) {
      acc -= dir * (dirErr - maxOut) * wallK;
      vel *= 0.992;
    } else if (dirErr < -maxIn) {
      acc -= dir * (dirErr + maxIn) * wallK * 0.85;
      vel *= 0.992;
    }
    vel += acc * h;
    pos += vel * h;
    return [pos, vel];
  }
  function tickPill(now) {
    if (!pill.lastT) pill.lastT = now;
    let dt = (now - pill.lastT) / 1000;
    pill.lastT = now;
    if (dt > 0.032) dt = 0.032;
    if (dt <= 0) dt = 0.016;
    if (pill.phase === 'span') {
      pill.spanT += dt * 1000;
      const p = Math.min(pill.spanT / pill.spanDur, 1);
      const ease = 1 - Math.pow(1 - p, 3);
      const easeDeriv = p < 1 ? (3 * Math.pow(1 - p, 2)) / (pill.spanDur / 1000) : 0;
      pill.l = pill.startL + (pill.spanL - pill.startL) * ease;
      pill.r = pill.startR + (pill.spanR - pill.startR) * ease;
      pill.vl = (pill.spanL - pill.startL) * easeDeriv;
      pill.vr = (pill.spanR - pill.startR) * easeDeriv;
      const stretch = Math.sin(p * Math.PI * 0.5);
      pill.sy = pill.startSy + (0.87 - pill.startSy) * stretch;
      pill.sx = pill.startSx + (1.045 - pill.startSx) * stretch;
      pill.vsy = 0;
      applyPillStyles();
      if (p >= 1) {
        pill.phase = 'settle';
        pill.l = pill.spanL;
        pill.r = pill.spanR;
        pill.vl = pill.vl * 0.35 + pill.dir * 65;
        pill.vr = pill.vr * 0.35 + pill.dir * 40;
        pill.sy = 0.87;
        pill.sx = 1.045;
        pill.vsy = 9.6;
      }
      pill.raf = requestAnimationFrame(tickPill);
      return;
    }
    if (pill.phase === 'settle') {
      const subSteps = 8;
      const h = dt / subSteps;
      const kPos = 760, cPos = 17.2;
      const kSy = 700, cSy = 11.2;
      for (let i = 0; i < subSteps; i++) {
        [pill.l, pill.vl] = stepSpring(pill.l, pill.vl, pill.targetL, kPos, cPos, h, pill.dir, 13, 7, 420);
        [pill.r, pill.vr] = stepSpring(pill.r, pill.vr, pill.targetR, kPos, cPos, h, pill.dir, 13, 7, 420);
        const syErr = pill.sy - 1;
        let syAcc = -kSy * syErr - cSy * pill.vsy;
        if (syErr > 0.18) {
          syAcc -= (syErr - 0.18) * 500;
          pill.vsy *= 0.96;
        } else if (syErr < -0.14) {
          syAcc += (-0.14 - syErr) * 450;
          pill.vsy *= 0.96;
        }
        pill.vsy += syAcc * h;
        pill.sy += pill.vsy * h;
      }
      pill.sx = 1 - (pill.sy - 1) * 0.36;
      applyPillStyles();
      const settled = Math.abs(pill.l - pill.targetL) < 0.14 &&
        Math.abs(pill.r - pill.targetR) < 0.14 &&
        Math.abs(pill.vl) < 0.6 &&
        Math.abs(pill.vr) < 0.6 &&
        Math.abs(pill.sy - 1) < 0.003 &&
        Math.abs(pill.vsy) < 0.06;
      if (settled) {
        pill.l = pill.targetL; pill.r = pill.targetR;
        pill.vl = 0; pill.vr = 0;
        pill.sy = 1; pill.sx = 1; pill.vsy = 0;
        pill.phase = 'idle';
        applyPillStyles();
        pill.raf = null;
        return;
      }
      pill.raf = requestAnimationFrame(tickPill);
    }
  }
  function triggerPillPop() {
    pill.phase = 'settle';
    pill.dir = 1;
    pill.sy = 1.05;
    pill.sx = 0.985;
    pill.vsy = 3.0;
    stopPillRaf();
    pill.lastT = performance.now();
    pill.raf = requestAnimationFrame(tickPill);
  }
  function moveNavPill(target, { instant = false } = {}) {
    if (!navLinksWrap || !navPill || !target) return;
    navLinks.forEach(link => link.classList.toggle('is-active', link === target));
    if (instant || !navPill.classList.contains('visible')) {
      setPillInstant(target);
      return;
    }
    const m = getPillMetrics(target);
    const curL = pill.l, curR = pill.r;
    if (Math.abs(m.left - curL) < 0.5 && Math.abs(m.right - curR) < 0.5) {
      if (pill.phase === 'idle') triggerPillPop();
      return;
    }
    const curCenter = (curL + curR) / 2;
    const toCenter = (m.left + m.right) / 2;
    const dir = toCenter >= curCenter ? 1 : -1;
    let spanL, spanR;
    if (dir >= 0) {
      spanL = Math.min(curL, m.left);
      spanR = Math.max(curR, m.right) + 5;
    } else {
      spanL = Math.min(curL, m.left) - 5;
      spanR = Math.max(curR, m.right);
    }
    if (spanR - spanL < m.width) { spanL = m.left; spanR = m.right; }
    const spanDistance = Math.max(Math.abs(spanR - curR), Math.abs(spanL - curL), 40);
    pill.startL = curL; pill.startR = curR;
    pill.startSy = pill.sy; pill.startSx = pill.sx;
    pill.spanL = spanL; pill.spanR = spanR;
    pill.targetL = m.left; pill.targetR = m.right;
    pill.dir = dir;
    pill.spanT = 0;
    pill.spanDur = Math.min(125, Math.max(92, spanDistance * 0.28));
    pill.vl = 0; pill.vr = 0; pill.vsy = 0;
    pill.phase = 'span';
    stopPillRaf();
    pill.lastT = performance.now();
    pill.raf = requestAnimationFrame(tickPill);
  }
  function clearProgrammaticLockLater(delay = 760) {
    if (programmaticTimer) clearTimeout(programmaticTimer);
    programmaticTimer = setTimeout(() => {
      isProgrammaticScroll = false;
      programmaticTimer = null;
    }, delay);
  }
  navLinks.forEach(link => {
    link.addEventListener('click', (e) => {
      const href = link.getAttribute('href');
      if (!href || !href.startsWith('#')) return;
      const targetEl = document.querySelector(href);
      if (!targetEl) return;
      e.preventDefault();
      activeNavLink = link;
      isProgrammaticScroll = true;
      if (scrollDebounceTimer) {
        clearTimeout(scrollDebounceTimer);
        scrollDebounceTimer = null;
      }
      popEl(link, 0.94);
      moveNavPill(link);
      const targetTop = targetEl.getBoundingClientRect().top + window.scrollY - 76;
      window.scrollTo({ top: Math.max(0, targetTop), behavior: 'smooth' });
      clearProgrammaticLockLater(760);
    });
  });
  window.addEventListener('resize', () => {
    if (activeNavLink && navPill.classList.contains('visible')) { setPillInstant(activeNavLink); }
  });
  const sectionIds = ['demo', 'features', 'changelog', 'faq', 'download'];
  function syncActiveNavByScroll() {
    if (isProgrammaticScroll) return;
    const vh = window.innerHeight;
    const demoTop = demoSection ? demoSection.offsetTop : 0;
    const enterThreshold = demoTop - vh * 0.34;
    if (window.scrollY < enterThreshold) {
      if (activeNavLink !== null || navPill.classList.contains('visible')) { hidePill(); }
      return;
    }
    const scrollPos = window.scrollY + vh * 0.34;
    let current = navLinks[0];
    sectionIds.forEach(id => {
      const sec = document.getElementById(id);
      if (sec && sec.offsetTop <= scrollPos) {
        const matched = navLinks.find(l => l.getAttribute('href') === `#${id}`);
        if (matched) current = matched;
      }
    });
    if (current !== activeNavLink) {
      activeNavLink = current;
      moveNavPill(activeNavLink);
    }
  }
  /* 4. 三点菜单 + 三点大弹动 */
  const moreWrap = document.getElementById('moreWrap');
  const moreTrigger = document.getElementById('moreTrigger');
  const moreMenu = document.getElementById('moreMenu');
  let menuOpen = false;
  const ms = {
    x: 14, y: -12,
    sx: 0.36, sy: 0.28,
    vx: 0, vy: 0, vsx: 0, vsy: 0,
    targetX: 0, targetY: 0, targetSx: 1, targetSy: 1,
    kPos: 185, cPos: 11.2,
    kScale: 205, cScale: 8.2,
    opacity: 0, targetOpacity: 0,
    radius: 40, targetRadius: 24,
    vRadius: 0, kRadius: 210, cRadius: 8.8,
    raf: null, lastT: 0,
    closing: false
  };
  function bounceMoreDots() {
    const dots = moreTrigger.querySelector('.more-dots');
    if (!dots || !dots.animate) return;
    dots.animate([
      { transform: 'translate3d(0,0,0) rotate(0deg) scale(1)' },
      { transform: 'translate3d(-6px,4px,0) rotate(-7deg) scale(1.14)', offset: 0.14 },
      { transform: 'translate3d(7px,-5px,0) rotate(7deg) scale(1.16)', offset: 0.3 },
      { transform: 'translate3d(-5px,-4px,0) rotate(-5deg) scale(1.1)', offset: 0.46 },
      { transform: 'translate3d(4px,4px,0) rotate(4deg) scale(1.08)', offset: 0.62 },
      { transform: 'translate3d(-2.5px,-2px,0) rotate(-2.5deg) scale(1.04)', offset: 0.78 },
      { transform: 'translate3d(1px,1px,0) rotate(1deg) scale(1.015)', offset: 0.9 },
      { transform: 'translate3d(0,0,0) rotate(0deg) scale(1)', offset: 1 }
    ], {
      duration: 1150,
      easing: 'cubic-bezier(0.22, 1.22, 0.36, 1)'
    });
  }
  function positionMoreMenu() {
    const r = moreTrigger.getBoundingClientRect();
    const w = moreMenu.offsetWidth || 248;
    const h = moreMenu.offsetHeight || 188;
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    let left = r.right - w + 6;
    left = Math.max(12, Math.min(left, vw - w - 12));
    const top = Math.max(12, Math.min(r.bottom + 12, vh - h - 12));
    moreMenu.style.left = `${left}px`;
    moreMenu.style.top = `${top}px`;
    const originX = Math.max(14, Math.min(w - 14, r.left + r.width / 2 - left));
    moreMenu.style.transformOrigin = `${originX}px 0px`;
  }
  function applyMenuStyles() {
    const sx = Math.max(0.2, Math.min(1.18, ms.sx));
    const sy = Math.max(0.2, Math.min(1.18, ms.sy));
    const rad = Math.max(18, Math.min(52, ms.radius));
    moreMenu.style.transform = `translate3d(${ms.x.toFixed(2)}px, ${ms.y.toFixed(2)}px, 0) scale(${sx.toFixed(4)}, ${sy.toFixed(4)})`;
    moreMenu.style.opacity = ms.opacity.toFixed(3);
    moreMenu.style.borderRadius = `${rad.toFixed(1)}px`;
  }
  function stopMenuRaf() {
    if (ms.raf) {
      cancelAnimationFrame(ms.raf);
      ms.raf = null;
    }
  }
  function springStep(pos, vel, target, k, c, h) {
    const a = -k * (pos - target) - c * vel;
    vel += a * h;
    pos += vel * h;
    return [pos, vel];
  }
  function tickMenu(now) {
    if (!ms.raf) return;
    if (!ms.lastT) ms.lastT = now;
    let dt = (now - ms.lastT) / 1000;
    ms.lastT = now;
    if (dt > 0.032) dt = 0.032;
    if (dt <= 0) dt = 0.016;
    const subSteps = 10;
    const h = dt / subSteps;
    for (let i = 0; i < subSteps; i++) {
      [ms.x, ms.vx] = springStep(ms.x, ms.vx, ms.targetX, ms.kPos, ms.cPos, h);
      [ms.y, ms.vy] = springStep(ms.y, ms.vy, ms.targetY, ms.kPos, ms.cPos, h);
      [ms.sx, ms.vsx] = springStep(ms.sx, ms.vsx, ms.targetSx, ms.kScale, ms.cScale, h);
      [ms.sy, ms.vsy] = springStep(ms.sy, ms.vsy, ms.targetSy, ms.kScale, ms.cScale, h);
      [ms.radius, ms.vRadius] = springStep(ms.radius, ms.vRadius, ms.targetRadius, ms.kRadius, ms.cRadius, h);
    }
    if (ms.sx > 1.17) { ms.sx = 1.17; ms.vsx *= 0.55; }
    if (ms.sx < 0.2) { ms.sx = 0.2; ms.vsx *= 0.55; }
    if (ms.sy > 1.17) { ms.sy = 1.17; ms.vsy *= 0.55; }
    if (ms.sy < 0.2) { ms.sy = 0.2; ms.vsy *= 0.55; }
    const rate = ms.targetOpacity > ms.opacity ? 26 : 8.5;
    const alpha = 1 - Math.exp(-dt * rate);
    ms.opacity += (ms.targetOpacity - ms.opacity) * alpha;
    applyMenuStyles();
    const settled = Math.abs(ms.x - ms.targetX) < 0.08 &&
      Math.abs(ms.y - ms.targetY) < 0.08 &&
      Math.abs(ms.vx) < 0.35 &&
      Math.abs(ms.vy) < 0.35 &&
      Math.abs(ms.sx - ms.targetSx) < 0.0016 &&
      Math.abs(ms.sy - ms.targetSy) < 0.0016 &&
      Math.abs(ms.vsx) < 0.035 &&
      Math.abs(ms.vsy) < 0.035 &&
      Math.abs(ms.radius - ms.targetRadius) < 0.05 &&
      Math.abs(ms.vRadius) < 0.6 &&
      Math.abs(ms.opacity - ms.targetOpacity) < 0.006;
    if (settled) {
      ms.x = ms.targetX; ms.y = ms.targetY;
      ms.vx = 0; ms.vy = 0;
      ms.sx = ms.targetSx; ms.sy = ms.targetSy;
      ms.vsx = 0; ms.vsy = 0;
      ms.radius = ms.targetRadius; ms.vRadius = 0;
      ms.opacity = ms.targetOpacity;
      applyMenuStyles();
      ms.raf = null;
      ms.lastT = 0;
      if (ms.closing) {
        ms.closing = false;
        moreMenu.classList.remove('is-open');
        moreMenu.style.visibility = 'hidden';
        moreMenu.style.pointerEvents = 'none';
      }
      return;
    }
    ms.raf = requestAnimationFrame(tickMenu);
  }
  function startMenuLoop() {
    stopMenuRaf();
    ms.lastT = performance.now();
    ms.raf = requestAnimationFrame(tickMenu);
  }
  function openMoreMenu() {
    if (menuOpen) return;
    menuOpen = true;
    ms.closing = false;
    positionMoreMenu();
    moreTrigger.classList.add('is-open');
    moreTrigger.setAttribute('aria-expanded', 'true');
    moreMenu.setAttribute('aria-hidden', 'false');
    moreMenu.style.visibility = 'visible';
    moreMenu.style.pointerEvents = 'auto';
    moreMenu.classList.add('is-open');
    if (ms.opacity < 0.12) {
      ms.x = 14; ms.y = -12;
      ms.sx = 0.36; ms.sy = 0.28;
      ms.vx = -40; ms.vy = 60;
      ms.vsx = 2.6; ms.vsy = 3.4;
      ms.radius = 40; ms.vRadius = 40;
      ms.opacity = 0;
    }
    ms.targetX = 0;
    ms.targetY = 0;
    ms.targetSx = 1;
    ms.targetSy = 1;
    ms.targetRadius = 24;
    ms.targetOpacity = 1;
    ms.kPos = 185;
    ms.cPos = 11.2;
    ms.kScale = 205;
    ms.cScale = 8.2;
    ms.kRadius = 210;
    ms.cRadius = 8.8;
    startMenuLoop();
  }
  function closeMoreMenu() {
    if (!menuOpen) return;
    menuOpen = false;
    moreTrigger.classList.remove('is-open');
    moreTrigger.setAttribute('aria-expanded', 'false');
    moreMenu.setAttribute('aria-hidden', 'true');
    moreMenu.style.pointerEvents = 'none';
    ms.closing = true;
    ms.targetX = 12;
    ms.targetY = -10;
    ms.targetSx = 0.38;
    ms.targetSy = 0.3;
    ms.targetRadius = 40;
    ms.targetOpacity = 0;
    ms.kPos = 250;
    ms.cPos = 18.5;
    ms.kScale = 260;
    ms.cScale = 15.5;
    ms.kRadius = 260;
    ms.cRadius = 16;
    startMenuLoop();
  }
  moreTrigger.addEventListener('click', (e) => {
    e.stopPropagation();
    popEl(moreTrigger, 0.9);
    bounceMoreDots();
    if (menuOpen) closeMoreMenu();
    else openMoreMenu();
  });
  moreMenu.querySelectorAll('a').forEach(a => {
    a.addEventListener('click', () => closeMoreMenu());
  });
  document.addEventListener('click', (e) => {
    if (!moreWrap.contains(e.target) && !moreMenu.contains(e.target)) { closeMoreMenu(); }
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeMoreMenu();
  });
  window.addEventListener('resize', () => {
    if (menuOpen) positionMoreMenu();
  });
  /* 5. Toast + 复制 */
  const toastEl = document.getElementById('toast');
  let toastTimer = null;
  function showToast(text) {
    toastEl.textContent = text;
    toastEl.classList.add('visible');
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      toastEl.classList.remove('visible');
    }, 1900);
  }
  async function copyEmail() {
    const email = '2892065430@qq.com';
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(email);
      } else {
        const ta = document.createElement('textarea');
        ta.value = email;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
      }
      showToast('已复制邮箱：' + email);
    } catch { showToast('复制失败，请手动复制：' + email); }
  }
  document.getElementById('copyEmailBtn').addEventListener('click', (e) => {
    e.stopPropagation();
    copyEmail();
    closeMoreMenu();
  });
  async function copyLink() {
    const url = location.href;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(url);
      } else {
        const ta = document.createElement('textarea');
        ta.value = url;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
      }
      showToast('已复制当前页面链接');
    } catch { showToast('复制失败，请手动复制'); }
  }
  document.getElementById('copyLinkBtn').addEventListener('click', (e) => {
    e.stopPropagation();
    copyLink();
    closeMoreMenu();
  });
  document.getElementById('menuTopBtn').addEventListener('click', (e) => {
    e.stopPropagation();
    closeMoreMenu();
    isProgrammaticScroll = true;
    if (scrollDebounceTimer) {
      clearTimeout(scrollDebounceTimer);
      scrollDebounceTimer = null;
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
    clearProgrammaticLockLater(720);
  });
  /* 6. 视差与滚动 */
  const visualCard = document.getElementById('visualCard');
  window.addEventListener('mousemove', (e) => {
    const nx = (e.clientX / window.innerWidth - 0.5) * 2;
    const ny = (e.clientY / window.innerHeight - 0.5) * 2;
    visualCard.style.transform = `rotateY(${nx * 8}deg) rotateX(${-ny * 8}deg) translateZ(0)`;
  });
  const heroCopy = document.getElementById('heroCopy');
  const heroVisual = document.querySelector('.hero-visual');
  const scrollHint = document.querySelector('.scroll-hint');
  const manifestoInner = document.getElementById('manifestoInner');
  const backToTop = document.getElementById('backToTop');
  let scrollTicking = false;
  let lastHeroProgress = -1;
  function updateOnScrollFrame() {
    scrollTicking = false;
    const y = window.scrollY;
    const vh = window.innerHeight;
    if (y > 360) backToTop.classList.add('visible');
    else backToTop.classList.remove('visible');
    const progress = Math.min(Math.max(y / (vh * 0.72), 0), 1);
    if (Math.abs(progress - lastHeroProgress) > 0.004 || progress === 0 || progress === 1) {
      lastHeroProgress = progress;
      const blur = progress * 16;
      const opacity = 1 - progress * 0.92;
      const scale = 1 - progress * 0.06;
      const translate = progress * -34;
      heroCopy.style.filter = `blur(${blur}px)`;
      heroCopy.style.opacity = opacity;
      heroCopy.style.transform = `translateY(${translate}px) scale(${scale})`;
      if (heroVisual) {
        heroVisual.style.filter = `blur(${blur * 0.82}px)`;
        heroVisual.style.opacity = opacity;
        heroVisual.style.transform = `translateY(${translate * 0.8}px) scale(${scale})`;
      }
      if (scrollHint) scrollHint.style.opacity = Math.max(0, 1 - progress * 2.2);
    }
    const rect = manifestoInner.getBoundingClientRect();
    const centerY = rect.top + rect.height / 2;
    const viewCenter = vh * 0.5;
    const startClearY = viewCenter + vh * 0.38;
    let mProgress;
    if (centerY <= viewCenter) {
      mProgress = 1;
    } else if (centerY >= startClearY) {
      mProgress = 0;
    } else { mProgress = (startClearY - centerY) / (startClearY - viewCenter); }
    const eased = mProgress * mProgress * (3 - 2 * mProgress);
    manifestoInner.style.opacity = String(0.14 + eased * 0.86);
    manifestoInner.style.filter = `blur(${(1 - eased) * 16}px)`;
    manifestoInner.style.transform = `scale(${0.92 + eased * 0.08})`;
  }
  function requestScrollFrame() {
    if (!scrollTicking) {
      scrollTicking = true;
      requestAnimationFrame(updateOnScrollFrame);
    }
  }
  window.addEventListener('scroll', () => {
    if (menuOpen && !isProgrammaticScroll) closeMoreMenu();
    requestScrollFrame();
    if (scrollDebounceTimer) clearTimeout(scrollDebounceTimer);
    scrollDebounceTimer = setTimeout(() => {
      scrollDebounceTimer = null;
      syncActiveNavByScroll();
    }, 110);
  }, { passive: true });
  updateOnScrollFrame();
  syncActiveNavByScroll();
  function jellyBackToTop() {
    if (!backToTop.animate) return;
    backToTop.animate([
      { transform: 'translate3d(0,0,0) scale(1, 1)' },
      { transform: 'translate3d(0,-2px,0) scale(1.16, 0.86)', offset: 0.14 },
      { transform: 'translate3d(0,2px,0) scale(0.9, 1.12)', offset: 0.32 },
      { transform: 'translate3d(0,-1px,0) scale(1.07, 0.95)', offset: 0.5 },
      { transform: 'translate3d(0,0.5px,0) scale(0.97, 1.03)', offset: 0.68 },
      { transform: 'translate3d(0,0,0) scale(1.02, 0.99)', offset: 0.84 },
      { transform: 'translate3d(0,0,0) scale(1, 1)', offset: 1 }
    ], {
      duration: 1150,
      easing: 'cubic-bezier(0.22, 1.25, 0.36, 1)'
    });
  }
  backToTop.addEventListener('click', () => {
    jellyBackToTop();
    isProgrammaticScroll = true;
    if (scrollDebounceTimer) {
      clearTimeout(scrollDebounceTimer);
      scrollDebounceTimer = null;
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
    clearProgrammaticLockLater(720);
  });
  /* 7. Reveal */
  const io = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('in');
        io.unobserve(entry.target);
      }
    });
  }, { threshold: 0.14 });

  let introDone = false;
  function observeReveals() {
    if (!introDone) return;
    document.querySelectorAll('.reveal:not(.in)').forEach(el => io.observe(el));
  }
  /* 8. 卡片聚光（覆盖所有带渐变的框） */
  const GLOW_SELECTOR = ['.bento-card', '.score-card', '.demo-shell', '.score-compare', '.leaderboard', '.demo-controls', '.release-card', '.faq-item'] .join(',');
  function bindGlow(root = document) {
    root.querySelectorAll(GLOW_SELECTOR).forEach(card => {
      if (card.dataset.glowBound) return;
      card.dataset.glowBound = '1';
      card.addEventListener('mousemove', (e) => {
        const r = card.getBoundingClientRect();
        card.style.setProperty('--mx', `${e.clientX - r.left}px`);
        card.style.setProperty('--my', `${e.clientY - r.top}px`);
      });
    });
  }
  bindGlow();
  /* 9. 排行榜 */
  const students = [
    { name: '林知夏', tag: '班长', score: 128 },
    { name: '陈屿', tag: '学习委员', score: 120 },
    { name: '周眠', tag: '体育委员', score: 112 },
    { name: '苏禾', tag: '文艺委员', score: 104 }
  ];
  const listEl = document.getElementById('leaderboardList');
  const rowMap = new Map();
  function ensureRows() {
    students.forEach(s => {
      if (rowMap.has(s.name)) return;
      const row = document.createElement('div');
      row.className = 'student-row';
      row.dataset.name = s.name;
      row.innerHTML = `
        <div class="rank-badge"></div>
        <div>
          <span class="student-name">${s.name}</span>
          <span class="student-tag">${s.tag}</span>
        </div>
        <div class="score-wrap">
          <span class="score-num"></span>
        </div>
      `;
      rowMap.set(s.name, row);
    });
  }
  function renderLeaderboard(bumpName = null, animate = false) {
    ensureRows();
    const sorted = [...students].sort((a, b) => b.score - a.score);
    const oldRects = new Map();
    if (animate) {
      sorted.forEach(s => {
        const row = rowMap.get(s.name);
        oldRects.set(s.name, row.getBoundingClientRect());
      });
    }
    sorted.forEach((s, idx) => {
      const row = rowMap.get(s.name);
      row.querySelector('.rank-badge').textContent = String(idx + 1);
      row.querySelector('.score-num').textContent = String(s.score);
      listEl.appendChild(row);
    });
    if (animate) {
      sorted.forEach((s, idx) => {
        const row = rowMap.get(s.name);
        const oldRect = oldRects.get(s.name);
        const newRect = row.getBoundingClientRect();
        const dy = oldRect ? oldRect.top - newRect.top : 0;
        if (Math.abs(dy) > 0.5 && row.animate) {
          row.animate([
            { transform: `translateY(${dy}px) scale(1.015)` },
            { transform: 'translateY(0) scale(1)' }
          ], {
            duration: 560,
            easing: 'cubic-bezier(0.34, 1.56, 0.64, 1)'
          });
        } else if (row.animate && idx === 0) {
          row.animate([
            { transform: 'scale(0.985)' },
            { transform: 'scale(1.015)' },
            { transform: 'scale(1)' }
          ], {
            duration: 420,
            easing: 'cubic-bezier(0.34, 1.78, 0.64, 1)'
          });
        }
        if (s.name === bumpName) {
          const scoreEl = row.querySelector('.score-num');
          scoreEl.classList.add('bump');
          row.classList.add('flash');
          setTimeout(() => {
            scoreEl.classList.remove('bump');
            row.classList.remove('flash');
          }, 320);
        }
      });
    } else {
      sorted.forEach(s => {
        const row = rowMap.get(s.name);
        if (s.name === bumpName) {
          const scoreEl = row.querySelector('.score-num');
          scoreEl.classList.add('bump');
          setTimeout(() => scoreEl.classList.remove('bump'), 320);
        }
      });
    }
  }
  renderLeaderboard(null, false);
  document.getElementById('reasonGrid').addEventListener('click', (e) => {
    const btn = e.target.closest('.reason-btn');
    if (!btn) return;
    if (btn.animate) {
      btn.animate([
        { transform: 'scale(1)' },
        { transform: 'scale(0.9)' },
        { transform: 'scale(1.07)' },
        { transform: 'scale(1)' }
      ], {
        duration: 380,
        easing: 'cubic-bezier(0.34, 1.8, 0.64, 1)'
      });
    }
    const { name, delta } = btn.dataset;
    const stu = students.find(s => s.name === name);
    if (!stu) return;
    stu.score += Number(delta);
    renderLeaderboard(name, true);
  });
  /* 10. 成绩对比 + 双文件导入 */
  const scoreData = {
    math: {
      avg: 86.4, avgLast: '上次 81.8', avgDelta: '+4.6', up: true,
      kingName: '林知夏', kingScore: '98 分 · 班级第 1',
      progress: [
        { name: '陈屿', delta: '+14' },
        { name: '周眠', delta: '+9' },
        { name: '苏禾', delta: '+6' }
      ],
      regress: [
        { name: '许言', delta: '-7' },
        { name: '沈念', delta: '-5' },
        { name: '江川', delta: '-3' }
      ]
    },
    chinese: {
      avg: 84.1, avgLast: '上次 82.7', avgDelta: '+1.4', up: true,
      kingName: '苏禾', kingScore: '96 分 · 班级第 1',
      progress: [
        { name: '苏禾', delta: '+11' },
        { name: '林知夏', delta: '+7' },
        { name: '许言', delta: '+5' }
      ],
      regress: [
        { name: '陈屿', delta: '-6' },
        { name: '周眠', delta: '-4' },
        { name: '江川', delta: '-2' }
      ]
    },
    english: {
      avg: 88.2, avgLast: '上次 85.6', avgDelta: '+2.6', up: true,
      kingName: '陈屿', kingScore: '97 分 · 班级第 1',
      progress: [
        { name: '林知夏', delta: '+10' },
        { name: '陈屿', delta: '+8' },
        { name: '周眠', delta: '+6' }
      ],
      regress: [
        { name: '沈念', delta: '-8' },
        { name: '苏禾', delta: '-3' },
        { name: '许言', delta: '-2' }
      ]
    },
    physics: {
      avg: 79.5, avgLast: '上次 80.9', avgDelta: '-1.4', up: false,
      kingName: '周眠', kingScore: '94 分 · 班级第 1',
      progress: [
        { name: '周眠', delta: '+12' },
        { name: '江川', delta: '+8' },
        { name: '陈屿', delta: '+4' }
      ],
      regress: [
        { name: '林知夏', delta: '-6' },
        { name: '苏禾', delta: '-5' },
        { name: '沈念', delta: '-4' }
      ]
    }
  };
  const avgNowEl = document.getElementById('avgNow');
  const avgLastEl = document.getElementById('avgLast');
  const avgDeltaEl = document.getElementById('avgDelta');
  const kingNameEl = document.getElementById('kingName');
  const kingScoreEl = document.getElementById('kingScore');
  const progressListEl = document.getElementById('progressList');
  const regressListEl = document.getElementById('regressList');
  let currentAvg = 86.4;
  let avgAnimRaf = null;
  function animateAvgTo(target, instant = false) {
    if (avgAnimRaf) {
      cancelAnimationFrame(avgAnimRaf);
      avgAnimRaf = null;
    }
    if (instant) {
      currentAvg = target;
      avgNowEl.textContent = target.toFixed(1);
      return;
    }
    const from = currentAvg;
    const start = performance.now();
    const duration = 480;
    function step(now) {
      const p = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      const value = from + (target - from) * eased;
      currentAvg = value;
      avgNowEl.textContent = value.toFixed(1);
      if (p < 1) {
        avgAnimRaf = requestAnimationFrame(step);
      } else {
        currentAvg = target;
        avgNowEl.textContent = target.toFixed(1);
        avgAnimRaf = null;
      }
    }
    avgAnimRaf = requestAnimationFrame(step);
    if (avgNowEl.animate) {
      avgNowEl.animate([
        { transform: 'scale(1)' },
        { transform: 'scale(1.14)' },
        { transform: 'scale(1)' }
      ], {
        duration: 480,
        easing: 'cubic-bezier(0.34, 1.7, 0.64, 1)'
      });
    }
  }
  function buildCompareRows(container, items, type) {
    if (!items || !items.length) {
      container.innerHTML = `
        <div class="compare-row">
          <strong>暂无</strong>
          <span class="delta flat">—</span>
        </div>
      `;
      return;
    }
    container.innerHTML = items.map(item => `
      <div class="compare-row">
        <strong>${item.name}</strong>
        <span class="delta ${type === 'up' ? 'up' : 'down'}">${item.delta}</span>
      </div>
    `).join('');
    [...container.querySelectorAll('.compare-row')].forEach((row, i) => {
      if (!row.animate) return;
      row.animate([
        { opacity: 0, transform: 'translateY(10px) scale(0.95)' },
        { opacity: 1, transform: 'translateY(0) scale(1.03)' },
        { opacity: 1, transform: 'translateY(0) scale(1)' }
      ], {
        duration: 480,
        delay: i * 45,
        easing: 'cubic-bezier(0.34, 1.65, 0.64, 1)',
        fill: 'backwards'
      });
    });
  }
  function renderScoreCompare(key, animate = true) {
    const d = scoreData[key] || scoreData.math;
    animateAvgTo(d.avg, !animate);
    avgLastEl.textContent = d.avgLast;
    avgDeltaEl.textContent = d.avgDelta;
    avgDeltaEl.className = `delta ${d.up ? 'up' : 'down'}`;
    if (animate && avgDeltaEl.animate) {
      avgDeltaEl.animate([
        { transform: 'scale(1)' },
        { transform: 'scale(1.18)' },
        { transform: 'scale(1)' }
      ], { duration: 420, easing: 'cubic-bezier(0.34, 1.78, 0.64, 1)' });
    }
    kingNameEl.textContent = d.kingName;
    kingScoreEl.textContent = d.kingScore;
    if (animate && kingNameEl.animate) {
      kingNameEl.animate([
        { opacity: 0, transform: 'translateY(6px) scale(0.96)' },
        { opacity: 1, transform: 'translateY(0) scale(1.05)' },
        { opacity: 1, transform: 'translateY(0) scale(1)' }
      ], { duration: 460, easing: 'cubic-bezier(0.34, 1.65, 0.64, 1)' });
    }
    buildCompareRows(progressListEl, d.progress, 'up');
    buildCompareRows(regressListEl, d.regress, 'down');
  }
  const subjectTabs = document.getElementById('subjectTabs');
  const scoreGrid = document.getElementById('scoreGrid');
  const importBtn = document.getElementById('importScoreBtn');
  let currentSubjectKey = 'math';
  let scoreRevealed = false;
  subjectTabs.addEventListener('click', (e) => {
    const btn = e.target.closest('.subject-tab');
    if (!btn) return;
    subjectTabs.querySelectorAll('.subject-tab').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    currentSubjectKey = btn.dataset.subject;
    popEl(btn, 0.92);
    renderScoreCompare(currentSubjectKey, true);
  });
  function revealScoreCompare() {
    if (scoreRevealed) return;
    scoreRevealed = true;
    subjectTabs.classList.remove('is-hidden');
    scoreGrid.classList.remove('is-hidden');
    requestAnimationFrame(() => {
      if (scoreGrid.animate) {
        scoreGrid.animate([
          { opacity: 0, transform: 'translateY(18px) scale(0.96)' },
          { opacity: 1, transform: 'translateY(0) scale(1.03)', offset: 0.62 },
          { opacity: 1, transform: 'translateY(0) scale(1)' }
        ], {
          duration: 760,
          easing: 'cubic-bezier(0.22, 1.35, 0.36, 1)'
        });
      }
      if (subjectTabs.animate) {
        subjectTabs.animate([
          { opacity: 0, transform: 'translateY(8px) scale(0.95)' },
          { opacity: 1, transform: 'translateY(0) scale(1.02)' },
          { opacity: 1, transform: 'translateY(0) scale(1)' }
        ], {
          duration: 620,
          easing: 'cubic-bezier(0.34, 1.56, 0.64, 1)'
        });
      }
    });
  }
  function importDemoScores() {
    const lastRows = [
      ['林知夏', 90], ['陈屿', 78], ['周眠', 82], ['苏禾', 77],
      ['许言', 80], ['沈念', 76], ['江川', 75]
    ];
    const nowRows = [
      ['林知夏', 96], ['陈屿', 92], ['周眠', 88], ['苏禾', 85],
      ['许言', 72], ['沈念', 70], ['江川', 74]
    ];
    const avgNow = nowRows.reduce((s, r) => s + r[1], 0) / nowRows.length;
    const avgLast = lastRows.reduce((s, r) => s + r[1], 0) / lastRows.length;
    const delta = avgNow - avgLast;
    const king = [...nowRows].sort((a, b) => b[1] - a[1])[0];
    const lastMap = new Map(lastRows);
    const diffs = nowRows.map(([name, score]) => ({
      name,
      delta: score - (lastMap.get(name) || score)
    }));
    const progress = diffs.filter(d => d.delta > 0).sort((a, b) => b.delta - a.delta).slice(0, 3);
    const regress = diffs.filter(d => d.delta < 0).sort((a, b) => a.delta - b.delta).slice(0, 3);
    const fmt = n => `${n >= 0 ? '+' : ''}${Math.round(n)}`;
    scoreData[currentSubjectKey] = {
      avg: Number(avgNow.toFixed(1)),
      avgLast: `上次 ${avgLast.toFixed(1)}`,
      avgDelta: `${delta >= 0 ? '+' : ''}${delta.toFixed(1)}`,
      up: delta >= 0,
      kingName: king[0],
      kingScore: `${king[1]} 分 · 班级第 1`,
      progress: progress.map(p => ({ name: p.name, delta: fmt(p.delta) })),
      regress: regress.map(p => ({ name: p.name, delta: fmt(p.delta) }))
    };
    revealScoreCompare();
    renderScoreCompare(currentSubjectKey, true);
    importBtn.classList.add('is-open');
    showToast('已一键导入成绩并完成对比');
    popEl(importBtn, 0.92);
  }
  importBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    importDemoScores();
  });
  renderScoreCompare('math', false);
  /* 11. 手风琴：标题不弹，展开/关闭都回弹 */
  function springHeightStep(pos, vel, target, k, c, h) {
    const a = -k * (pos - target) - c * vel;
    vel += a * h;
    pos += vel * h;
    return [pos, vel];
  }
  function animateAccordion(details) {
    const panel = details.querySelector(':scope > .accordion-panel');
    const inner = panel ? panel.querySelector(':scope > .accordion-inner') : null;
    if (!panel) return;
    if (details._raf) {
      cancelAnimationFrame(details._raf);
      details._raf = null;
    }
    if (details._animTimer) {
      clearTimeout(details._animTimer);
      details._animTimer = null;
    }
    if (inner && inner.getAnimations) { inner.getAnimations().forEach(a => a.cancel()); }
    const isOpen = details.classList.contains('is-open');
    if (!isOpen) {
      details.open = true;
      if (inner && inner.animate) {
        inner.animate([
          { transform: 'translate3d(0,-8px,0) scale(0.94)', opacity: 0 },
          { transform: 'translate3d(0,3px,0) scale(1.04)', opacity: 1, offset: 0.55 },
          { transform: 'translate3d(0,0,0) scale(0.985)', opacity: 1, offset: 0.8 },
          { transform: 'translate3d(0,0,0) scale(1)', opacity: 1 }
        ], {
          duration: 720,
          easing: 'cubic-bezier(0.22, 1.35, 0.36, 1)'
        });
      }
      details.classList.add('is-open');
      const startH = panel.getBoundingClientRect().height;
      const targetH = panel.scrollHeight;
      let pos = startH;
      let vel = 260;
      let last = performance.now();
      const k = 210;
      const c = 13.0;
      panel.style.height = `${startH}px`;
      function tickOpen(now) {
        if (!details.classList.contains('is-open')) return;
        let dt = (now - last) / 1000;
        last = now;
        if (dt > 0.032) dt = 0.032;
        if (dt <= 0) dt = 0.016;
        const sub = 8;
        const h = dt / sub;
        for (let i = 0; i < sub; i++) { [pos, vel] = springHeightStep(pos, vel, targetH, k, c, h); }
        const maxH = targetH * 1.09 + 18;
        if (pos > maxH) { pos = maxH; vel *= 0.35; }
        if (pos < 0) { pos = 0; vel *= 0.3; }
        panel.style.height = `${pos.toFixed(2)}px`;
        const settled = Math.abs(pos - targetH) < 0.4 && Math.abs(vel) < 2.2;
        if (settled) {
          panel.style.height = 'auto';
          details._raf = null;
          return;
        }
        details._raf = requestAnimationFrame(tickOpen);
      }
      details._raf = requestAnimationFrame(tickOpen);
      details._animTimer = setTimeout(() => {
        if (details.classList.contains('is-open') && panel.style.height !== 'auto') {
          panel.style.height = 'auto';
          if (details._raf) {
            cancelAnimationFrame(details._raf);
            details._raf = null;
          }
        }
      }, 1000);
    } else {
      if (inner && inner.animate) {
        inner.animate([
          { transform: 'translate3d(0,0,0) scale(1)', opacity: 1 },
          { transform: 'translate3d(0,-2px,0) scale(1.025, 0.975)', opacity: 1, offset: 0.3 },
          { transform: 'translate3d(0,4px,0) scale(0.96, 1.04)', opacity: 0.85, offset: 0.62 },
          { transform: 'translate3d(0,0,0) scale(0.94)', opacity: 0 }
        ], {
          duration: 620,
          easing: 'cubic-bezier(0.34, 1.56, 0.64, 1)'
        });
      }
      details.classList.remove('is-open');
      const startH = panel.getBoundingClientRect().height;
      let pos = startH;
      let vel = -380;
      let bounces = 0;
      let last = performance.now();
      const k = 170;
      const c = 10.5;
      panel.style.height = `${startH}px`;
      function tickClose(now) {
        if (details.classList.contains('is-open')) return;
        let dt = (now - last) / 1000;
        last = now;
        if (dt > 0.032) dt = 0.032;
        if (dt <= 0) dt = 0.016;
        const sub = 8;
        const h = dt / sub;
        for (let i = 0; i < sub; i++) { [pos, vel] = springHeightStep(pos, vel, 0, k, c, h); }
        if (pos < 0 && bounces < 2) {
          pos = 0;
          vel = Math.abs(vel) * 0.66 + 36;
          bounces++;
        }
        if (pos < 0) pos = 0;
        panel.style.height = `${pos.toFixed(2)}px`;
        const settled = bounces >= 2 && Math.abs(pos) < 0.6 && Math.abs(vel) < 3.0;
        if (settled) {
          details.open = false;
          panel.style.height = '';
          details._raf = null;
          return;
        }
        details._raf = requestAnimationFrame(tickClose);
      }
      details._raf = requestAnimationFrame(tickClose);
      details._animTimer = setTimeout(() => {
        if (!details.classList.contains('is-open')) {
          details.open = false;
          panel.style.height = '';
          if (details._raf) {
            cancelAnimationFrame(details._raf);
            details._raf = null;
          }
        }
      }, 1300);
    }
  }
  document.addEventListener('click', (e) => {
    const summary = e.target.closest('summary');
    if (!summary) return;
    const details = summary.closest('details.release-card, details.faq-item');
    if (!details) return;
    e.preventDefault();
    // 标题不弹，只让展开框回弹
    animateAccordion(details);
  });
  /* 12. 更新日志 */
  const changelogList = document.getElementById('changelogList');
  const fallbackReleases = [
    {
      tag_name: 'v3.0',
      name: 'PickOS 3.0',
      published_at: '2026-01-01T00:00:00Z',
      html_url: 'https://github.com/wuweijia-star/PickOS/releases/latest',
      body: '• 新增首页看板：便签、日历、高考倒计时、设备监控与签到\n• 新增 20 级经验体系与 40+ 成就系统\n• 支持密码保护与 U 盘插入智能解锁\n• 支持深色 / 浅色 / 自定义主题切换\n• 安装过程免管理员权限，不触发 UAC 拦截'
    },
    {
      tag_name: 'v2.2',
      name: 'PickOS 2.2',
      published_at: '2025-10-01T00:00:00Z',
      html_url: 'https://github.com/wuweijia-star/PickOS/releases',
      body: '• 成绩总览新增本次与上次对比、进步 / 退步榜\n• 新增单科王与考试加分规则\n• 优化连续批量积分录入与事由管理\n• 支持导出 Excel 与自动备份'
    },
    {
      tag_name: 'v2.0',
      name: 'PickOS 2.0',
      published_at: '2025-06-01T00:00:00Z',
      html_url: 'https://github.com/wuweijia-star/PickOS/releases',
      body: '• 新增首次启动引导与一键配置\n• 新增内置在线更新与多镜像加速下载\n• 新增存储空间分析\n• 完全离线运行，数据保存在本机 user/ 目录'
    }
  ];
  function formatDate(iso) {
    if (!iso) return '';
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return '';
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  }
  function escapeHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }
  function formatReleaseBody(body) {
    return escapeHtml(body || '')
      .replace(/^###\s*(.+)$/gm, '【$1】')
      .replace(/^##\s*(.+)$/gm, '【$1】')
      .replace(/^\s*[-*]\s+/gm, '• ')
      .replace(/\*\*(.+?)\*\*/g, '$1')
      .replace(/`([^`]+)`/g, '$1')
      .trim();
  }
  function renderReleases(list) {
    if (!Array.isArray(list) || !list.length) {
      changelogList.innerHTML = `
        <details class="release-card reveal">
          <summary>
            <div class="release-meta">
              <span class="release-version">暂无记录</span>
            </div>
          </summary>
          <div class="accordion-panel">
            <div class="accordion-inner release-content">
              <div class="release-body">暂无更新记录。</div>
            </div>
          </div>
        </details>
      `;
      observeReveals();
      bindCursorHover(changelogList);
      return;
    }
    changelogList.innerHTML = list.slice(0, 5).map((rel, index) => {
      const version = escapeHtml(rel.tag_name || rel.name || 'Release');
      const title = escapeHtml(rel.name || rel.tag_name || '版本更新');
      const date = formatDate(rel.published_at);
      const body = formatReleaseBody(rel.body || '暂无更新说明');
      const url = rel.html_url || 'https://github.com/wuweijia-star/PickOS/releases';
      return `
        <details class="release-card reveal">
          <summary>
            <div class="release-meta">
              <span class="release-version">${version}</span>
              ${index === 0 ? '<span class="release-badge-latest">最新</span>' : ''}
              ${date ? `<span class="release-date">${date}</span>` : ''}
            </div>
          </summary>
          <div class="accordion-panel">
            <div class="accordion-inner release-content">
              <div class="release-title">${title}</div>
              <div class="release-body">${body}</div>
              <div class="release-actions">
                <a class="release-link" href="${escapeHtml(url)}" target="_blank" rel="noopener">查看详情 ↗</a>
              </div>
            </div>
          </div>
        </details>
      `;
    }).join('');
    observeReveals();
    bindCursorHover(changelogList);
    bindGlow(changelogList);
    changelogList.querySelectorAll('.release-card').forEach(el => requestAnimationFrame(() => makeElasticBox(el)));
  }
  renderReleases(fallbackReleases);
  fetch('https://api.github.com/repos/wuweijia-star/PickOS/releases?per_page=5', {
    headers: { 'Accept': 'application/vnd.github+json' }
  })
    .then(res => {
      if (!res.ok) throw new Error('API error');
      return res.json();
    })
    .then(data => {
      if (Array.isArray(data) && data.length > 0) { renderReleases(data); }
    })
    .catch(() => {});
    /* 13. 橡皮筋文字：二维任意方向拖动 + 阻尼10弹簧回弹 */
  const elasticGroups = [];
  let activeElastic = null;
  let elasticRaf = null;
  let elasticLast = 0;
  const ELASTIC = {
    maxStretch: 1.2,     // 最大拉伸 1 + 1.2 = 2.2 倍
    crossSquash: 0.28,   // 垂直方向压缩比例
    stiffness: 320,
    damping: 10,         // 你要的阻尼 10
    maxMoveFactor: 1.1,  // 拖动位移最多约 1.1 个字号
    falloffFactor: 3.1   // 相邻字符影响半径 ≈ 字号 * 3.1
  };
  function registerElasticChars(chars, root) {
    if (!chars || !chars.length) return null;
    if (elasticOff()) return null;   // 手机端不绑定：文字不跟手、不回弹
    const group = {
      root,
      chars: chars.map(el => ({
        el,
        x: 0, y: 0, vx: 0, vy: 0, tx: 0, ty: 0,
        stretch: 0, vstretch: 0, tstretch: 0,
        ux: 0, uy: 1
      }))
    };
    elasticGroups.push(group);
    chars.forEach((el, index) => {
      if (!el || el.dataset.elasticBound) return;
      el.dataset.elasticBound = '1';
      el.classList.add('elastic-char');
      el.addEventListener('pointerdown', (e) => startElasticDrag(e, group, index));
    });
    return group;
  }
  function updateElasticTargets(clientX, clientY) {
    if (!activeElastic) return;
    const { group, index, startX, startY, baseSize, centers, falloff } = activeElastic;
    const dx = clientX - startX;
    const dy = clientY - startY;
    const len = Math.hypot(dx, dy);
    if (len > 0.5) {
      activeElastic.ux = dx / len;
      activeElastic.uy = dy / len;
    }
    const ux = activeElastic.ux;
    const uy = activeElastic.uy;
    const maxMove = baseSize * ELASTIC.maxMoveFactor;
    const moveDist = Math.min(len, maxMove);
    const amount = Math.min(ELASTIC.maxStretch, len / (baseSize * 1.15));
    group.chars.forEach((ch, i) => {
      const dist = Math.hypot(
        centers[i].x - centers[index].x,
        centers[i].y - centers[index].y
      );
      const factor = Math.exp(-dist / falloff);
      const newTx = ux * moveDist * factor;
      const newTy = uy * moveDist * factor;
      const newTs = amount * factor;
      // 死区：避免按住不动或拉到极限时目标值持续抖动
      if (Math.abs(newTx - ch.tx) > 0.02) ch.tx = newTx;
      if (Math.abs(newTy - ch.ty) > 0.02) ch.ty = newTy;
      if (Math.abs(newTs - ch.tstretch) > 0.0015) ch.tstretch = newTs;
      if (factor > 0.015) {
        ch.ux = ux;
        ch.uy = uy;
      }
    });
  }
  function onElasticPointerMove(e) {
    if (!activeElastic) return;
    if (e.cancelable) e.preventDefault();
    updateElasticTargets(e.clientX, e.clientY);
    ensureElasticLoop();
  }
  function endElasticDrag() {
    if (!activeElastic) return;
    const group = activeElastic.group;
    group.chars.forEach(ch => {
      ch.tx = 0;
      ch.ty = 0;
      ch.tstretch = 0;
    });
    activeElastic = null;
    window.removeEventListener('pointermove', onElasticPointerMove);
    window.removeEventListener('pointerup', endElasticDrag);
    window.removeEventListener('pointercancel', endElasticDrag);
    ensureElasticLoop();
  }
  function startElasticDrag(e, group, index) {
    if (elasticOff()) return;   // 手机端屏蔽文字拖拽回弹
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    e.preventDefault();
    e.stopPropagation();
    if (activeElastic) endElasticDrag();
    const centers = group.chars.map(ch => {
      const r = ch.el.getBoundingClientRect();
      return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
    });
    const fs = parseFloat(getComputedStyle(group.chars[index].el).fontSize) || 40;
    activeElastic = {
      group,
      index,
      startX: e.clientX,
      startY: e.clientY,
      baseSize: fs,
      falloff: Math.max(120, fs * ELASTIC.falloffFactor),
      centers,
      ux: 0,
      uy: 1
    };
    group.chars.forEach(ch => {
      ch.tx = 0;
      ch.ty = 0;
      ch.tstretch = 0;
    });
    window.addEventListener('pointermove', onElasticPointerMove, { passive: false });
    window.addEventListener('pointerup', endElasticDrag);
    window.addEventListener('pointercancel', endElasticDrag);
    ensureElasticLoop();
  }
  function renderElasticChar(ch) {
    const nearZero = Math.abs(ch.x) < 0.02 &&
      Math.abs(ch.y) < 0.02 &&
      Math.abs(ch.stretch) < 0.0015;
    if (nearZero) {
      if (ch.el.style.transform) ch.el.style.transform = '';
      return;
    }
    const c = ch.ux;
    const s = ch.uy;
    const sAlong = 1 + ch.stretch;
    const sCross = 1 - ch.stretch * ELASTIC.crossSquash;
    // R(θ) * diag(sAlong, sCross) * R(-θ)
    const a = c * c * sAlong + s * s * sCross;
    const b = c * s * (sAlong - sCross);
    const d = s * s * sAlong + c * c * sCross;
    ch.el.style.transform = `translate3d(${ch.x.toFixed(2)}px, ${ch.y.toFixed(2)}px, 0) ` +
      `matrix(${a.toFixed(4)}, ${b.toFixed(4)}, ${b.toFixed(4)}, ${d.toFixed(4)}, 0, 0)`;
  }
  function elasticTick(now) {
    elasticRaf = null;
    if (!elasticLast) elasticLast = now;
    let dt = (now - elasticLast) / 1000;
    elasticLast = now;
    if (!Number.isFinite(dt) || dt <= 0) dt = 0.016;
    dt = Math.min(dt, 0.032);
    const sub = 8;
    const h = dt / sub;
    const k = ELASTIC.stiffness;
    const c = ELASTIC.damping;
    let anyMoving = false;
    for (const g of elasticGroups) {
      const isActiveGroup = activeElastic && activeElastic.group === g;
      for (const ch of g.chars) {
        const tx = isActiveGroup ? ch.tx : 0;
        const ty = isActiveGroup ? ch.ty : 0;
        const ts = isActiveGroup ? ch.tstretch : 0;
        const settled = Math.abs(ch.x - tx) < 0.03 &&
          Math.abs(ch.y - ty) < 0.03 &&
          Math.abs(ch.vx) < 0.08 &&
          Math.abs(ch.vy) < 0.08 &&
          Math.abs(ch.stretch - ts) < 0.002 &&
          Math.abs(ch.vstretch) < 0.02;
        if (settled) {
          ch.x = tx;
          ch.y = ty;
          ch.vx = 0;
          ch.vy = 0;
          ch.stretch = ts;
          ch.vstretch = 0;
          renderElasticChar(ch);
          continue;
        }
        for (let i = 0; i < sub; i++) {
          const ax = -k * (ch.x - tx) - c * ch.vx;
          ch.vx += ax * h;
          ch.x += ch.vx * h;
          const ay = -k * (ch.y - ty) - c * ch.vy;
          ch.vy += ay * h;
          ch.y += ch.vy * h;
          const as = -k * (ch.stretch - ts) - c * ch.vstretch;
          ch.vstretch += as * h;
          ch.stretch += ch.vstretch * h;
          if (ch.stretch > ELASTIC.maxStretch + 0.05) {
            ch.stretch = ELASTIC.maxStretch + 0.05;
            if (ch.vstretch > 0) ch.vstretch = 0;
          }
          if (ch.stretch < -0.18) {
            ch.stretch = -0.18;
            if (ch.vstretch < 0) ch.vstretch = 0;
          }
          const maxOff = activeElastic ? activeElastic.baseSize * 1.6 : 0;
          if (maxOff) {
            if (ch.x > maxOff) { ch.x = maxOff; if (ch.vx > 0) ch.vx = 0; }
            if (ch.x < -maxOff) { ch.x = -maxOff; if (ch.vx < 0) ch.vx = 0; }
            if (ch.y > maxOff) { ch.y = maxOff; if (ch.vy > 0) ch.vy = 0; }
            if (ch.y < -maxOff) { ch.y = -maxOff; if (ch.vy < 0) ch.vy = 0; }
          }
        }
        renderElasticChar(ch);
        anyMoving = true;
      }
    }
    if (anyMoving) {
      elasticRaf = requestAnimationFrame(elasticTick);
    } else { elasticLast = 0; }
  }
  function ensureElasticLoop() {
    if (elasticRaf) return;
    elasticLast = performance.now();
    elasticRaf = requestAnimationFrame(elasticTick);
  }
  function splitElasticTitle(root) {
    if (!root || root.dataset.elasticSplit) return [];
    root.dataset.elasticSplit = '1';
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    const textNodes = [];
    while (walker.nextNode()) textNodes.push(walker.currentNode);
    textNodes.forEach(node => {
      const text = node.nodeValue;
      const frag = document.createDocumentFragment();
      for (const ch of text) {
        if (/\s/.test(ch)) {
          frag.appendChild(document.createTextNode(ch));
        } else {
          const span = document.createElement('span');
          span.className = 'elastic-char';
          span.textContent = ch;
          frag.appendChild(span);
        }
      }
      node.parentNode.replaceChild(frag, node);
    });
    root.querySelectorAll('.accent').forEach(accent => {
      accent.classList.add('accent-split');
      syncAccentGradient(accent);
    });
    return [...root.querySelectorAll('.elastic-char')];
  }
  /* 整行只有一条渐变：每个字把背景铺成整行宽并左移自己那段，
     视觉上就是连贯的整体渐变，同时保留逐字橡皮筋位移能力 */
  function syncAccentGradient(accent) {
    const chars = [...accent.querySelectorAll('.elastic-char')];
    if (!chars.length) return;
    const rect = accent.getBoundingClientRect();
    const base = accent.clientWidth || rect.width;
    const scale = rect.width ? rect.width / base : 1;   // 抵消视差 scale 对 rect 的放大
    chars.forEach(ch => {
      const left = (ch.getBoundingClientRect().left - rect.left) / scale;
      ch.style.backgroundSize = `${base}px 100%`;
      ch.style.backgroundPositionX = `${(-left).toFixed(2)}px`;
    });
  }
  function initElasticTitles() {
    const roots = [...document.querySelectorAll('.manifesto h2'), ...document.querySelectorAll('.section-head h3'), ...document.querySelectorAll('.download-section h2')] ;
    roots.forEach(root => {
      const chars = splitElasticTitle(root);
      if (chars.length) registerElasticChars(chars, root);
    });
  }
  /* 14. 标题解码（hero）+ 解码字符也支持橡皮筋 */
  window.addEventListener('resize', () => {
    document.querySelectorAll('.manifesto h2 .accent').forEach(syncAccentGradient);
  });
  function initDecodeTitle() {
    const el = document.getElementById('heroTitle');
    if (!el) return;
    const fullText = (el.textContent || '').replace(/\s+/g, '');
    const blueFrom = Number(el.dataset.blueFrom || 4);
    if (!fullText) return;
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      el.innerHTML = [...fullText].map((ch, i) =>
        i >= blueFrom ? `<span class="os-blue">${ch}</span>` : ch
      ).join('');
      return;
    }
    el.classList.add('hero-title');
    el.setAttribute('aria-label', fullText);
    el.textContent = '';
    const ghost = document.createElement('span');
    ghost.className = 'decode-ghost';
    ghost.setAttribute('aria-hidden', 'true');
    ghost.innerHTML = [...fullText].map((ch, i) =>
      i >= blueFrom ? `<span class="os-blue">${ch}</span>` : ch
    ).join('');
    const live = document.createElement('span');
    live.className = 'decode-live';
    live.setAttribute('aria-hidden', 'true');
    const chars = [...fullText];
    const liveChars = chars.map((ch, i) => {
      const s = document.createElement('span');
      s.className = 'decode-char';
      s.dataset.blue = i >= blueFrom ? '1' : '0';
      s.textContent = ch;
      live.appendChild(s);
      return s;
    });
    el.appendChild(ghost);
    el.appendChild(live);
    // 首页每个字符也包层并支持橡皮筋
    registerElasticChars(liveChars, el);
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    function getLetterSpacingPx(style) {
      const raw = style.letterSpacing;
      if (!raw || raw === 'normal') return 0;
      const n = parseFloat(raw);
      return Number.isFinite(n) ? n : 0;
    }
    function setCanvasFont(style) {
      ctx.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
    }
    function measureCharWidth(ch, style) {
      setCanvasFont(style);
      return ctx.measureText(ch).width;
    }
    let charWidths = [];
    let letterSpacingPx = 0;
    function syncCharWidths() {
      const style = getComputedStyle(el);
      letterSpacingPx = getLetterSpacingPx(style);
      charWidths = chars.map(ch => measureCharWidth(ch, style));
      liveChars.forEach((span, i) => {
        span.style.width = `${charWidths[i]}px`;
        span.style.marginRight = i === chars.length - 1 ? '0px' : `${letterSpacingPx}px`;
      });
    }
    syncCharWidths();
    const pool = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789#$%&*+<=>?@';
    let allowedPools = [];
    function syncAllowedPools() {
      const style = getComputedStyle(el);
      setCanvasFont(style);
      const poolWidths = new Map();
      for (const ch of pool) { if (!poolWidths.has(ch)) poolWidths.set(ch, ctx.measureText(ch).width); }
      allowedPools = charWidths.map(w => {
        const list = [...pool].filter(ch => poolWidths.get(ch) <= w + 2.5);
        return list.length ? list : [...pool];
      });
    }
    function randomCharForIndex(i) {
      const list = allowedPools[i] || [...pool];
      return list[Math.floor(Math.random() * list.length)];
    }
    syncAllowedPools();
    const locked = new Array(chars.length).fill(false);
    let finished = false;
    let scrambleTimer = null;
    let lockTimer = null;
    function renderScramble() {
      liveChars.forEach((span, i) => {
        if (!locked[i]) {
          span.textContent = randomCharForIndex(i);
          span.classList.remove('locked-blue');
        }
      });
    }
    renderScramble();
    let lockIndex = 0;
    function finishDecode() {
      if (finished) return;
      finished = true;
      if (scrambleTimer) clearInterval(scrambleTimer);
      if (lockTimer) clearInterval(lockTimer);
      scrambleTimer = lockTimer = null;
      liveChars.forEach((span, i) => {
        span.textContent = chars[i];
        if (i >= blueFrom) span.classList.add('locked-blue');
      });
    }
    const startDecode = () => {
      if (finished) return;
      scrambleTimer = setInterval(() => {
        if (finished) return;
        liveChars.forEach((span, i) => {
          if (!locked[i]) span.textContent = randomCharForIndex(i);
        });
      }, 45);
      lockTimer = setInterval(() => {
        if (lockIndex >= chars.length) {
          finishDecode();
          return;
        }
        const i = lockIndex;
        liveChars[i].textContent = chars[i];
        locked[i] = true;
        if (i >= blueFrom) liveChars[i].classList.add('locked-blue');
        lockIndex++;
        if (lockIndex >= chars.length) { finishDecode(); }
      }, 50);
    };

    // 立即进入乱码状态（已在上面 renderScramble()），
    // 解码启动等 intro:done 后再延时 820ms
    const kickDecode = () => window.setTimeout(startDecode, 820);
    if (introDone) {
      kickDecode();
    } else {
      document.addEventListener('intro:done', kickDecode, { once: true });
    }
    let resizeRaf = null;
    function scheduleSync() {
      if (resizeRaf) cancelAnimationFrame(resizeRaf);
      resizeRaf = requestAnimationFrame(() => {
        resizeRaf = null;
        syncCharWidths();
        syncAllowedPools();
        if (!finished) renderScramble();
      });
    }
    window.addEventListener('resize', scheduleSync);
    if (document.fonts && document.fonts.ready) { document.fonts.ready.then(scheduleSync); }
  }

  initDecodeTitle();

    /* 15. 界面内各种框：主体不动，只拖边框 + 松手回弹 */
  const elasticBoxes = [];
  let boxRaf = null;
  let boxLast = 0;
  const BOX_SELECTOR = ['.bento-card', '.score-card', '.demo-shell', '.score-compare', '.leaderboard', '.demo-controls', '.release-card', '.faq-item', '.accordion-panel', '.visual-card', '.compare-list'] .join(',');
  const BOX_IGNORE_SELECTOR = ['a', 'button', 'input', 'select', 'textarea', 'summary', '.elastic-char', '.more-trigger', '.subject-tab', '.reason-btn', '.import-btn', '.import-demo-btn', '.back-to-top', '.pill-btn'] .join(',');
  function rubberBand(v, max) {
    const a = Math.abs(v);
    if (a <= max) return v;
    return Math.sign(v) * (max + (a - max) * 0.32);
  }
  function makeElasticBox(el, opts = {}) {
    if (elasticOff()) return;   // 手机端不绑定：框不跟手、不回弹
    if (el.dataset.elasticBoxBound) return;
    el.dataset.elasticBoxBound = '1';
    el.classList.add('elastic-drag-box');
    // 原地占位的模糊框：挂到 body，fixed 锚定，不受主体 transform 影响
    const anchor = document.createElement('div');
    anchor.className = 'elastic-frame-anchor';
    anchor.setAttribute('aria-hidden', 'true');
    document.body.appendChild(anchor);
    el.addEventListener('dragstart', (e) => e.preventDefault());
    const box = {
      el,
      anchor,
      x: 0, y: 0, vx: 0, vy: 0,
      tx: 0, ty: 0,
      dragging: false,
      pid: null,
      startX: 0, startY: 0,
      k: 300,
      c: 13,
      max: opts.max || 42
    };
    el.addEventListener('pointerdown', (e) => {
      if (elasticOff()) return;
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      if (e.target.closest(BOX_IGNORE_SELECTOR)) return;
      const innerBox = e.target.closest('.elastic-drag-box');
      if (innerBox && innerBox !== el) return;
      box.pid = e.pointerId;
      box.startX = e.clientX;
      box.startY = e.clientY;
      box.dragging = false;
      try { el.setPointerCapture(e.pointerId); } catch {}
      el.addEventListener('pointermove', onBoxMove);
      el.addEventListener('pointerup', onBoxUp);
      el.addEventListener('pointercancel', onBoxUp);
    });
    function onBoxMove(e) {
      if (e.pointerId !== box.pid) return;
      const dx = e.clientX - box.startX;
      const dy = e.clientY - box.startY;
      const dist = Math.hypot(dx, dy);
      if (!box.dragging) {
        if (dist < 6) return;
        box.dragging = true;
        // 拖动阶段：主体跟手，偏硬
        box.k = 620;
        box.c = 38;
        // 记录主体此刻的视口位置，把模糊占位框钉在原地
        const r = el.getBoundingClientRect();
        anchor.style.left = r.left + 'px';
        anchor.style.top = r.top + 'px';
        anchor.style.width = r.width + 'px';
        anchor.style.height = r.height + 'px';
        anchor.style.borderRadius = getComputedStyle(el).borderRadius || '14px';
        anchor.classList.add('is-ghost-visible');
        el.classList.add('is-elastic-dragging');
        document.body.classList.add('is-box-dragging');
      }
      if (e.cancelable) e.preventDefault();
      box.tx = rubberBand(dx, box.max);
      box.ty = rubberBand(dy, box.max);
      kickBoxLoop();
    }
    function onBoxUp(e) {
      if (e.pointerId !== box.pid) return;
      el.removeEventListener('pointermove', onBoxMove);
      el.removeEventListener('pointerup', onBoxUp);
      el.removeEventListener('pointercancel', onBoxUp);
      try { el.releasePointerCapture(box.pid); } catch {}
      box.dragging = false;
      box.pid = null;
      box.tx = 0;
      box.ty = 0;
      // 松手：高刚度快回弹 + 低阻尼多过冲 -> 果冻Q弹
      box.k = 780;
      box.c = 12.5;
      // 主体弹回原位过程中，原地的模糊框淡出
      anchor.classList.remove('is-ghost-visible');
      document.body.classList.remove('is-box-dragging');
      kickBoxLoop();
    }
    elasticBoxes.push(box);
  }
  function initElasticBoxes() { document.querySelectorAll(BOX_SELECTOR).forEach(el => makeElasticBox(el)); }
  function boxTick(now) {
    boxRaf = null;
    if (!boxLast) boxLast = now;
    let dt = (now - boxLast) / 1000;
    boxLast = now;
    if (!Number.isFinite(dt) || dt <= 0) dt = 0.016;
    dt = Math.min(dt, 0.032);
    const sub = 8;
    const h = dt / sub;
    let anyMoving = false;
    for (const box of elasticBoxes) {
      const tx = box.dragging ? box.tx : 0;
      const ty = box.dragging ? box.ty : 0;
      const k = box.k;
      const c = box.c;
      const settled = Math.abs(box.x - tx) < 0.04 &&
        Math.abs(box.y - ty) < 0.04 &&
        Math.abs(box.vx) < 0.08 &&
        Math.abs(box.vy) < 0.08;
      if (settled) {
        box.x = tx;
        box.y = ty;
        box.vx = 0;
        box.vy = 0;
        if (!box.dragging) {
          // 主体回到原位并清除位移；模糊框淡出
          box.el.style.transform = '';
          box.el.classList.remove('is-elastic-dragging');
          box.anchor.classList.remove('is-ghost-visible');
        }
        continue;
      }
      for (let i = 0; i < sub; i++) {
        const ax = -k * (box.x - tx) - c * box.vx;
        box.vx += ax * h;
        box.x += box.vx * h;
        const ay = -k * (box.y - ty) - c * box.vy;
        box.vy += ay * h;
        box.y += box.vy * h;
        const lim = box.max * 1.8;
        if (box.x > lim) { box.x = lim; if (box.vx > 0) box.vx = 0; }
        if (box.x < -lim) { box.x = -lim; if (box.vx < 0) box.vx = 0; }
        if (box.y > lim) { box.y = lim; if (box.vy > 0) box.vy = 0; }
        if (box.y < -lim) { box.y = -lim; if (box.vy < 0) box.vy = 0; }
      }
     
      box.el.style.transform = `translate3d(${box.x.toFixed(2)}px, ${box.y.toFixed(2)}px, 0)`;
      anyMoving = true;
    }
    if (anyMoving) {
      boxRaf = requestAnimationFrame(boxTick);
    } else { boxLast = 0; }
  }
  function kickBoxLoop() {
    if (boxRaf) return;
    boxLast = performance.now();
    boxRaf = requestAnimationFrame(boxTick);
  }

  if (ELASTIC_OFF_MQ && ELASTIC_OFF_MQ.addEventListener) {
    ELASTIC_OFF_MQ.addEventListener('change', () => {
      if (!elasticOff()) return;
      endElasticDrag();
      document.body.classList.remove('is-box-dragging');
      elasticBoxes.forEach(box => {
        box.dragging = false;
        box.pid = null;
        box.x = 0; box.y = 0; box.vx = 0; box.vy = 0;
        box.tx = 0; box.ty = 0;
        box.el.style.transform = '';
        box.el.classList.remove('is-elastic-dragging');
        box.anchor.classList.remove('is-ghost-visible');
      });
      document.querySelectorAll('.elastic-char').forEach(el => { el.style.transform = ''; });
    });
  }
  document.addEventListener('intro:done', () => {
    introDone = true;
    observeReveals();
    initElasticTitles();
    initElasticBoxes();
    requestAnimationFrame(() => {
      syncActiveNavByScroll();
      updateOnScrollFrame();
    });
  }, { once: true });

  /* ==================== 背景音乐模块 ==================== */
  (function setupBGM(){
    const musicToggle = document.getElementById('musicToggle');
    const musicPanel  = document.getElementById('musicPanel');
    const musicPlay   = document.getElementById('musicPlay');
    const musicVolume = document.getElementById('musicVolume');
    const musicVolOut = document.getElementById('musicVolOut');
    const musicState  = document.getElementById('musicState');
    const musicBar    = document.getElementById('musicBar');
    const barCanvas   = document.getElementById('musicBarCanvas');
    const barFill     = document.getElementById('musicBarFill');
    const barKnob     = document.getElementById('musicBarKnob');
    const moreMenuEl  = document.getElementById('moreMenu');
    const moreTrig    = document.getElementById('moreTrigger');
    const eqBars      = musicToggle ? [].slice.call(musicToggle.querySelectorAll('.eq i')) : [];
    if (!musicToggle || !musicPanel || !musicBar || !barCanvas) return;

    const AUDIO_SRC = 'assets/bgm.mp3';
    const MAX_GAIN  = 2.4;

    const state = {
      on: true,
      vol: 1.0,
      playing: false,
      ready: false,
      error: false,
      starting: false
    };

    try {
      const raw = localStorage.getItem('pickos_bgm');
      if (raw) {
        const o = JSON.parse(raw) || {};
        if (typeof o.on === 'boolean') state.on = o.on;
        if (typeof o.vol === 'number') state.vol = Math.min(1, Math.max(0, o.vol));
      }
    } catch (e) {}

    const save = () => {
      try {
        localStorage.setItem('pickos_bgm', JSON.stringify({ on: state.on, vol: state.vol }));
      } catch (e) {}
    };

    /* ---------- 音频引擎 ---------- */
    const AudioEngine = (function(){
      let ctx = null;
      let master = null;
      let comp = null;
      let analyser = null;
      let audio = null;
      let srcNode = null;

      function ensureAudio(){
        if (audio) return audio;
        audio = new Audio();
        audio.loop = true;
        audio.preload = 'auto';
        audio.src = AUDIO_SRC;
        audio.addEventListener('error', () => {
          state.error = true;
          state.ready = false;
          state.playing = false;
          state.starting = false;
          setUI();
        });
        return audio;
      }

      function preload(){
        const a = ensureAudio();
        if (a.readyState < 2) {
          try { a.load(); } catch (e) {}
        }
      }

      function init(){
        if (ctx) return ctx;
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return null;

        ctx = new AC();

        master = ctx.createGain();
        master.gain.value = 0.0001;

        analyser = ctx.createAnalyser();
        analyser.fftSize = 2048;
        analyser.smoothingTimeConstant = 0.3;

        comp = ctx.createDynamicsCompressor();
        comp.threshold.value = -10;
        comp.knee.value = 18;
        comp.ratio.value = 4;
        comp.attack.value = 0.004;
        comp.release.value = 0.18;

        master.connect(analyser);
        analyser.connect(comp);
        comp.connect(ctx.destination);

        const a = ensureAudio();
        if (!srcNode) {
          srcNode = ctx.createMediaElementSource(a);
          srcNode.connect(master);
        }

        return ctx;
      }

      function applyGain(immediate = false){
        if (!ctx || !master) return;
        const target = Math.min(3.0, Math.max(0.0001, state.vol * MAX_GAIN));
        const t = ctx.currentTime;
        if (immediate) {
          master.gain.cancelScheduledValues(t);
          master.gain.setValueAtTime(Math.max(0.0001, master.gain.value), t);
          master.gain.linearRampToValueAtTime(target, t + 0.45);
        } else {
          master.gain.setTargetAtTime(target, t, 0.05);
        }
      }

      function start(){
        if (!init()) return Promise.resolve(false);
        if (state.error) return Promise.resolve(false);

        /* 不 await ctx.resume()，它被自动播放拦截时会永远 pending */
        if (ctx.state === 'suspended') {
          try {
            const r = ctx.resume();
            if (r && r.catch) r.catch(() => {});
          } catch (e) {}
        }

        let playP;
        try {
          playP = audio.play();
        } catch (e) {
          return Promise.resolve(false);
        }

        return Promise.resolve(playP).then(() => {
          const finish = () => {
            if (ctx.state !== 'running' || audio.paused) return false;
            applyGain(true);
            return true;
          };

          if (ctx.state === 'running') return finish();

          return new Promise(resolve => {
            let done = false;
            const end = val => {
              if (done) return;
              done = true;
              resolve(val);
            };

            const timer = setTimeout(() => end(finish()), 250);

            try {
              const r2 = ctx.resume();
              if (r2 && r2.then) {
                r2.then(() => {
                  clearTimeout(timer);
                  end(finish());
                }).catch(() => {
                  clearTimeout(timer);
                  end(false);
                });
              } else {
                clearTimeout(timer);
                end(finish());
              }
            } catch (e) {
              clearTimeout(timer);
              end(false);
            }
          });
        }).catch(() => false);
      }

      function stop(){
        if (audio) {
          try { audio.pause(); } catch (e) {}
        }
        if (ctx && master) {
          const t = ctx.currentTime;
          master.gain.cancelScheduledValues(t);
          master.gain.setValueAtTime(Math.max(0.0001, master.gain.value), t);
          master.gain.linearRampToValueAtTime(0.0001, t + 0.25);
        }
      }

      function setVolume(v){
        state.vol = Math.min(1, Math.max(0, v));
        if (ctx && state.playing) applyGain(false);
        save();
      }

      function freqData(){
        if (!analyser) return null;
        const a = new Uint8Array(analyser.frequencyBinCount);
        analyser.getByteFrequencyData(a);
        return a;
      }

      return { preload, init, start, stop, setVolume, freqData };
    })();

    /* ---------- 可视化 ---------- */
    const BANDS = [
      [2, 12],
      [12, 36],
      [36, 100],
      [100, 260],
      [260, 620]
    ];
    const peaks = BANDS.map(() => 1);

    let raf = null;
    let lastData = null;

    function readData(){
      const a = AudioEngine.freqData();
      if (a && a.some(v => v > 0)) lastData = a;
      return lastData;
    }

    const eqEl = musicToggle.querySelector('.eq');

    function paintNav(data){
      const live = state.playing && !!data;
      if (eqEl) {
        eqEl.classList.toggle('is-live', live);
        eqEl.classList.toggle('is-idle', state.on && !live);
      }
      if (!live) {
        eqBars.forEach(el => { el.style.height = ''; });
        return;
      }

      eqBars.forEach((el, i) => {
        const seg = BANDS[i];
        let sum = 0;
        let mx = 0;
        for (let k = seg[0]; k < seg[1]; k++) {
          const v = data[k] || 0;
          sum += v;
          if (v > mx) mx = v;
        }
        const avg = sum / (seg[1] - seg[0]);
        const raw = avg * 0.6 + mx * 0.4;

        peaks[i] = Math.max(raw, peaks[i] * 0.9, 8);
        const norm = Math.min(1, raw / peaks[i]);
        const abs = Math.min(1, Math.pow(raw / 255, 0.65) * 1.4);
        const mix = norm * 0.55 + abs * 0.45;

        const h = 5 + Math.pow(mix, 0.75) * 14.5;
        el.style.height = h.toFixed(1) + 'px';
      });
    }

    function sizeCanvas(){
      const dpr = window.devicePixelRatio || 1;
      const w = musicBar.clientWidth;
      const h = musicBar.clientHeight;
      if (!w || !h) return;
      barCanvas.width = Math.round(w * dpr);
      barCanvas.height = Math.round(h * dpr);
      barCanvas.getContext('2d').setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function paintBar(data){
      const c = barCanvas.getContext('2d');
      const w = musicBar.clientWidth;
      const h = musicBar.clientHeight;
      if (!w || !h) return;
      c.clearRect(0, 0, w, h);

      const gap = 3;
      const bw = 4;
      const n = Math.max(8, Math.floor((w - 12) / (bw + gap)));
      c.fillStyle = state.playing ? 'rgba(0,102,255,.62)' : '#c9ced8';

      for (let i = 0; i < n; i++) {
        const bin = 2 + Math.floor(Math.pow(i / n, 1.7) * 360);
        const v = data ? (data[Math.min(bin, data.length - 1)] || 0) / 255 : 0.06;
        const bh = Math.max(3, v * (h - 12));
        const x = 6 + i * (bw + gap);
        const y = (h - bh) / 2;
        c.beginPath();
        if (c.roundRect) c.roundRect(x, y, bw, bh, 2);
        else c.rect(x, y, bw, bh);
        c.fill();
      }
    }

    function tick(){
      const d = readData();
      paintNav(d);
      if (musicPanel.classList.contains('is-open')) paintBar(d);
      raf = requestAnimationFrame(tick);
    }

    /* ---------- UI ---------- */
    function closeMore(){
      if (typeof closeMoreMenu === 'function') {
        closeMoreMenu();
        return;
      }
      if (moreMenuEl) {
        moreMenuEl.classList.remove('is-open');
        moreMenuEl.style.visibility = 'hidden';
        moreMenuEl.style.pointerEvents = 'none';
        moreMenuEl.setAttribute('aria-hidden', 'true');
      }
      if (moreTrig) {
        moreTrig.classList.remove('is-open');
        moreTrig.setAttribute('aria-expanded', 'false');
      }
    }

    function setUI(){
      musicToggle.classList.toggle('is-playing', state.playing);
      musicToggle.classList.toggle('is-off', !state.playing);
      musicToggle.setAttribute('aria-pressed', String(state.playing));
      musicPlay.classList.toggle('paused', !state.playing);

      if (state.error) musicState.textContent = '缺少音频';
      else if (state.starting) musicState.textContent = '加载中';
      else if (!state.on) musicState.textContent = '已暂停';
      else if (!state.ready) musicState.textContent = '待授权';
      else musicState.textContent = state.playing ? '播放中' : '已暂停';

      musicState.classList.toggle('on', state.playing);

      const pct = (state.vol * 100).toFixed(1) + '%';
      barFill.style.width = pct;
      barKnob.style.left = pct;
      musicBar.setAttribute('aria-valuenow', String(Math.round(state.vol * 100)));

      musicVolume.value = String(Math.round(state.vol * 100));
      musicVolOut.textContent = String(Math.round(state.vol * 100));
    }

    /* ---------- 手势重试 ---------- */
    let gestureArmed = false;

    function armGesture(){
      if (gestureArmed) return;
      gestureArmed = true;

      const retry = (e) => {
        gestureArmed = false;
        document.removeEventListener('pointerdown', retry, true);
        document.removeEventListener('keydown', retry, true);
        document.removeEventListener('touchstart', retry, true);

        if (e && e.target && e.target.closest && e.target.closest('.music-wrap')) return;
        if (state.error) return;
        if (state.on && !state.playing) play(true);
      };

      document.addEventListener('pointerdown', retry, true);
      document.addEventListener('keydown', retry, true);
      document.addEventListener('touchstart', retry, true);
    }

    let playToken = 0;

    function play(force = false){
      if (state.error) return;
      if (!force && (state.playing || state.starting)) return;

      const token = ++playToken;
      state.starting = true;
      state.on = true;
      setUI();

      AudioEngine.start().then(ok => {
        if (token !== playToken) return;

        state.starting = false;
        if (ok) {
          state.ready = true;
          state.playing = true;
          setUI();
          save();
        } else {
          state.ready = false;
          state.playing = false;
          setUI();
          armGesture();
        }
      });
    }

    function pause(){
      playToken++;
      AudioEngine.stop();
      state.starting = false;
      state.playing = false;
      state.on = false;
      setUI();
      save();
    }

    function togglePlay(force = false){
      if (state.playing) pause();
      else play(force);
    }

    function openPanel(){
      musicPanel.classList.add('is-open');
      musicPanel.setAttribute('aria-hidden', 'false');
      closeMore();
      requestAnimationFrame(() => {
        sizeCanvas();
        setUI();
      });
    }

    function closePanel(){
      musicPanel.classList.remove('is-open');
      musicPanel.setAttribute('aria-hidden', 'true');
    }

    /* ---------- 事件 ---------- */
    musicToggle.addEventListener('click', () => {
      popEl(musicToggle, 0.88);
      togglePlay(true);
      openPanel();
    });

    musicPlay.addEventListener('click', () => {
      popEl(musicPlay, 0.86);
      togglePlay(true);
    });

    musicVolume.addEventListener('input', e => {
      AudioEngine.setVolume(Number(e.target.value) / 100);
      setUI();
    });

    let dragging = false;
    let moved = false;
    let startX = 0;

    const volFromEvent = e => {
      const r = musicBar.getBoundingClientRect();
      return Math.min(1, Math.max(0, (e.clientX - r.left) / r.width));
    };

    musicBar.addEventListener('pointerdown', e => {
      dragging = true;
      moved = false;
      startX = e.clientX;
      try { musicBar.setPointerCapture(e.pointerId); } catch (err) {}
    });

    musicBar.addEventListener('pointermove', e => {
      if (!dragging) return;
      if (Math.abs(e.clientX - startX) > 3) moved = true;
      if (moved) {
        AudioEngine.setVolume(volFromEvent(e));
        setUI();
      }
    });

    musicBar.addEventListener('pointerup', e => {
      if (dragging && !moved) {
        togglePlay(true);
        popEl(musicBar, 0.97);

        const r = musicBar.getBoundingClientRect();
        const sp = document.createElement('span');
        sp.className = 'mb-ripple';
        sp.style.left = (e.clientX - r.left) + 'px';
        musicBar.appendChild(sp);
        setTimeout(() => sp.remove(), 520);
      }
      dragging = false;
      try { musicBar.releasePointerCapture(e.pointerId); } catch (err) {}
    });

    musicBar.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        togglePlay(true);
      }
      if (e.key === 'ArrowRight' || e.key === 'ArrowUp') {
        e.preventDefault();
        AudioEngine.setVolume(state.vol + 0.05);
        setUI();
      }
      if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') {
        e.preventDefault();
        AudioEngine.setVolume(state.vol - 0.05);
        setUI();
      }
    });

    document.addEventListener('click', e => {
      if (musicPanel.classList.contains('is-open') && !e.target.closest('.music-wrap')) {
        closePanel();
      }
    });

    document.addEventListener('keydown', e => {
      if (e.key === 'Escape') closePanel();
    });

    window.addEventListener('resize', () => {
      if (musicPanel.classList.contains('is-open')) sizeCanvas();
    });

    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        if (state.playing) {
          AudioEngine.stop();
          state.playing = false;
          setUI();
        }
      } else if (state.on && !state.playing) {
        play(true);
      }
    });

    function boot(){
      setUI();
      AudioEngine.preload();
      if (state.on) play();
      if (!raf) tick();
    }

    boot();
  })();

})();