<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  ArrowRight,
  Briefcase,
  DataAnalysis,
  Lock,
  Management,
  OfficeBuilding,
  TrendCharts,
  User,
} from '@element-plus/icons-vue'

import logoImage from '../assets/logo.png'
import carousel1 from '../assets/images/carousel-1.png'
import carousel2 from '../assets/images/carousel-2.png'
import carousel3 from '../assets/images/carousel-3.png'
import introImage from '../assets/images/intro-1.png'

const carouselImages = [carousel1, carousel2, carousel3]

type PortalKey = 'jobseeker' | 'hr' | 'admin'

const router = useRouter()
const activePortal = ref<PortalKey>('jobseeker')
const portalPorts = {
  jobseeker: '5174',
  hr: '5173',
  admin: '3000'
}

const buildPortalUrl = (port: string, path = '/') => {
  const { protocol, hostname } = window.location
  return `${protocol}//${hostname}:${port}${path}`
}

const portals = [
  {
    key: 'jobseeker',
    label: '求职者端',
    name: '求职者',
    subtitle: '岗位推荐、简历画像、面试准备',
    href: buildPortalUrl(portalPorts.jobseeker, '/login'),
    internal: false,
    icon: User,
  },
  {
    key: 'hr',
    label: '企业 HR 端',
    name: '企业 HR',
    subtitle: '岗位管理、候选人筛选、招聘洞察',
    href: buildPortalUrl(portalPorts.hr, '/login'),
    internal: false,
    icon: OfficeBuilding,
  },
  {
    key: 'admin',
    label: '后台管理员端',
    name: '后台管理员',
    subtitle: '审核治理、数据认领、系统运营',
    href: buildPortalUrl(portalPorts.admin, '/login'),
    internal: false,
    icon: Management,
  },
] as const

const selectedPortal = computed(() => portals.find((portal) => portal.key === activePortal.value) ?? portals[0])

const goToPortal = async () => {
  const portal = selectedPortal.value
  if (portal.internal) {
    await router.push(portal.href)
    return
  }
  window.location.href = portal.href
}
</script>

