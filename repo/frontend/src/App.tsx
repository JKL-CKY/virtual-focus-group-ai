import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { Bot, Github } from 'lucide-react'
import { PersonaInput } from './components/PersonaInput'
import { TopicInput } from './components/TopicInput'
import { ResultDisplay } from './components/ResultDisplay'
import { LoadingScreen } from './components/LoadingScreen'
import { focusGroupApi } from './services/api'
import type { Persona, FullPipelineResponse, DiscussionRequest } from './types'

type FormData = {
  topic: string
  personas: Persona[]
  discussion_guidance?: string
  send_email: boolean
  custom_emails?: string
}

const DEFAULT_PERSONAS: Persona[] = [
  {
    name: '张小明',
    age: 25,
    gender: '男',
    occupation: '互联网产品经理',
    personality: '理性分析型，善于提出问题',
    background: '北漂3年，喜欢数码产品和健身',
    voice: 'echo',
    interests: ['数码产品', '健身', '科技'],
  },
  {
    name: '李雨晴',
    age: 28,
    gender: '女',
    occupation: '市场营销专员',
    personality: '活泼开朗，善于表达',
    background: '上海工作，热爱生活和旅行',
    voice: 'alloy',
    interests: ['旅行', '美食', '时尚'],
  },
]

function App() {
  const [isLoading, setIsLoading] = useState(false)
  const [result, setResult] = useState<FullPipelineResponse | null>(null)
  const [activeTab, setActiveTab] = useState<'create' | 'history'>('create')

  const { control, handleSubmit, watch, formState: { isValid } } = useForm<FormData>({
    defaultValues: {
      topic: '',
      personas: DEFAULT_PERSONAS,
      discussion_guidance: '',
      send_email: true,
      custom_emails: '',
    },
    mode: 'onChange',
  })

  const personas = watch('personas')
  const topic = watch('topic')
  const canSubmit = personas.length >= 2 && topic.trim().length > 0 && isValid

  const onSubmit = async (data: FormData) => {
    setIsLoading(true)
    setResult(null)

    try {
      const request: DiscussionRequest = {
        topic: data.topic,
        personas: data.personas,
        discussion_guidance: data.discussion_guidance || undefined,
        send_email: data.send_email,
        custom_emails: data.custom_emails
          ? data.custom_emails.split(',').map(e => e.trim()).filter(Boolean)
          : undefined,
      }

      const response = await focusGroupApi.runFullPipeline(request)
      setResult(response)
    } catch (error: any) {
      setResult({
        session_id: 'error',
        status: 'failed',
        error: error.response?.data?.detail || error.message || '请求失败',
      })
    } finally {
      setIsLoading(false)
    }
  }

  const resetForm = () => {
    setResult(null)
    setIsLoading(false)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-purple-50">
      <header className="bg-white/80 backdrop-blur-md border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center">
                <Bot className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">虚拟焦点小组</h1>
                <p className="text-xs text-gray-500">AI驱动的消费者洞察工厂</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <div className="flex bg-gray-100 rounded-lg p-1">
                <button
                  onClick={() => { setActiveTab('create'); resetForm() }}
                  className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${
                    activeTab === 'create'
                      ? 'bg-white text-gray-900 shadow-sm'
                      : 'text-gray-500 hover:text-gray-700'
                  }`}
                >
                  创建任务
                </button>
                <button
                  onClick={() => setActiveTab('history')}
                  className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${
                    activeTab === 'history'
                      ? 'bg-white text-gray-900 shadow-sm'
                      : 'text-gray-500 hover:text-gray-700'
                  }`}
                >
                  历史记录
                </button>
              </div>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {activeTab === 'create' && (
          <>
            {isLoading ? (
              <LoadingScreen />
            ) : result ? (
              <div>
                <button
                  onClick={resetForm}
                  className="mb-6 text-blue-600 hover:text-blue-700 font-medium"
                >
                  ← 创建新任务
                </button>
                <ResultDisplay result={result} />
              </div>
            ) : (
              <form onSubmit={handleSubmit(onSubmit)} className="space-y-8">
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                  <div className="space-y-6">
                    <PersonaInput control={control} />
                  </div>
                  <div className="space-y-6">
                    <TopicInput control={control} />

                    <div className="card bg-gradient-to-br from-blue-50 to-purple-50 border-blue-100">
                      <h3 className="font-semibold text-gray-800 mb-4">开始讨论</h3>
                      <p className="text-sm text-gray-600 mb-4">
                        确认所有设置后，点击下方按钮启动虚拟焦点小组。系统将自动完成讨论、录音、转录、分析和报告发送的全流程。
                      </p>
                      <div className="flex items-center justify-between text-sm text-gray-500 mb-4">
                        <span>参与者人数: {personas.length} 人</span>
                        <span>预计耗时: 2-5 分钟</span>
                      </div>
                      <button
                        type="submit"
                        disabled={!canSubmit}
                        className="w-full btn-primary text-center"
                      >
                        {canSubmit ? '🚀 启动虚拟焦点小组' : '请完善必要信息'}
                      </button>
                      {!canSubmit && (
                        <p className="text-xs text-amber-600 mt-2 text-center">
                          {personas.length < 2
                            ? '至少需要2个虚拟用户'
                            : '请输入讨论主题'}
                        </p>
                      )}
                    </div>
                  </div>
                </div>
              </form>
            )}
          </>
        )}

        {activeTab === 'history' && <HistoryView />}
      </main>

      <footer className="border-t border-gray-200 bg-white/50 mt-16">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="flex items-center justify-between text-sm text-gray-500">
            <p>© 2024 虚拟焦点小组系统 | AI驱动的消费者洞察平台</p>
            <div className="flex items-center gap-4">
              <a href="#" className="hover:text-gray-700 flex items-center gap-1">
                <Github className="w-4 h-4" />
                文档
              </a>
              <a href="#" className="hover:text-gray-700">API</a>
              <a href="#" className="hover:text-gray-700">关于</a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}

function HistoryView() {
  const [sessions, setSessions] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useState(() => {
    focusGroupApi.getSessions()
      .then(data => setSessions(data.sessions))
      .catch(() => setSessions([]))
      .finally(() => setLoading(false))
  })

  if (loading) {
    return <div className="text-center py-12 text-gray-500">加载中...</div>
  }

  if (sessions.length === 0) {
    return (
      <div className="text-center py-16">
        <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <Bot className="w-8 h-8 text-gray-400" />
        </div>
        <h3 className="text-lg font-medium text-gray-700 mb-2">暂无历史记录</h3>
        <p className="text-gray-500">创建你的第一个虚拟焦点小组任务吧！</p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <h2 className="text-2xl font-bold text-gray-900">历史任务</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {sessions.map((session: any) => (
          <div key={session.session_id} className="card-hover">
            <h3 className="font-medium text-gray-800 mb-2 truncate">
              {session.topic || '未命名任务'}
            </h3>
            <p className="text-sm text-gray-500 mb-3">
              ID: {session.session_id.slice(0, 8)}...
            </p>
            <div className="flex items-center justify-between">
              <span className={`px-2 py-1 text-xs rounded-full ${
                session.has_report
                  ? 'bg-green-100 text-green-700'
                  : 'bg-amber-100 text-amber-700'
              }`}>
                {session.has_report ? '已完成' : '处理中'}
              </span>
              <span className="text-xs text-gray-400">
                {new Date(session.created_at * 1000).toLocaleDateString()}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default App
