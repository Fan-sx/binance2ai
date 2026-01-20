<template>
  <el-card class="analysis-report-card">
    <template #header>
      <div class="card-header">
        <span>AI 分析报告</span>
        <el-tag v-if="report" type="success" size="small">已生成</el-tag>
        <el-tag v-else type="info" size="small">等待分析</el-tag>
      </div>
    </template>
    
    <div v-if="report" class="markdown-body" v-html="renderedMarkdown"></div>
    
    <el-empty 
      v-else 
      description="暂无分析报告"
      :image-size="120"
    >
      <template #description>
        <p class="empty-description">
          请先查看 K 线图，然后点击 "AI 智能分析" 按钮获取专业的交易分析报告
        </p>
      </template>
    </el-empty>
  </el-card>
</template>

<script setup>
import { computed } from 'vue'
import MarkdownIt from 'markdown-it'

const props = defineProps({
  report: {
    type: String,
    default: ''
  }
})

// 配置 Markdown 渲染器
const md = new MarkdownIt({
  html: false,        // 禁用 HTML 标签以提高安全性
  linkify: true,      // 自动转换 URL 为链接
  typographer: true,  // 启用智能引号和其他排版优化
  breaks: true        // 将换行符转换为 <br>
})

// 自定义渲染规则以提高兼容性
md.renderer.rules.table_open = () => '<table class="md-table">\n'
md.renderer.rules.table_close = () => '</table>\n'

md.renderer.rules.heading_open = (tokens, idx) => {
  const level = tokens[idx].tag
  return `<${level} class="md-heading md-${level}">`
}

md.renderer.rules.heading_close = (tokens, idx) => {
  const level = tokens[idx].tag
  return `</${level}>\n`
}

// 自定义列表渲染
md.renderer.rules.bullet_list_open = () => '<ul class="md-list">\n'
md.renderer.rules.ordered_list_open = () => '<ol class="md-list">\n'

// 自定义段落渲染
md.renderer.rules.paragraph_open = () => '<p class="md-paragraph">'
md.renderer.rules.paragraph_close = () => '</p>\n'

const renderedMarkdown = computed(() => {
  if (!props.report) return ''
  
  try {
    console.log('Rendering markdown, length:', props.report.length)
    
    // 直接渲染，不做过多预处理
    let html = md.render(props.report)
    
    console.log('Rendered HTML length:', html.length)
    console.log('HTML preview:', html.substring(0, 200))
    
    return html
  } catch (error) {
    console.error('Markdown render error:', error)
    // 降级处理：返回格式化的纯文本
    return `<div class="fallback-content"><pre>${props.report}</pre></div>`
  }
})
</script>

<style scoped>
.analysis-report-card {
  margin-top: 20px;
  min-height: 400px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: bold;
  font-size: 16px;
}

.empty-description {
  color: #909399;
  font-size: 14px;
  line-height: 1.6;
  max-width: 400px;
  margin: 10px auto;
}

.markdown-body {
  padding: 24px;
  line-height: 1.8;
  color: #303133;
  min-height: 300px;
  max-height: 800px;
  overflow-y: auto;
  font-size: 15px;
}

/* 滚动条样式 */
.markdown-body::-webkit-scrollbar {
  width: 8px;
}

.markdown-body::-webkit-scrollbar-track {
  background: #F5F7FA;
  border-radius: 4px;
}

.markdown-body::-webkit-scrollbar-thumb {
  background: #C0C4CC;
  border-radius: 4px;
}

.markdown-body::-webkit-scrollbar-thumb:hover {
  background: #909399;
}

/* 标题样式 */
.markdown-body :deep(h1),
.markdown-body :deep(.md-h1) {
  font-size: 28px;
  font-weight: bold;
  margin: 28px 0 16px 0;
  padding-bottom: 12px;
  border-bottom: 3px solid #409EFF;
  color: #303133;
  line-height: 1.4;
}

.markdown-body :deep(h2),
.markdown-body :deep(.md-h2) {
  font-size: 24px;
  font-weight: bold;
  margin: 24px 0 14px 0;
  color: #409EFF;
  padding-left: 12px;
  border-left: 5px solid #409EFF;
  line-height: 1.4;
}

.markdown-body :deep(h3),
.markdown-body :deep(.md-h3) {
  font-size: 20px;
  font-weight: 600;
  margin: 20px 0 12px 0;
  color: #606266;
  line-height: 1.4;
}

.markdown-body :deep(h4),
.markdown-body :deep(.md-h4) {
  font-size: 18px;
  font-weight: 600;
  margin: 16px 0 10px 0;
  color: #606266;
  line-height: 1.4;
}