<template>
  <main class="product-page">
    <header class="product-header">
      <a class="brand-lockup" href="#top" aria-label="职航产品首页">
        <img :src="logoImage" alt="职航" />
        <span>
          <strong>职航</strong>
          <small>Career Intelligence Platform</small>
        </span>
      </a>

      <div class="product-nav" aria-hidden="true">
        <span>产品介绍</span>
        <span>智能求职</span>
        <span>企业招聘</span>
        <span>治理后台</span>
        <span>数据安全</span>
        <span>服务支持</span>
      </div>

      <div class="header-entry">
        <select v-model="activePortal" aria-label="选择登录端口">
          <option v-for="portal in portals" :key="portal.key" :value="portal.key">{{ portal.label }}</option>
        </select>
        <button type="button" @click="goToPortal">
          <span>登录</span>
          <el-icon><ArrowRight /></el-icon>
        </button>
      </div>
    </header>

    <section id="top" class="hero-section">
      <div class="hero-copy">
        <p class="eyebrow">ZhiHang Career OS</p>
        <h1>让求职、招聘与平台治理从同一个入口启航</h1>
        <p class="hero-lede">
          职航以统一品牌入口承接三类用户，先完成产品认知，再按身份进入求职者端、企业 HR 端或后台管理员端
        </p>

        <div class="hero-entry" aria-label="选择角色并进入对应登录页">
          <div class="role-picker">
            <label for="hero-role">选择你的身份</label>
            <select id="hero-role" v-model="activePortal">
              <option v-for="portal in portals" :key="portal.key" :value="portal.key">{{ portal.label }}</option>
            </select>
          </div>
          <button type="button" class="primary-action" @click="goToPortal">
            <span>进入{{ selectedPortal.label }}</span>
            <el-icon><ArrowRight /></el-icon>
          </button>
        </div>

        <div class="hero-proof" aria-label="产品特征">
          <span><strong>01</strong>单一产品首页</span>
          <span><strong>03</strong>三端角色分流</span>
          <span><strong>AI</strong>就业智能协同</span>
        </div>
      </div>

      <aside class="hero-visual" aria-label="产品主视觉轮播">
        <el-carousel height="100%" :interval="1000" style="position: absolute; inset: 0; z-index: 2; width: 100%;">
          <el-carousel-item v-for="(img, idx) in carouselImages" :key="idx" style="height: 100%;">
            <img :src="img" style="width: 100%; height: 100%; object-fit: cover;" />
          </el-carousel-item>
        </el-carousel>
      </aside>
    </section>

    <section id="story" class="story-section">
      <article class="story-panel">
        <div class="story-copy">
          <p class="eyebrow">Product Story</p>
          <h2>先让用户理解职航，再让用户选择身份</h2>
          <p>产品首页承担介绍、建立信任和角色分流三件事，不在首页底部重复堆放三张登录卡片</p>
        </div>
        <div class="story-visual" aria-hidden="true">
          <img :src="introImage" alt="首页介绍" style="width: 100%; height: 100%; object-fit: cover; position: absolute; inset: 0;" />
        </div>
      </article>

      <article class="story-panel reverse">
        <div class="story-copy">
          <p class="eyebrow">Workspace Flow</p>
          <h2>求职者、HR、管理员沿用同一套界面语言</h2>
          <p>登录页、侧栏、顶部栏和内容区使用同一品牌色、同一字号层级、同一组件节奏，只保留业务内容差异</p>
        </div>
        <div class="story-visual compact" aria-hidden="true">
          <div class="flow-stack">
            <span><User />求职成长路径</span>
            <span><OfficeBuilding />招聘决策工作台</span>
            <span><Management />平台治理后台</span>
          </div>
        </div>
      </article>
    </section>

    <section id="roles" class="role-section">
      <div class="role-copy">
        <p class="eyebrow">Three Portals</p>
        <h2>一个入口，三个站点</h2>
        <p>用户在统一产品页选择身份后，跳转到对应角色的登录网站，再进入各自的业务工作台</p>
      </div>

      <div class="role-list" aria-label="三端角色说明">
        <button
          v-for="portal in portals"
          :key="portal.key"
          type="button"
          :class="{ active: activePortal === portal.key }"
          @click="activePortal = portal.key"
        >
          <el-icon><component :is="portal.icon" /></el-icon>
          <span>
            <strong>{{ portal.label }}</strong>
            <small>{{ portal.subtitle }}</small>
          </span>
          <b>{{ activePortal === portal.key ? '当前选择' : '选择' }}</b>
        </button>
      </div>
    </section>

    <section class="capability-section">
      <div class="section-heading">
        <p class="eyebrow">Capability Map</p>
        <h2>把就业服务链路整理成清晰的产品能力</h2>
      </div>
      <div class="capability-grid">
        <article>
          <el-icon><Briefcase /></el-icon>
          <h3>求职成长闭环</h3>
          <p>简历画像、岗位推荐、智能面试、学习补强形成连续路径</p>
        </article>
        <article>
          <el-icon><TrendCharts /></el-icon>
          <h3>招聘决策工作台</h3>
          <p>岗位发布、候选人筛选、人才库检索和效果分析集中处理</p>
        </article>
        <article>
          <el-icon><DataAnalysis /></el-icon>
          <h3>平台治理中枢</h3>
          <p>企业、岗位、投诉、数据认领与 AI 质量治理统一管理</p>
        </article>
      </div>
    </section>

    <section id="trust" class="trust-section">
      <div class="trust-copy">
        <p class="eyebrow">Trust & Governance</p>
        <h2>品牌、权限和数据边界从入口开始统一</h2>
        <p>每个角色进入自己的登录页和业务空间，后台承担审核、风控、日志与系统运营职责</p>
      </div>
      <div class="trust-lines">
        <span><Lock />统一身份入口</span>
        <span><DataAnalysis />分层数据流转</span>
        <span><Management />后台审核治理</span>
      </div>
    </section>

    <footer id="contact" class="product-footer">
      <span><img :src="logoImage" alt="" />职航 Career Platform</span>
      <span>统一产品入口 · 三端角色分流 · 后台治理闭环</span>
    </footer>
  </main>
</template>

