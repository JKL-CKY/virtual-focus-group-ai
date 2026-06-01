import { useFieldArray, Control } from 'react-hook-form'
import { X, Plus, User } from 'lucide-react'
import type { Persona } from '@/types'

interface PersonaInputProps {
  control: Control<{
    topic: string
    personas: Persona[]
    discussion_guidance?: string
    send_email: boolean
    custom_emails?: string
  }>
}

const VOICE_OPTIONS = [
  { value: 'alloy', label: '女声-普通话' },
  { value: 'echo', label: '男声-年轻' },
  { value: 'fable', label: '女声-温柔' },
  { value: 'onyx', label: '男声-成熟' },
  { value: 'nova', label: '女声-活泼' },
  { value: 'shimmer', label: '男声-阳光' },
]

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

export function PersonaInput({ control }: PersonaInputProps) {
  const { fields, append, remove } = useFieldArray({
    control,
    name: 'personas',
  })

  const addDefaultPersona = () => {
    append({
      name: '',
      age: 30,
      gender: '男',
      occupation: '',
      personality: '',
      background: '',
      voice: 'alloy',
      interests: [],
    })
  }

  const resetToDefaults = () => {
    while (fields.length > 0) {
      remove(0)
    }
    DEFAULT_PERSONAS.forEach(p => append(p))
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-10 h-10 bg-gradient-to-br from-purple-500 to-pink-500 rounded-xl flex items-center justify-center">
            <User className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900">虚拟用户画像</h3>
            <p className="text-sm text-gray-500">创建2-6个虚拟消费者参与讨论</p>
          </div>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={resetToDefaults}
            className="btn-secondary text-sm"
          >
            使用示例
          </button>
          <button
            type="button"
            onClick={addDefaultPersona}
            disabled={fields.length >= 6}
            className="btn-primary text-sm flex items-center gap-1"
          >
            <Plus className="w-4 h-4" />
            添加用户
          </button>
        </div>
      </div>

      <div className="space-y-4 max-h-[600px] overflow-y-auto pr-2 scrollbar-hide">
        {fields.map((field, index) => (
          <div
            key={field.id}
            className="card relative group animate-in fade-in slide-in-from-bottom-2 duration-300"
          >
            <div className="flex items-center justify-between mb-4">
              <h4 className="font-medium text-gray-800">参与者 {index + 1}</h4>
              {fields.length > 2 && (
                <button
                  type="button"
                  onClick={() => remove(index)}
                  className="opacity-0 group-hover:opacity-100 transition-opacity p-1 hover:bg-red-50 rounded-lg text-red-500"
                >
                  <X className="w-4 h-4" />
                </button>
              )}
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  姓名 *
                </label>
                <input
                  {...control.register(`personas.${index}.name` as const, {
                    required: true,
                  })}
                  className="input-field"
                  placeholder="如：张小明"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  年龄 *
                </label>
                <input
                  type="number"
                  {...control.register(`personas.${index}.age` as const, {
                    required: true,
                    min: 18,
                    max: 80,
                  })}
                  className="input-field"
                  min={18}
                  max={80}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  性别 *
                </label>
                <select
                  {...control.register(`personas.${index}.gender` as const, {
                    required: true,
                  })}
                  className="input-field"
                >
                  <option value="男">男</option>
                  <option value="女">女</option>
                  <option value="其他">其他</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  语音音色 *
                </label>
                <select
                  {...control.register(`personas.${index}.voice` as const, {
                    required: true,
                  })}
                  className="input-field"
                >
                  {VOICE_OPTIONS.map(opt => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              </div>

              <div className="col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  职业 *
                </label>
                <input
                  {...control.register(`personas.${index}.occupation` as const, {
                    required: true,
                  })}
                  className="input-field"
                  placeholder="如：互联网产品经理"
                />
              </div>

              <div className="col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  性格特征 *
                </label>
                <input
                  {...control.register(`personas.${index}.personality` as const, {
                    required: true,
                  })}
                  className="input-field"
                  placeholder="如：理性分析型，善于提出问题"
                />
              </div>

              <div className="col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  背景描述 *
                </label>
                <textarea
                  {...control.register(`personas.${index}.background` as const, {
                    required: true,
                  })}
                  className="input-field resize-none"
                  rows={2}
                  placeholder="简要描述该用户的生活背景、消费习惯等"
                />
              </div>

              <div className="col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  兴趣爱好（用逗号分隔）
                </label>
                <input
                  {...control.register(`personas.${index}.interests` as const, {
                    setValueAs: (v: string) =>
                      v ? v.split(',').map((s: string) => s.trim()).filter(Boolean) : [],
                  })}
                  className="input-field"
                  placeholder="如：数码产品, 健身, 科技"
                />
              </div>
            </div>
          </div>
        ))}
      </div>

      {fields.length < 2 && (
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-amber-700 text-sm">
          ⚠️ 至少需要添加 2 个虚拟用户才能开始讨论
        </div>
      )}
    </div>
  )
}