/* 段落样式 */
.markdown-body :deep(p),
.markdown-body :deep(.md-paragraph) {
  margin: 14px 0;
  line-height: 1.8;
  text-align: justify;
}

/* 列表样式 */
.markdown-body :deep(ul), 
.markdown-body :deep(ol),
.markdown-body :deep(.md-list) {
  margin: 14px 0;
  padding-left: 32px;
}

.markdown-body :deep(li) {
  margin: 10px 0;
  line-height: 1.7;
  position: relative;
}

.markdown-body :deep(ul li) {
  list-style-type: disc;
}

.markdown-body :deep(ul li::marker) {
  color: #409EFF;
  font-size: 1.2em;
}

.markdown-body :deep(ol li) {
  list-style-type: decimal;
}

.markdown-body :deep(ol li::marker) {
  color: #409EFF;
  font-weight: bold;
}

/* 嵌套列表 */
.markdown-body :deep(li > ul),
.markdown-body :deep(li > ol) {
  margin: 8px 0;
}

/* 文本样式 */
.markdown-body :deep(strong) {
  font-weight: 700;
  color: #E6A23C;
  padding: 0 2px;
}

.markdown-body :deep(em) {
  font-style: italic;
  color: #909399;
}

/* Emoji 样式 */
.markdown-body :deep(.emoji) {
  font-size: 1.2em;
  vertical-align: middle;
  display: inline-block;
  margin: 0 2px;
}

.markdown-body :deep(code) {
  background-color: #F5F7FA;
  padding: 3px 8px;
  border-radius: 4px;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 14px;
  color: #E6A23C;
}

.markdown-body :deep(pre) {
  background-color: #F5F7FA;
  padding: 16px;
  border-radius: 6px;
  overflow-x: auto;
  margin: 16px 0;
  border: 1px solid #EBEEF5;
}

.markdown-body :deep(pre code) {
  background-color: transparent;
  padding: 0;
  color: #303133;
}

.markdown-body :deep(blockquote) {
  border-left: 4px solid #409EFF;
  padding: 12px 16px;
  margin: 16px 0;
  background-color: #F0F9FF;
  color: #606266;
  border-radius: 4px;
}

.markdown-body :deep(table) {
  border-collapse: collapse;
  width: 100%;
  margin: 16px 0;
}

.markdown-body :deep(table th),
.markdown-body :deep(table td) {
  border: 1px solid #DCDFE6;
  padding: 10px 12px;
  text-align: left;
}

.markdown-body :deep(table th) {
  background-color: #F5F7FA;
  font-weight: bold;
}

.markdown-body :deep(table tr:hover) {
  background-color: #F5F7FA;
}

.markdown-body :deep(hr) {
  border: none;
  border-top: 1px solid #DCDFE6;
  margin: 20px 0;
}

.markdown-body :deep(a) {
  color: #409EFF;
  text-decoration: none;
}

.markdown-body :deep(a:hover) {
  text-decoration: underline;
}

/* 特殊标记样式 */
.markdown-body :deep(.highlight) {
  background-color: #FEF0F0;
  padding: 2px 4px;
  border-radius: 3px;
}

/* 降级内容样式 */
.fallback-content {
  padding: 20px;
  background-color: #F5F7FA;
  border-radius: 8px;
  border: 1px solid #EBEEF5;
}

.fallback-content pre {
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: inherit;
  font-size: 14px;
  line-height: 1.8;
  color: #303133;
  margin: 0;
}

/* 响应式优化 */
@media (max-width: 768px) {
  .markdown-body {
    padding: 16px;
    font-size: 14px;
    max-height: 600px;
  }
  
  .markdown-body :deep(h1),
  .markdown-body :deep(.md-h1) {
    font-size: 24px;
    margin: 20px 0 12px 0;
  }
  
  .markdown-body :deep(h2),
  .markdown-body :deep(.md-h2) {
    font-size: 20px;
    margin: 18px 0 10px 0;
  }
  
  .markdown-body :deep(h3),
  .markdown-body :deep(.md-h3) {
    font-size: 18px;
    margin: 16px 0 8px 0;
  }
  
  .markdown-body :deep(h4),
  .markdown-body :deep(.md-h4) {
    font-size: 16px;
    margin: 14px 0 8px 0;
  }
  
  .markdown-body :deep(ul),
  .markdown-body :deep(ol) {
    padding-left: 24px;
  }
  
  .markdown-body :deep(table) {
    font-size: 13px;
  }
  
  .markdown-body :deep(table th),
  .markdown-body :deep(table td) {
    padding: 8px;
  }
}
</style>