<style scoped>
.product-page {
  --brand: #2563ff;
  --brand-deep: #1746c7;
  --cyan: #00b8a9;
  --amber: #f4a629;
  --ink: #13213a;
  --muted: #63718c;
  --soft: #eef5ff;
  --line: rgba(37, 99, 255, 0.14);
  --display-font: var(
    --zh-font-display,
    "Alimama DongFangDaKai",
    "TsangerYuYangT W05",
    "Source Han Serif SC",
    "Noto Serif CJK SC",
    "Songti SC",
    "STSong",
    "PingFang SC",
    serif
  );
  --display-gradient: var(--zh-gradient-display-text, linear-gradient(128deg, #0d1b36 0%, #1746c7 48%, #009a8f 100%));
  --display-gradient-light: var(
    --zh-gradient-display-text-light,
    linear-gradient(124deg, #ffffff 0%, #dff6ff 54%, #9be8df 100%)
  );
  min-height: 100vh;
  color: var(--ink);
  background:
    radial-gradient(circle at 78% 8%, rgba(0, 184, 169, 0.16), transparent 30%),
    radial-gradient(circle at 12% 18%, rgba(37, 99, 255, 0.14), transparent 34%),
    linear-gradient(180deg, #f8fbff 0%, #eef5ff 48%, #ffffff 100%);
  overflow: hidden;
  font-family:
    "Alibaba PuHuiTi 3.0", "MiSans", "HarmonyOS Sans SC", "PingFang SC", -apple-system,
    BlinkMacSystemFont, "Segoe UI", sans-serif;
}

.product-page::before {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  background:
    linear-gradient(90deg, rgba(37, 99, 255, 0.055) 1px, transparent 1px),
    linear-gradient(0deg, rgba(37, 99, 255, 0.045) 1px, transparent 1px);
  background-size: 86px 86px;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.75), transparent 78%);
}

.product-header {
  position: sticky;
  top: 0;
  z-index: 10;
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 24px;
  min-height: 76px;
  padding: 14px clamp(18px, 4.6vw, 66px);
  border-bottom: 1px solid rgba(37, 99, 255, 0.12);
  background: rgba(255, 255, 255, 0.82);
  backdrop-filter: blur(22px);
}

.brand-lockup,
.product-footer span:first-child {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.brand-lockup img,
.product-footer img {
  width: 42px;
  height: 42px;
  object-fit: contain;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 10px 24px rgba(37, 99, 255, 0.14);
}

.brand-lockup span {
  display: grid;
  gap: 3px;
}

.brand-lockup strong {
  color: var(--ink);
  font-size: 22px;
  line-height: 1;
  font-weight: 900;
}

.brand-lockup small {
  color: var(--muted);
  font-size: 11px;
  font-weight: 800;
  text-transform: uppercase;
}

.product-nav {
  display: flex;
  justify-content: center;
  gap: clamp(14px, 2.2vw, 30px);
  min-width: 0;
  color: #56657f;
  font-size: 13px;
  font-weight: 800;
}

.product-nav span {
  display: inline-flex;
  align-items: center;
  min-height: 34px;
  white-space: nowrap;
  color: #52627d;
}

.header-entry,
.hero-entry {
  display: flex;
  align-items: center;
  gap: 10px;
}

.header-entry select,
.role-picker select {
  height: 42px;
  border: 1px solid rgba(37, 99, 255, 0.18);
  border-radius: 12px;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.9);
  padding: 0 36px 0 13px;
  font: inherit;
  font-size: 13px;
  font-weight: 800;
  outline: none;
}

.header-entry button,
.primary-action,
.secondary-action {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 42px;
  border: 0;
  border-radius: 12px;
  padding: 0 18px;
  font: inherit;
  font-weight: 900;
  cursor: pointer;
  transition:
    transform 180ms cubic-bezier(0.2, 0, 0, 1),
    box-shadow 180ms cubic-bezier(0.2, 0, 0, 1);
}

.header-entry button,
.primary-action {
  color: #fff;
  background: linear-gradient(135deg, var(--brand) 0%, var(--cyan) 100%);
  box-shadow: 0 16px 34px rgba(37, 99, 255, 0.22);
}

.header-entry button:hover,
.primary-action:hover {
  transform: translateY(-1px);
  box-shadow: 0 20px 42px rgba(37, 99, 255, 0.28);
}

.hero-section {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: minmax(0, 0.94fr) minmax(420px, 1.06fr);
  gap: clamp(30px, 5vw, 78px);
  align-items: center;
  min-height: calc(100vh - 76px);
  padding: clamp(52px, 7vw, 96px) clamp(18px, 6vw, 76px) clamp(58px, 6vw, 84px);
}

.hero-copy {
  display: grid;
  gap: 22px;
  max-width: 760px;
}

.eyebrow {
  margin: 0;
  color: var(--brand-deep);
  font-size: 12px;
  font-weight: 950;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.hero-copy h1,
.story-copy h2,
.role-copy h2,
.section-heading h2,
.trust-copy h2 {
  margin: 0;
  color: var(--ink);
  font-family: var(--display-font);
  font-weight: 800;
  letter-spacing: 0;
  text-wrap: balance;
}

.hero-copy h1 {
  max-width: 760px;
  font-size: clamp(38px, 4vw, 52px);
  line-height: 1.14;
  background: var(--display-gradient);
  background-clip: text;
  -webkit-background-clip: text;
  color: transparent;
  text-shadow: var(--zh-shadow-display-text, 0 18px 38px rgba(23, 70, 199, 0.14));
}

.hero-copy h1::after {
  content: "";
  display: block;
  width: clamp(96px, 17vw, 176px);
  height: 6px;
  margin-top: 20px;
  border-radius: 999px;
  background: linear-gradient(90deg, var(--brand) 0%, var(--cyan) 68%, rgba(0, 184, 169, 0) 100%);
  box-shadow: 0 10px 24px rgba(37, 99, 255, 0.18);
}

.hero-lede {
  max-width: 650px;
  margin: 0;
  color: var(--muted);
  font-size: clamp(16px, 2vw, 20px);
  line-height: 1.78;
}

.hero-entry {
  width: min(620px, 100%);
  flex-wrap: wrap;
  padding: 10px;
  border: 1px solid rgba(37, 99, 255, 0.14);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.76);
  box-shadow: 0 24px 62px rgba(31, 59, 104, 0.12);
}

.role-picker {
  display: grid;
  grid-template-columns: auto minmax(150px, 1fr);
  align-items: center;
  gap: 10px;
  flex: 1 1 260px;
  min-height: 46px;
  padding: 0 8px;
}

.role-picker label {
  color: var(--muted);
  font-size: 13px;
  font-weight: 900;
}

.role-picker select {
  width: 100%;
  background: #f8fbff;
}

.primary-action {
  flex: 0 0 auto;
  min-height: 48px;
  padding: 0 22px;
}

.hero-proof {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  width: min(620px, 100%);
  border: 1px solid rgba(37, 99, 255, 0.13);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.62);
  overflow: hidden;
}

.hero-proof span {
  display: grid;
  gap: 5px;
  min-height: 86px;
  padding: 16px;
  place-content: center;
  color: var(--muted);
  border-right: 1px solid rgba(37, 99, 255, 0.1);
  font-size: 13px;
  font-weight: 800;
}

.hero-proof span:last-child {
  border-right: 0;
}

.hero-proof strong {
  color: var(--brand-deep);
  font-size: 24px;
  line-height: 1;
}

.hero-visual {
  position: relative;
  min-height: 560px;
  border: 1px solid rgba(37, 99, 255, 0.12);
  border-radius: 30px;
  background:
    linear-gradient(145deg, rgba(255, 255, 255, 0.9), rgba(239, 247, 255, 0.78)),
    radial-gradient(circle at 70% 18%, rgba(0, 184, 169, 0.14), transparent 34%);
  box-shadow: 0 34px 90px rgba(31, 59, 104, 0.15);
  overflow: hidden;
}

.hero-visual::before {
  content: "";
  position: absolute;
  inset: 28px;
  border: 1px dashed rgba(37, 99, 255, 0.28);
  border-radius: 24px;
  background:
    linear-gradient(90deg, rgba(37, 99, 255, 0.055) 1px, transparent 1px),
    linear-gradient(0deg, rgba(37, 99, 255, 0.045) 1px, transparent 1px);
  background-size: 42px 42px;
}

.visual-frame {
  position: absolute;
  inset: 28px;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 12px;
  padding: 34px;
  color: var(--muted);
  text-align: center;
}

.visual-frame img,
.placeholder-board img {
  width: 62px;
  height: 62px;
  object-fit: contain;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 14px 34px rgba(37, 99, 255, 0.16);
}

.visual-frame strong {
  color: var(--ink);
  font-size: 24px;
}

.visual-frame span {
  max-width: 360px;
  font-size: 14px;
  font-weight: 800;
  line-height: 1.6;
}

.story-section {
  position: relative;
  z-index: 1;
}

.story-panel {
  display: grid;
  grid-template-columns: minmax(0, 0.88fr) minmax(420px, 1.12fr);
  gap: clamp(34px, 6vw, 90px);
  align-items: center;
  min-height: 92vh;
  padding: clamp(64px, 8vw, 104px) clamp(18px, 6vw, 76px);
  background: #fff;
}

.story-panel.reverse {
  grid-template-columns: minmax(420px, 1.12fr) minmax(0, 0.88fr);
  background: linear-gradient(180deg, #f7fbff 0%, #ffffff 100%);
}

.story-panel.reverse .story-copy {
  grid-column: 2;
}

.story-panel.reverse .story-visual {
  grid-column: 1;
  grid-row: 1;
}

.story-copy {
  display: grid;
  gap: 16px;
}

.story-copy h2,
.role-copy h2,
.section-heading h2,
.trust-copy h2 {
  font-size: clamp(36px, 5.4vw, 64px);
  line-height: 1.12;
}

.story-copy p,
.role-copy p,
.trust-copy p,
.capability-grid p {
  margin: 0;
  color: var(--muted);
  font-size: 17px;
  line-height: 1.78;
}

.story-visual {
  position: sticky;
  top: 106px;
  display: grid;
  min-height: 510px;
  border: 1px solid rgba(37, 99, 255, 0.12);
  border-radius: 28px;
  background:
    radial-gradient(circle at 76% 20%, rgba(0, 184, 169, 0.13), transparent 34%),
    linear-gradient(145deg, #ffffff 0%, #eef6ff 100%);
  box-shadow: 0 30px 80px rgba(31, 59, 104, 0.13);
  overflow: hidden;
}

.story-visual.compact {
  min-height: 440px;
}

.placeholder-board {
  display: grid;
  place-items: center;
  align-content: center;
  gap: 12px;
  margin: 30px;
  border: 1px dashed rgba(37, 99, 255, 0.28);
  border-radius: 22px;
  color: var(--muted);
  font-weight: 900;
  background:
    linear-gradient(90deg, rgba(37, 99, 255, 0.055) 1px, transparent 1px),
    linear-gradient(0deg, rgba(37, 99, 255, 0.045) 1px, transparent 1px);
  background-size: 42px 42px;
}

.flow-stack {
  display: grid;
  gap: 14px;
  align-content: center;
  padding: 38px;
}

.flow-stack span {
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 82px;
  padding: 0 22px;
  border: 1px solid rgba(37, 99, 255, 0.13);
  border-radius: 18px;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.78);
  box-shadow: 0 12px 30px rgba(37, 99, 255, 0.08);
  font-size: 18px;
  font-weight: 900;
}

.flow-stack svg {
  width: 28px;
  color: var(--brand-deep);
}

.role-section {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: minmax(300px, 0.84fr) minmax(0, 1.16fr);
  gap: clamp(30px, 6vw, 88px);
  align-items: stretch;
  padding: clamp(68px, 8vw, 108px) clamp(18px, 6vw, 76px);
  background: linear-gradient(135deg, #eef5ff 0%, #ffffff 54%, #eefcf9 100%);
}

.role-copy {
  display: grid;
  align-content: center;
  gap: 16px;
  min-height: 340px;
}

.role-list {
  display: grid;
  gap: 12px;
}

.role-list button {
  display: grid;
  grid-template-columns: 58px 1fr auto;
  align-items: center;
  gap: 18px;
  width: 100%;
  min-height: 104px;
  border: 1px solid rgba(37, 99, 255, 0.14);
  border-radius: 20px;
  padding: 18px;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.74);
  text-align: left;
  cursor: pointer;
  transition:
    transform 200ms cubic-bezier(0.2, 0, 0, 1),
    border-color 200ms cubic-bezier(0.2, 0, 0, 1),
    box-shadow 200ms cubic-bezier(0.2, 0, 0, 1);
}

.role-list button:hover,
.role-list button.active {
  transform: translateX(6px);
  border-color: rgba(37, 99, 255, 0.34);
  box-shadow: 0 18px 42px rgba(31, 59, 104, 0.12);
}

.role-list .el-icon {
  width: 58px;
  height: 58px;
  border-radius: 16px;
  color: #fff;
  background: linear-gradient(135deg, var(--brand) 0%, var(--cyan) 100%);
  font-size: 26px;
}

.role-list span {
  display: grid;
  gap: 6px;
}

.role-list strong {
  font-size: 20px;
}

.role-list small {
  color: var(--muted);
  font-size: 14px;
  font-weight: 800;
}

.role-list b {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 82px;
  min-height: 34px;
  border-radius: 999px;
  color: var(--brand-deep);
  background: rgba(37, 99, 255, 0.1);
  font-size: 12px;
}

.capability-section,
.trust-section {
  position: relative;
  z-index: 1;
  padding: clamp(68px, 8vw, 108px) clamp(18px, 6vw, 76px);
  background: #fff;
}

.section-heading {
  display: grid;
  gap: 12px;
  max-width: 860px;
  margin-bottom: 28px;
}

.capability-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.capability-grid article {
  min-height: 248px;
  padding: 28px;
  border: 1px solid rgba(37, 99, 255, 0.13);
  border-radius: 22px;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.96), rgba(247, 251, 255, 0.86)),
    #fff;
  box-shadow: 0 18px 44px rgba(31, 59, 104, 0.09);
}

