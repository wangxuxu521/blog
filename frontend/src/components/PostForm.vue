<template>
  <div>
    <h2>写新文章</h2>
    <div>
      <input v-model="title" placeholder="标题" />
    </div>
    <div style="margin-top: 8px">
      <input v-model="tagsInput" placeholder="标签（逗号分隔）" />
    </div>
    <div style="margin-top: 8px">
      <textarea v-model="content" placeholder="正文" rows="10"></textarea>
    </div>
    <div style="margin-top: 8px; display: flex; gap: 8px; align-items: center">
      <button :disabled="submitting" @click="create">
        {{ submitting ? "发布中..." : "发布" }}
      </button>
      <button @click="preview = !preview">
        {{ preview ? "隐藏预览" : "显示预览" }}
      </button>
    </div>

    <div
      v-if="preview"
      style="
        margin-top: 12px;
        border-top: 1px solid rgba(0, 0, 0, 0.06);
        padding-top: 12px;
      "
    >
      <h3>预览</h3>
      <div v-html="htmlPreview"></div>
    </div>
  </div>
</template>

<script>
import axios from "axios";
import MarkdownIt from "markdown-it";
import prism from "prismjs";

export default {
  data() {
    return {
      title: "",
      content: "",
      tagsInput: "",
      submitting: false,
      preview: false,
      htmlPreview: "",
    };
  },
  watch: {
    content() {
      this.renderPreview();
    },
  },
  methods: {
    renderPreview() {
      const md = new MarkdownIt({ html: true, linkify: true });
      this.htmlPreview = md.render(this.content || "");
      this.$nextTick(() => {
        try {
          prism.highlightAll();
        } catch (e) {}
      });
    },
    async create() {
      if (!this.title.trim()) {
        alert("请输入标题");
        return;
      }
      if (!this.content.trim()) {
        alert("请输入正文");
        return;
      }
      this.submitting = true;
      try {
        const tags = this.tagsInput
          .split(",")
          .map((t) => t.trim())
          .filter((t) => t);
        const res = await axios.post("http://localhost:8000/posts", {
          title: this.title,
          content: this.content,
          tags: tags,
        });
        this.title = "";
        this.content = "";
        this.tagsInput = "";
        this.preview = false;
        this.$emit("created", res.data);
      } catch (e) {
        alert("发布失败");
      } finally {
        this.submitting = false;
      }
    },
  },
  mounted() {
    this.renderPreview();
  },
};
</script>
