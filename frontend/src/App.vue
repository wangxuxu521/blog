<template>
  <div>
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
            <router-link to="/new">写文章</router-link>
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
    <div class="app-container" style="padding-top: 8px; padding-bottom: 4px">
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
  </div>
</template>

<script>
import Sidebar from "./components/Sidebar.vue";

export default {
  name: "App",
  components: { Sidebar },
  data() {
    return { themeDark: false, showHeader: true };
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
  },
};
</script>