.capability-grid .el-icon {
  width: 48px;
  height: 48px;
  margin-bottom: 26px;
  border-radius: 15px;
  color: #fff;
  background: linear-gradient(135deg, var(--brand) 0%, var(--cyan) 100%);
  font-size: 24px;
}

.capability-grid h3 {
  margin: 0 0 10px;
  color: var(--ink);
  font-size: 24px;
}

.trust-section {
  display: grid;
  grid-template-columns: minmax(0, 0.95fr) minmax(320px, 1.05fr);
  gap: clamp(30px, 6vw, 88px);
  align-items: center;
  background:
    linear-gradient(135deg, rgba(19, 33, 58, 0.96), rgba(23, 70, 199, 0.92)),
    #13213a;
}

.trust-copy h2,
.trust-copy p,
.trust-copy .eyebrow {
  color: #fff;
}

.trust-copy h2 {
  background: var(--display-gradient-light);
  background-clip: text;
  -webkit-background-clip: text;
  color: transparent;
  text-shadow: 0 18px 42px rgba(0, 184, 169, 0.2);
}

.trust-copy p {
  color: rgba(255, 255, 255, 0.72);
}

.trust-copy .eyebrow {
  color: #9be8df;
}

.trust-lines {
  display: grid;
  gap: 14px;
}

