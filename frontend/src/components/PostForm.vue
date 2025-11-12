<template>
  <div>
    <h2 style="margin-bottom: 12px">写新Blog</h2>

    <div class="post-form">
      <div class="form-panel">
        <div class="form-field">
          <label>标题</label>
          <input
            type="text"
            v-model="title"
            :disabled="submitting"
            placeholder="输入Blog标题"
          />
          <div v-if="errors.title" style="color: #ef4444; font-size: 0.9rem">
            {{ errors.title }}
          </div>
        </div>

        <div class="form-field">
          <label>标签（回车添加）</label>
          <input
            type="search"
            v-model="tagBuffer"
            @keyup.enter.prevent="addTag"
            :disabled="submitting"
            placeholder="输入标签后按回车"
          />
          <div class="tag-list" style="margin-top: 6px">
            <span v-for="(t, i) in tags" :key="i" class="tag-chip">
              {{ t }} <button @click="removeTag(i)" title="移除">×</button>
            </span>
          </div>
        </div>

        <div class="form-field">
          <label>正文（支持 Markdown）</label>
          <textarea
            v-model="content"
            rows="12"
            :disabled="submitting"
            placeholder="在这里写正文，右侧可实时预览"
          ></textarea>
          <div v-if="errors.content" style="color: #ef4444; font-size: 0.9rem">
            {{ errors.content }}
          </div>
        </div>

        <div class="form-field">
          <label>插入图片</label>
          <input
            type="file"
            accept="image/*"
            @change="onImageSelected"
            :disabled="submitting"
          />
          <small style="color: var(--muted)"
            >上传后会把图片以 Markdown 形式插入到正文光标处</small
          >
        </div>

        <!-- <div class="form-field">
          <label>插入视频链接</label>
          <div style="display: flex; gap: 8px; align-items: center">
            <input
              v-model="videoUrl"
              type="text"
              placeholder="输入视频链接（外链），然后点击插入"
              :disabled="submitting"
            />
            <button
              class="btn-secondary"
              @click="insertVideo"
              :disabled="!videoUrl"
            >
              插入视频
            </button>
          </div>
          <small style="color: var(--muted)"
            >视频将以 &lt;video controls&gt; 标签插入（支持直链 mp4）</small
          >
        </div> -->

        <div class="form-actions">
          <button class="btn-primary" :disabled="submitting" @click="create">
            {{ submitting ? "发布中..." : "发布Blog" }}
          </button>
          <button class="btn-secondary" @click="preview = !preview">
            {{ preview ? "隐藏预览" : "显示预览" }}
          </button>
          <span v-if="success" style="color: green; font-weight: 600"
            >发布成功！</span
          >
        </div>
      </div>

      <div class="preview-panel" v-if="preview">
        <div
          style="
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
          "
        >
          <strong>实时预览</strong>
          <small style="color: var(--muted)">使用 Markdown 渲染</small>
        </div>
        <div class="preview-card post-content" v-html="htmlPreview"></div>
      </div>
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
      tags: [],
      tagBuffer: "",
      submitting: false,
      preview: true,
      htmlPreview: "",
      errors: {},
      success: false,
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
    addTag() {
      const v = (this.tagBuffer || "").trim();
      if (!v) return;
      if (!this.tags.includes(v)) this.tags.push(v);
      this.tagBuffer = "";
    },
    async onImageSelected(e) {
      const f = e.target.files && e.target.files[0];
      if (!f) return;
      // only images
      if (!f.type.startsWith("image/")) {
        alert("请选择图片文件");
        return;
      }
      const fd = new FormData();
      fd.append("file", f);
      try {
        this.submitting = true;
        const res = await axios.post("http://localhost:8000/upload", fd, {
          headers: { "Content-Type": "multipart/form-data" },
        });
        const url = res.data.url;
        // insert markdown image at the end (simple approach)
        this.content = (this.content || "") + `\n\n![](${url})\n`;
        this.renderPreview();
      } catch (err) {
        alert("图片上传失败");
      } finally {
        this.submitting = false;
      }
    },

    insertVideo() {
      const v = (this.videoUrl || "").trim();
      if (!v) return;
      // insert HTML5 video tag block
      const block = `\n\n<video controls style="max-width:100%;">\n  <source src="${v}" />\n  您的浏览器不支持 video 标签\n</video>\n`;
      this.content = (this.content || "") + block;
      this.videoUrl = "";
      this.renderPreview();
    },
    removeTag(i) {
      this.tags.splice(i, 1);
    },
    validate() {
      this.errors = {};
      if (!this.title.trim()) this.errors.title = "标题不能为空";
      if (!this.content.trim()) this.errors.content = "正文不能为空";
      return Object.keys(this.errors).length === 0;
    },
    async create() {
      if (!this.validate()) return;
      this.submitting = true;
      this.success = false;
      try {
        const res = await axios.post("http://localhost:8000/posts", {
          title: this.title,
          content: this.content,
          tags: this.tags,
        });
        // reset
        this.title = "";
        this.content = "";
        this.tags = [];
        this.tagBuffer = "";
        this.preview = true;
        this.renderPreview();
        this.$emit("created", res.data);
        this.success = true;
        setTimeout(() => (this.success = false), 3500);
      } catch (e) {
        const msg = e?.response?.data?.detail || "发布失败，请稍后重试";
        alert(msg);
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
