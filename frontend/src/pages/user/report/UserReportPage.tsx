import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getReport } from '@/api/user'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { AlertTriangle, CheckCircle2, Info, FileText, ChevronDown, ChevronUp } from 'lucide-react'
import { useState } from 'react'
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from '@/components/ui/accordion'

export default function UserReportPage() {
  const { docId } = useParams<{ docId: string }>()
  const [expandedEvidence, setExpandedEvidence] = useState<string | null>(null)

  const { data: report, isLoading, error } = useQuery({
    queryKey: ['report', docId],
    queryFn: () => getReport(docId!),
    enabled: !!docId,
  })

  if (isLoading) {
    return (
      <div className="max-w-6xl mx-auto space-y-6">
        <Skeleton className="h-12 w-64" />
        <Skeleton className="h-96 w-full" />
      </div>
    )
  }

  if (error || !report) {
    return (
      <div className="max-w-6xl mx-auto">
        <Card>
          <CardContent className="p-6">
            <div className="text-center text-destructive">
              <AlertTriangle className="h-12 w-12 mx-auto mb-4" />
              <p>加载报告失败</p>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  const riskLevelConfig = {
    high: { color: 'destructive', label: '高风险', icon: AlertTriangle },
    medium: { color: 'default', label: '中等风险', icon: Info },
    low: { color: 'secondary', label: '低风险', icon: CheckCircle2 },
  }

  const riskConfig = riskLevelConfig[report.overall_risk_level]

  // 按类型分组风险项
  const riskByType = report.risk_items.reduce((acc, item) => {
    const type = item.type || 'other'
    if (!acc[type]) acc[type] = []
    acc[type].push(item)
    return acc
  }, {} as Record<string, typeof report.risk_items>)

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* 报告头部 */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">审理报告</h1>
          <p className="text-muted-foreground mt-2">{report.doc_name}</p>
        </div>
        <Badge variant={riskConfig.color as any} className="text-lg px-4 py-2">
          <riskConfig.icon className="h-4 w-4 mr-2" />
          {riskConfig.label}
        </Badge>
      </div>

      {/* 总体统计 */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>总Chunks</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{report.total_chunks}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>风险项总数</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{report.total_risk_items}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>高风险</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-destructive">
              {report.summary.high_risk_count}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>中等风险</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{report.summary.medium_risk_count}</div>
          </CardContent>
        </Card>
      </div>

      {/* 风险项详情 */}
      <div className="space-y-4">
        <h2 className="text-2xl font-semibold">风险详情</h2>

        {Object.entries(riskByType).map(([type, items]) => (
          <Card key={type}>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <FileText className="h-5 w-5" />
                <span>{getTypeLabel(type)}</span>
                <Badge variant="outline">{items.length}</Badge>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {items.map((item, index) => (
                <div
                  key={index}
                  className="p-4 border rounded-lg space-y-2"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-2">
                        <Badge
                          variant={
                            item.risk_level === 'high'
                              ? 'destructive'
                              : item.risk_level === 'medium'
                              ? 'default'
                              : 'secondary'
                          }
                        >
                          {item.risk_level === 'high'
                            ? '高风险'
                            : item.risk_level === 'medium'
                            ? '中等风险'
                            : '低风险'}
                        </Badge>
                        <span className="text-sm text-muted-foreground">
                          {item.source}
                        </span>
                      </div>
                      <p className="font-medium">{item.description}</p>
                      {item.matched_text && (
                        <p className="text-sm text-muted-foreground mt-1">
                          匹配文本: <code className="bg-muted px-1 rounded">{item.matched_text}</code>
                        </p>
                      )}
                    </div>
                  </div>

                  {item.evidence && (
                    <div className="mt-2 p-3 bg-muted rounded-md">
                      <p className="text-sm font-medium mb-1">相关证据:</p>
                      <p className="text-sm text-muted-foreground">{item.evidence}</p>
                    </div>
                  )}

                  {item.suggestion && (
                    <div className="mt-2 p-3 bg-blue-50 border border-blue-200 rounded-md">
                      <p className="text-sm font-medium text-blue-900 mb-1">修改建议:</p>
                      <p className="text-sm text-blue-800">{item.suggestion}</p>
                    </div>
                  )}
                </div>
              ))}
            </CardContent>
          </Card>
        ))}

        {report.risk_items.length === 0 && (
          <Card>
            <CardContent className="p-6 text-center text-muted-foreground">
              <CheckCircle2 className="h-12 w-12 mx-auto mb-4 text-green-600" />
              <p>未发现风险项</p>
            </CardContent>
          </Card>
        )}
      </div>

      {/* 证据列表 */}
      {report.chunk_reports && report.chunk_reports.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>相关证据</CardTitle>
            <CardDescription>检索到的知识库相关内容</CardDescription>
          </CardHeader>
          <CardContent>
            <Accordion type="single" collapsible className="w-full">
              {report.chunk_reports.slice(0, 5).map((chunk: any, index: number) => (
                <AccordionItem key={index} value={`evidence-${index}`}>
                  <AccordionTrigger>
                    <div className="flex items-center space-x-2">
                      <FileText className="h-4 w-4" />
                      <span>证据 {index + 1}</span>
                      {chunk.evidence_cited && (
                        <Badge variant="outline" className="ml-2">已引用</Badge>
                      )}
                    </div>
                  </AccordionTrigger>
                  <AccordionContent>
                    <div className="space-y-2">
                      {chunk.evidence_cited?.map((evidence: any, idx: number) => (
                        <div key={idx} className="p-3 bg-muted rounded-md">
                          <p className="text-sm font-medium mb-1">
                            {evidence.pdf_name || '未知来源'}
                          </p>
                          <p className="text-sm text-muted-foreground">
                            {evidence.text}
                          </p>
                          {evidence.relevance_score && (
                            <p className="text-xs text-muted-foreground mt-1">
                              相关性: {(evidence.relevance_score * 100).toFixed(1)}%
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  </AccordionContent>
                </AccordionItem>
              ))}
            </Accordion>
          </CardContent>
        </Card>
      )}
    </div>
  )
}

function getTypeLabel(type: string): string {
  const labels: Record<string, string> = {
    sensitive_keyword: '敏感关键词',
    tech_risk: '技术风险',
    policy_violation: '政策违规',
    domain_rule: '领域规则',
  }
  return labels[type] || type
}

