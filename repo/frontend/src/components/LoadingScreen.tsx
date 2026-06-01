import { useState, useEffect } from 'react'
import { Bot, MessageSquare, Volume2, FileText, Mail, Sparkles } from 'lucide-react'

const STEPS = [
  { icon: Bot, text: '正在生成虚拟用户对话...', key: 'discussion' },
  { icon: Volume2, text: '正在合成语音音频...', key: 'tts' },
  { icon: MessageSquare, text: '正在处理音频转录...', key: 'transcribe' },
  { icon: Sparkles, text: '正在提炼市场洞察...', key: 'analyze' },
  { icon: FileText, text: '正在生成焦点小组报告...', key: 'report' },
  { icon: Mail, text: '正在发送邮件通知...', key: 'email' },
]

export function LoadingScreen() {
  const [currentStep, setCurrentStep] = useState(0)

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStep(prev => (prev + 1) % STEPS.length)
    }, 3000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="min-h-[600px] flex flex-col items-center justify-center">
      <div className="relative w-32 h-32 mb-8">
        <div className="absolute inset-0 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full animate-pulse-slow opacity-30" />
        <div className="absolute inset-2 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
          <Bot className="w-12 h-12 text-white animate-bounce" />
        </div>
      </div>

      <h2 className="text-2xl font-bold text-gray-800 mb-2">AI正在进行焦点小组讨论</h2>
      <p className="text-gray-500 mb-8">整个过程大约需要2-5分钟，请耐心等待</p>

      <div className="w-full max-w-md space-y-3">
        {STEPS.map((step, index) => {
          const Icon = step.icon
          const isActive = index === currentStep
          const isCompleted = index < currentStep

          return (
            <div
              key={step.key}
              className={`flex items-center gap-3 p-3 rounded-xl transition-all duration-300 ${
                isActive
                  ? 'bg-blue-50 border border-blue-200'
                  : isCompleted
                  ? 'bg-green-50 border border-green-200'
                  : 'bg-gray-50 border border-gray-100'
              }`}
            >
              <div
                className={`w-8 h-8 rounded-full flex items-center justify-center transition-all duration-300 ${
                  isActive
                    ? 'bg-blue-500 text-white'
                    : isCompleted
                    ? 'bg-green-500 text-white'
                    : 'bg-gray-200 text-gray-400'
                }`}
              >
                <Icon className="w-4 h-4" />
              </div>
              <span
                className={`text-sm font-medium transition-all duration-300 ${
                  isActive
                    ? 'text-blue-700'
                    : isCompleted
                    ? 'text-green-700'
                    : 'text-gray-400'
                }`}
              >
                {step.text}
              </span>
              {isActive && (
                <div className="ml-auto flex gap-1">
                  <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              )}
            </div>
          )
        })}
      </div>

      <div className="mt-8 text-sm text-gray-400">
        💡 虚拟消费者正在热烈讨论中...
      </div>
    </div>
  )
}
