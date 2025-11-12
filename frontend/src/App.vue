<template>
  <div :class="{ collapsed: isCollapsed }">
    <!-- header element: show/hide the whole header (包括背景图) via v-show -->
    <header
      v-show="showHeader"
      class="app-header"
      style="padding: 12px 0; min-height: 140px"
    >
      <div
        class="app-container"
        style="
          display: flex;
          align-items: center;
          justify-content: space-between;
        "
      >
        <div style="display: flex; gap: 12px; align-items: center">
          <h1 style="margin: 0; font-size: 1.25rem">博客</h1>
          <nav style="display: flex; gap: 12px; align-items: center">
            <router-link to="/">首页</router-link>
            <router-link to="/new">写Blog</router-link>
          </nav>
        </div>
        <div>
          <button class="theme-toggle" @click="toggleTheme">
            {{ themeDark ? "浅色" : "深色" }}
          </button>
        </div>
      </div>
    </header>

    <!-- persistent toggle control so user can re-open the header when it's hidden -->
    <div
      class="app-container persistent-controls"
      style="padding-top: 8px; padding-bottom: 4px"
    >
      <div style="display: flex; justify-content: flex-end">
        <button class="theme-toggle" @click="toggleHeader">
          {{ showHeader ? "隐藏页眉" : "显示页眉" }}
        </button>
      </div>
    </div>

    <div class="app-container">
      <main class="content-card">
        <router-view />
      </main>
      <Sidebar />
    </div>

    <!-- collapse toggle button (固定在右下角) -->
    <button
      class="collapse-toggle"
      @click="toggleCollapse"
      :aria-pressed="isCollapsed"
      :title="isCollapsed ? '展开内容' : '收起内容'"
    >
      {{ isCollapsed ? "显示" : "收起" }}
    </button>
  </div>
</template>

<script>
import Sidebar from "./components/Sidebar.vue";

export default {
  name: "App",
  components: { Sidebar },
  data() {
    return { themeDark: false, showHeader: true, isCollapsed: false };
  },
  mounted() {
    const saved = localStorage.getItem("theme-dark");
    this.themeDark =
      saved === "1" ||
      (saved === null &&
        window.matchMedia &&
        window.matchMedia("(prefers-color-scheme: dark)").matches);
    this.applyTheme();
  },
  methods: {
    toggleTheme() {
      this.themeDark = !this.themeDark;
      localStorage.setItem("theme-dark", this.themeDark ? "1" : "0");
      this.applyTheme();
    },
    toggleHeader() {
      this.showHeader = !this.showHeader;
    },
    applyTheme() {
      if (this.themeDark) document.documentElement.classList.add("dark");
      else document.documentElement.classList.remove("dark");
    },
    toggleCollapse() {
      this.isCollapsed = !this.isCollapsed;
      // persist choice so refresh keeps the minimal view
      try {
        localStorage.setItem("layout-collapsed", this.isCollapsed ? "1" : "0");
      } catch (e) {}
    },
  },
  created() {
    try {
      const saved = localStorage.getItem("layout-collapsed");
      this.isCollapsed = saved === "1";
    } catch (e) {}
  },
};
</script>
