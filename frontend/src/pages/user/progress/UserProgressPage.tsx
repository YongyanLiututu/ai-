import { useEffect, useState, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { CheckCircle2, Loader2, FileText, AlertCircle } from 'lucide-react'

interface TaskProgress {
  task_id: string
  stage: string
  progress: number
  status: string
  message: string
}

const STAGES = [
  { key: 'parsing', label: '文档解析', icon: FileText },
  { key: 'retrieval', label: '知识检索', icon: FileText },
  { key: 'agent_analysis', label: 'Agent分析', icon: FileText },
  { key: 'fusion', label: '决策融合', icon: FileText },
  { key: 'report_generated', label: '生成报告', icon: FileText },
  { key: 'completed', label: '完成', icon: CheckCircle2 },
]

export default function UserProgressPage() {
  const { taskId } = useParams<{ taskId: string }>()
  const navigate = useNavigate()
  const [progress, setProgress] = useState<TaskProgress | null>(null)
  const [logs, setLogs] = useState<string[]>([])
  const eventSourceRef = useRef<EventSource | null>(null)

  useEffect(() => {
    if (!taskId) return

    // 创建SSE连接（使用fetch API以支持自定义headers）
    const token = localStorage.getItem('token')
    const url = `/api/user/tasks/${taskId}/stream`
    
    // 使用fetch API创建SSE连接（因为EventSource不支持自定义headers）
    // 注意：这里需要后端支持通过query参数或cookie传递token
    // 或者使用EventSource polyfill支持headers
    const eventSource = new EventSource(
      `${url}${token ? `?token=${token}` : ''}`
    )

    eventSourceRef.current = eventSource

    eventSource.onmessage = (event) => {
      try {
        const data: TaskProgress = JSON.parse(event.data)
        setProgress(data)
        
        // 添加日志
        setLogs((prev) => [
          ...prev,
          `[${new Date().toLocaleTimeString()}] ${data.message || data.stage}`,
        ])

        // 如果完成或失败，关闭连接
        if (data.status === 'completed') {
          eventSource.close()
          // 获取doc_id并跳转到报告页
          setTimeout(() => {
            // 这里需要从任务中获取doc_id，暂时使用taskId
            // 实际应该从API获取任务详情
            navigate(`/user/report/${data.task_id}`)
          }, 2000)
        } else if (data.status === 'failed') {
          eventSource.close()
        }
      } catch (error) {
        console.error('Failed to parse SSE message:', error)
      }
    }

    eventSource.onerror = (error) => {
      console.error('SSE error:', error)
      eventSource.close()
    }

    return () => {
      eventSource.close()
    }
  }, [taskId, navigate])

  const currentStageIndex = progress
    ? STAGES.findIndex((s) => s.key === progress.stage)
    : -1

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-3xl font-bold">审理进度</h1>
        <p className="text-muted-foreground mt-2">实时查看文档审理进度</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>审理阶段</CardTitle>
          <CardDescription>任务ID: {taskId}</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* 进度条 */}
          {progress && (
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>{progress.message || '处理中...'}</span>
                <span>{progress.progress}%</span>
              </div>
              <Progress value={progress.progress} />
            </div>
          )}

          {/* 阶段步骤 */}
          <div className="space-y-4">
            {STAGES.map((stage, index) => {
              const Icon = stage.icon
              const isCompleted = index < currentStageIndex
              const isCurrent = index === currentStageIndex
              const isPending = index > currentStageIndex

              return (
                <div
                  key={stage.key}
                  className={`flex items-center space-x-4 p-4 rounded-lg border ${
                    isCurrent
                      ? 'border-primary bg-primary/5'
                      : isCompleted
                      ? 'border-green-200 bg-green-50'
                      : 'border-muted bg-muted/50'
                  }`}
                >
                  <div
                    className={`flex-shrink-0 ${
                      isCurrent ? 'text-primary' : isCompleted ? 'text-green-600' : 'text-muted-foreground'
                    }`}
                  >
                    {isCurrent ? (
                      <Loader2 className="h-6 w-6 animate-spin" />
                    ) : isCompleted ? (
                      <CheckCircle2 className="h-6 w-6" />
                    ) : (
                      <Icon className="h-6 w-6" />
                    )}
                  </div>
                  <div className="flex-1">
                    <div className="font-medium">{stage.label}</div>
                    {isCurrent && progress && (
                      <div className="text-sm text-muted-foreground mt-1">
                        {progress.message}
                      </div>
                    )}
                  </div>
                  {isCurrent && (
                    <Badge variant="default">进行中</Badge>
                  )}
                  {isCompleted && (
                    <Badge variant="outline" className="bg-green-100 text-green-800">
                      已完成
                    </Badge>
                  )}
                </div>
              )
            })}
          </div>

          {/* 状态提示 */}
          {progress?.status === 'failed' && (
            <div className="flex items-center space-x-2 p-4 bg-destructive/10 border border-destructive rounded-lg">
              <AlertCircle className="h-5 w-5 text-destructive" />
              <span className="text-destructive">审理失败，请重试</span>
            </div>
          )}

          {progress?.status === 'completed' && (
            <div className="flex items-center space-x-2 p-4 bg-green-50 border border-green-200 rounded-lg">
              <CheckCircle2 className="h-5 w-5 text-green-600" />
              <span className="text-green-800">审理完成，正在跳转到报告页...</span>
            </div>
          )}
        </CardContent>
      </Card>

      {/* 日志窗口 */}
      <Card>
        <CardHeader>
          <CardTitle>实时日志</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="bg-black text-green-400 p-4 rounded-lg font-mono text-sm h-64 overflow-y-auto">
            {logs.length === 0 ? (
              <div className="text-muted-foreground">等待日志...</div>
            ) : (
              logs.map((log, index) => (
                <div key={index} className="mb-1">
                  {log}
                </div>
              ))
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

