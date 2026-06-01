# 虚拟焦点小组 - AI会议纪要工厂

利用生成式AI构建虚拟焦点小组的会议纪要工厂，实现24/7无真人会议的消费者洞察。

## 系统架构

```
前端 (React + TypeScript)
    ↓
后端API (FastAPI + Python)
    ├─ LLM对话服务 (OpenAI GPT)
    ├─ TTS语音合成 (Edge TTS)
    ├─ 音频处理 (librosa + Whisper + pyannote)
    ├─ 报告生成 (OpenAI GPT)
    └─ 邮件发送 (SMTP)
```

## 功能特性

- 🎭 **虚拟用户画像**: 自定义多个虚拟消费者的年龄、职业、性格、背景
- 💬 **AI模拟讨论**: LLM驱动的多角色自然语言对话
- 🔊 **语音合成**: TTS生成真实语音讨论音频
- 🎯 **音频处理**: 标准管道处理 (librosa + Whisper + pyannote)
- 📊 **智能报告**: OpenAI提炼焦点小组洞察报告
- 📧 **邮件推送**: 自动发送报告给市场部
- 🌍 **24/7运行**: 无真人参与，全天候获取消费者洞察

## 快速开始

### 方式一：Docker部署（推荐）

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的API密钥

# 2. 启动服务
docker-compose up -d

# 3. 访问前端
# http://localhost:3000
```

### 方式二：本地开发

#### 后端服务

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件

# 启动服务
python main.py
# API文档: http://localhost:8000/docs
```

#### 前端服务

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
# 访问: http://localhost:3000
```

## 环境变量配置

### 必需配置

| 变量名 | 说明 | 示例 |
|--------|------|------|
| `OPENAI_API_KEY` | OpenAI API密钥 | `sk-xxxxxx` |
| `PYANNOTE_AUTH_TOKEN` | HuggingFace Token (用于说话人分离) | `hf_xxxxxx` |

### 邮件配置 (可选)

| 变量名 | 说明 | 示例 |
|--------|------|------|
| `SMTP_HOST` | SMTP服务器地址 | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP端口 | `587` |
| `SMTP_USERNAME` | SMTP用户名 | `your@email.com` |
| `SMTP_PASSWORD` | SMTP密码 | `your-app-password` |
| `MARKETING_EMAILS` | 默认收件人(逗号分隔) | `a@co.com,b@co.com` |

## API接口

### 完整流水线
```http
POST /api/v1/run
Content-Type: application/json

{
  "topic": "讨论主题",
  "personas": [...],
  "discussion_guidance": "讨论引导",
  "send_email": true,
  "custom_emails": []
}
```

### 其他接口
- `GET /api/v1/sessions` - 获取历史任务列表
- `GET /api/v1/report/{session_id}` - 下载报告
- `GET /api/v1/audio/{session_id}` - 下载音频
- `GET /api/v1/health` - 健康检查

## 项目结构

```
auto6/
├── backend/
│   ├── main.py              # FastAPI主入口
│   ├── config.py            # 配置管理
│   ├── requirements.txt     # Python依赖
│   ├── Dockerfile           # Docker配置
│   ├── api/
│   │   ├── schemas.py       # 数据模型
│   │   └── routes.py        # API路由
│   ├── services/
│   │   ├── llm_service.py      # LLM对话服务
│   │   ├── tts_service.py      # TTS语音合成
│   │   ├── audio_processor.py  # 音频处理
│   │   ├── report_generator.py # 报告生成
│   │   ├── email_service.py    # 邮件服务
│   │   └── pipeline.py         # 流水线编排
│   └── utils/
│       └── file_manager.py  # 文件管理工具
├── frontend/
│   ├── src/
│   │   ├── components/      # React组件
│   │   ├── services/        # API服务
│   │   ├── types/           # TypeScript类型
│   │   └── App.tsx          # 主应用
│   ├── package.json
│   ├── tailwind.config.js
│   ├── vite.config.ts
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## 工作流程

1. **输入配置**: 前端输入虚拟用户画像和讨论话题
2. **LLM模拟讨论**: 后端使用GPT模拟多位虚拟消费者展开多轮对话
3. **TTS生成音频**: 将每轮对话转换为语音，合并为完整讨论音频
4. **音频处理**: 
   - librosa: 音频预处理和特征提取
   - Whisper: 语音转文字转录
   - pyannote: 说话人分离识别
5. **报告生成**: OpenAI再次分析转录内容，提炼为结构化焦点小组报告
6. **邮件发送**: 将Markdown报告发送给市场部

## 技术栈

**后端**:
- FastAPI - 高性能Python Web框架
- OpenAI API - GPT-4 对话和分析
- Edge TTS - 免费语音合成
- librosa - 音频处理
- Whisper - 语音识别
- pyannote.audio - 说话人分离
- aiosmtplib - 异步邮件发送

**前端**:
- React 18 + TypeScript
- Vite - 构建工具
- Tailwind CSS - 样式框架
- React Hook Form - 表单管理
- Axios - HTTP客户端
- Lucide React - 图标库

## 注意事项

1. **API费用**: 使用OpenAI API会产生费用，请合理控制调用频率
2. **处理时间**: 完整流水线处理需要2-5分钟，取决于讨论长度
3. **模型下载**: 首次运行会自动下载Whisper和pyannote模型
4. **语音质量**: 建议使用不同的音色参数区分不同虚拟用户

## License

MIT
