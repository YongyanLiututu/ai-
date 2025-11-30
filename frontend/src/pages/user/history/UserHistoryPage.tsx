import { useQuery } from '@tanstack/react-query'
import { getHistory } from '@/api/user'
import { useNavigate } from 'react-router-dom'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { formatDate } from '@/lib/utils'
import { FileText, Eye, AlertTriangle, Info, CheckCircle2 } from 'lucide-react'

export default function UserHistoryPage() {
  const navigate = useNavigate()
  const { data, isLoading, error } = useQuery({
    queryKey: ['history'],
    queryFn: getHistory,
  })

  if (isLoading) {
    return (
      <div className="max-w-6xl mx-auto space-y-6">
        <Skeleton className="h-12 w-64" />
        <Skeleton className="h-96 w-full" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="max-w-6xl mx-auto">
        <Card>
          <CardContent className="p-6">
            <div className="text-center text-destructive">
              <p>加载历史记录失败</p>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  const getRiskLevelIcon = (level: string) => {
    switch (level) {
      case 'high':
        return <AlertTriangle className="h-4 w-4" />
      case 'medium':
        return <Info className="h-4 w-4" />
      case 'low':
        return <CheckCircle2 className="h-4 w-4" />
      default:
        return null
    }
  }

  const getRiskLevelBadge = (level: string) => {
    switch (level) {
      case 'high':
        return <Badge variant="destructive">高风险</Badge>
      case 'medium':
        return <Badge variant="default">中等风险</Badge>
      case 'low':
        return <Badge variant="secondary">低风险</Badge>
      default:
        return <Badge variant="outline">未知</Badge>
    }
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div>
        <h1 className="text-3xl font-bold">历史记录</h1>
        <p className="text-muted-foreground mt-2">查看您的所有审理记录</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>审理记录</CardTitle>
          <CardDescription>共 {data.total} 条记录</CardDescription>
        </CardHeader>
        <CardContent>
          {data.reports.length === 0 ? (
            <div className="text-center py-12 text-muted-foreground">
              <FileText className="h-12 w-12 mx-auto mb-4 opacity-50" />
              <p>暂无审理记录</p>
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>文档名称</TableHead>
                  <TableHead>文档类型</TableHead>
                  <TableHead>风险等级</TableHead>
                  <TableHead>风险项数</TableHead>
                  <TableHead>审理时间</TableHead>
                  <TableHead>操作</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.reports.map((report) => (
                  <TableRow key={report.report_id}>
                    <TableCell className="font-medium">{report.doc_name}</TableCell>
                    <TableCell>
                      <Badge variant="outline">{report.doc_type}</Badge>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center space-x-2">
                        {getRiskLevelIcon(report.overall_risk_level)}
                        {getRiskLevelBadge(report.overall_risk_level)}
                      </div>
                    </TableCell>
                    <TableCell>
                      <div className="space-y-1">
                        <div className="text-sm">
                          总计: <span className="font-medium">{report.total_risk_items}</span>
                        </div>
                        <div className="text-xs text-muted-foreground">
                          高: {report.summary.high_risk_count} | 中: {report.summary.medium_risk_count} | 低: {report.summary.low_risk_count}
                        </div>
                      </div>
                    </TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {formatDate(report.generated_at)}
                    </TableCell>
                    <TableCell>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => navigate(`/user/report/${report.doc_id}`)}
                      >
                        <Eye className="h-4 w-4 mr-2" />
                        查看报告
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  )
}