.trust-lines span {
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 76px;
  padding: 0 22px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 18px;
  color: #fff;
  background: rgba(255, 255, 255, 0.08);
  font-size: 18px;
  font-weight: 900;
}

.trust-lines svg {
  width: 26px;
  color: #9be8df;
}

.product-footer {
  position: relative;
  z-index: 1;
  display: flex;
  justify-content: space-between;
  gap: 18px;
  padding: 26px clamp(18px, 6vw, 76px);
  color: var(--muted);
  border-top: 1px solid rgba(37, 99, 255, 0.12);
  background: #fff;
  font-size: 13px;
  font-weight: 800;
}

.product-footer img {
  width: 34px;
  height: 34px;
  border-radius: 10px;
}

@keyframes reveal-up {
  from {
    opacity: 0.2;
    transform: translateY(42px) scale(0.98);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

@supports (animation-timeline: view()) {
  .story-copy,
  .story-visual,
  .role-copy,
  .role-list,
  .capability-grid article,
  .trust-copy,
  .trust-lines {
    animation: reveal-up both;
    animation-timeline: view();
    animation-range: entry 12% cover 44%;
  }
}

@media (max-width: 1080px) {
  .product-header {
    grid-template-columns: 1fr auto;
  }

  .product-nav {
    display: none;
  }

  .hero-section,
  .story-panel,
  .story-panel.reverse,
  .role-section,
  .trust-section {
    grid-template-columns: 1fr;
  }

  .story-panel.reverse .story-copy,
  .story-panel.reverse .story-visual {
    grid-column: auto;
    grid-row: auto;
  }

  .hero-visual,
  .story-visual {
    min-height: 420px;
  }
}

@media (max-width: 760px) {
  .product-header {
    position: relative;
    grid-template-columns: 1fr;
    gap: 14px;
  }

  .header-entry,
  .hero-entry,
  .hero-proof {
    width: 100%;
  }

  .header-entry select,
  .header-entry button,
  .primary-action {
    flex: 1;
  }

  .hero-section {
    min-height: auto;
    padding-top: 36px;
  }

  .hero-copy h1 {
    font-size: 36px;
    line-height: 1.16;
  }

  .role-picker,
  .hero-proof,
  .capability-grid {
    grid-template-columns: 1fr;
  }

  .hero-proof span {
    border-right: 0;
    border-bottom: 1px solid rgba(37, 99, 255, 0.1);
  }

  .hero-proof span:last-child {
    border-bottom: 0;
  }

  .hero-visual,
  .story-visual,
  .story-visual.compact {
    min-height: 320px;
  }

  .role-list button {
    grid-template-columns: 48px 1fr;
  }

  .role-list .el-icon {
    width: 48px;
    height: 48px;
  }

  .role-list b {
    grid-column: 2;
    width: fit-content;
  }

  .product-footer {
    flex-direction: column;
  }
}
</style>
