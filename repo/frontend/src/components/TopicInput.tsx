import { Control } from 'react-hook-form'
import { MessageSquare, Mail } from 'lucide-react'
import type { Persona } from '@/types'

interface TopicInputProps {
  control: Control<{
    topic: string
    personas: Persona[]
    discussion_guidance?: string
    send_email: boolean
    custom_emails?: string
  }>
}

const TOPIC_EXAMPLES = [
  '消费者对新能源汽车的购买意愿和顾虑',
  '年轻人对奶茶品牌的偏好和消费习惯',
  '用户对智能家居产品的接受度和使用场景',
  '职场人士对在线办公软件的评价和需求',
]

export function TopicInput({ control }: TopicInputProps) {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-2 mb-4">
        <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-xl flex items-center justify-center">
          <MessageSquare className="w-5 h-5 text-white" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-gray-900">讨论设置</h3>
          <p className="text-sm text-gray-500">设置讨论主题和相关配置</p>
        </div>
      </div>

      <div className="card space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            讨论主题 *
          </label>
          <textarea
            {...control.register('topic', { required: true })}
            className="input-field resize-none"
            rows={3}
            placeholder="请输入你想让虚拟消费者讨论的主题，例如：消费者对我们新推出的APP有什么看法？"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-600 mb-2">
            快速选择示例主题
          </label>
          <div className="flex flex-wrap gap-2">
            {TOPIC_EXAMPLES.map((example, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => control._formValues.topic = example}
                className="px-3 py-1.5 text-xs bg-gray-100 text-gray-600 rounded-full hover:bg-gray-200 transition-colors truncate max-w-[250px]"
                title={example}
              >
                {example}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            讨论引导说明（可选）
          </label>
          <textarea
            {...control.register('discussion_guidance')}
            className="input-field resize-none"
            rows={2}
            placeholder="例如：请重点讨论价格敏感点和功能需求，每人至少表达一个观点"
          />
        </div>
      </div>

      <div className="card space-y-4">
        <div className="flex items-center gap-2">
          <Mail className="w-5 h-5 text-gray-500" />
          <span className="font-medium text-gray-800">邮件通知设置</span>
        </div>

        <label className="flex items-center gap-3 cursor-pointer">
          <input
            type="checkbox"
            {...control.register('send_email')}
            className="w-5 h-5 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
          />
          <span className="text-gray-700">完成后发送报告邮件</span>
        </label>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            自定义收件邮箱（可选，用逗号分隔）
          </label>
          <input
            {...control.register('custom_emails')}
            className="input-field"
            placeholder="如：marketing@company.com, manager@company.com"
          />
          <p className="text-xs text-gray-500 mt-1">
            留空则发送到系统配置的默认邮箱
          </p>
        </div>
      </div>
    </div>
  )
}
