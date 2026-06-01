import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import {
  CheckCircle2,
  XCircle,
  Download,
  FileText,
  Volume2,
  Mail,
  Copy,
  ChevronDown,
  ChevronUp,
  Sparkles,
  Target,
  AlertTriangle,
  Lightbulb,
  Users,
  ListChecks
} from 'lucide-react'
import type { FullPipelineResponse } from '@/types'
import { focusGroupApi } from '@/services/api'

interface ResultDisplayProps {
  result: FullPipelineResponse
}

export function ResultDisplay({ result }: ResultDisplayProps) {
  const [expandedSections, setExpandedSections] = useState<Record<string, boolean>>({
    summary: true,
    insights: true,
    transcript: false,
  })
  const [copied, setCopied] = useState(false)

  const toggleSection = (section: string) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section],
    }))
  }

  const handleDownloadReport = async () => {
    try {
      const blob = await focusGroupApi.getReport(result.session_id)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `focus_group_report_${result.session_id.slice(0, 8)}.md`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('下载报告失败:', error)
    }
  }

  const handleDownloadAudio = async () => {
    try {
      const blob = await focusGroupApi.getAudio(result.session_id)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `discussion_${result.session_id.slice(0, 8)}.wav`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('下载音频失败:', error)
    }
  }

  const copyToClipboard = async () => {
    if (result.report?.markdown_content) {
      await navigator.clipboard.writeText(result.report.markdown_content)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    }
  }

  if (result.status === 'failed') {
    return (
      <div className="card bg-red-50 border-red-200">
        <div className="flex items-center gap-3">
          <XCircle className="w-8 h-8 text-red-500" />
          <div>
            <h3 className="text-lg font-semibold text-red-800">处理失败</h3>
            <p className="text-red-600">{result.error}</p>
          </div>
        </div>
      </div>
    )
  }

  if (!result.report) {
    return null
  }

  const report = result.report

  return (
    <div className="space-y-6">
      <div className="bg-gradient-to-r from-green-500 to-emerald-600 rounded-2xl p-6 text-white">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <CheckCircle2 className="w-10 h-10" />
            <div>
              <h2 className="text-2xl font-bold">处理完成！</h2>
              <p className="text-green-100 mt-1">
                会话ID: {result.session_id.slice(0, 8)}...
              </p>
            </div>
          </div>
          <div className="flex gap-2">
            <button
              onClick={handleDownloadReport}
              className="flex items-center gap-2 px-4 py-2 bg-white/20 hover:bg-white/30 rounded-lg transition-colors"
            >
              <Download className="w-4 h-4" />
              下载报告
            </button>
            <button
              onClick={handleDownloadAudio}
              className="flex items-center gap-2 px-4 py-2 bg-white/20 hover:bg-white/30 rounded-lg transition-colors"
            >
              <Volume2 className="w-4 h-4" />
              下载音频
            </button>
          </div>
        </div>
      </div>

      {result.email_status && (
        <div className={`card flex items-center justify-between ${
          result.email_status.sent ? 'bg-blue-50 border-blue-200' : 'bg-amber-50 border-amber-200'
        }`}>
          <div className="flex items-center gap-3">
            <Mail className={`w-6 h-6 ${result.email_status.sent ? 'text-blue-500' : 'text-amber-500'}`} />
            <div>
              <p className="font-medium text-gray-800">
                {result.email_status.sent ? '邮件已发送' : '邮件发送失败'}
              </p>
              <p className="text-sm text-gray-600">
                收件人: {result.email_status.recipients.join(', ')}
              </p>
              {result.email_status.error && (
                <p className="text-sm text-red-500">{result.email_status.error}</p>
              )}
            </div>
          </div>
          {result.email_status.sent && <CheckCircle2 className="w-6 h-6 text-green-500" />}
        </div>
      )}

      <div className="card">
        <div
          className="flex items-center justify-between cursor-pointer"
          onClick={() => toggleSection('summary')}
        >
          <div className="flex items-center gap-2">
            <FileText className="w-5 h-5 text-purple-500" />
            <h3 className="text-lg font-semibold">执行摘要</h3>
          </div>
          {expandedSections.summary ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
        </div>
        {expandedSections.summary && (
          <div className="mt-4 p-4 bg-purple-50 rounded-xl">
            <p className="text-gray-700 leading-relaxed">{report.executive_summary}</p>
          </div>
        )}
      </div>

      <div className="card">
        <div
          className="flex items-center justify-between cursor-pointer"
          onClick={() => toggleSection('insights')}
        >
          <div className="flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-amber-500" />
            <h3 className="text-lg font-semibold">核心洞察</h3>
          </div>
          {expandedSections.insights ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
        </div>
        {expandedSections.insights && (
          <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 bg-blue-50 rounded-xl">
              <div className="flex items-center gap-2 mb-3">
                <Target className="w-5 h-5 text-blue-500" />
                <h4 className="font-semibold text-gray-800">关键洞察</h4>
              </div>
              <ul className="space-y-2">
                {report.key_insights.map((insight, idx) => (
                  <li key={idx} className="text-sm text-gray-600 flex gap-2">
                    <span className="text-blue-500 mt-1">•</span>
                    <span>{insight}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="p-4 bg-red-50 rounded-xl">
              <div className="flex items-center gap-2 mb-3">
                <AlertTriangle className="w-5 h-5 text-red-500" />
                <h4 className="font-semibold text-gray-800">消费者痛点</h4>
              </div>
              <ul className="space-y-2">
                {report.pain_points.map((point, idx) => (
                  <li key={idx} className="text-sm text-gray-600 flex gap-2">
                    <span className="text-red-500 mt-1">•</span>
                    <span>{point}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="p-4 bg-green-50 rounded-xl">
              <div className="flex items-center gap-2 mb-3">
                <Lightbulb className="w-5 h-5 text-green-500" />
                <h4 className="font-semibold text-gray-800">市场机会</h4>
              </div>
              <ul className="space-y-2">
                {report.opportunities.map((opp, idx) => (
                  <li key={idx} className="text-sm text-gray-600 flex gap-2">
                    <span className="text-green-500 mt-1">•</span>
                    <span>{opp}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="p-4 bg-amber-50 rounded-xl">
              <div className="flex items-center gap-2 mb-3">
                <ListChecks className="w-5 h-5 text-amber-500" />
                <h4 className="font-semibold text-gray-800">行动建议</h4>
              </div>
              <ol className="space-y-2">
                {report.recommendations.map((rec, idx) => (
                  <li key={idx} className="text-sm text-gray-600 flex gap-2">
                    <span className="text-amber-500 font-medium">{idx + 1}.</span>
                    <span>{rec}</span>
                  </li>
                ))}
              </ol>
            </div>
          </div>
        )}
      </div>

      <div className="card">
        <div
          className="flex items-center justify-between cursor-pointer"
          onClick={() => toggleSection('transcript')}
        >
          <div className="flex items-center gap-2">
            <Users className="w-5 h-5 text-cyan-500" />
            <h3 className="text-lg font-semibold">参与者反馈分析</h3>
          </div>
          {expandedSections.transcript ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
        </div>
        {expandedSections.transcript && (
          <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
            {Object.entries(report.participant_feedback).map(([name, feedback]) => (
              <div key={name} className="p-4 bg-gray-50 rounded-xl">
                <h4 className="font-semibold text-gray-800 mb-2">{name}</h4>
                <p className="text-sm text-gray-600">{feedback}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold">完整Markdown报告</h3>
          <button
            onClick={copyToClipboard}
            className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700"
          >
            <Copy className="w-4 h-4" />
            {copied ? '已复制' : '复制'}
          </button>
        </div>
        <div className="prose prose-sm max-w-none max-h-[500px] overflow-y-auto p-4 bg-gray-50 rounded-xl">
          <ReactMarkdown>{report.markdown_content}</ReactMarkdown>
        </div>
      </div>
    </div>
  )
}
