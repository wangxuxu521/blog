<template>
  <aside class="sidebar">
    <div class="card">
      <h3>关于</h3>
      <p style="color: var(--muted)">这是</p>
    </div>
    <div style="height: 16px"></div>
    <div class="card">
      <h4>快速链接</h4>
      <ul style="padding-left: 16px; color: var(--muted)">
        <li><router-link to="/">首页</router-link></li>
        <li><router-link to="/new">写Blog</router-link></li>
        <li><router-link to="/agent">问答助手</router-link></li>
      </ul>
    </div>
  </aside>
</template>

<script>
export default { name: "Sidebar" };
</script>
