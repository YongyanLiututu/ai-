import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { uploadKBPDF, buildKnowledgeBase, getKBList } from '@/api/admin'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Badge } from '@/components/ui/badge'
import { useToast } from '@/hooks/use-toast'
import { Upload, Database, Loader2, RefreshCw, FileText } from 'lucide-react'
import { Skeleton } from '@/components/ui/skeleton'
import { formatDate } from '@/lib/utils'
import { Progress } from '@/components/ui/progress'

export default function AdminKBPage() {
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [uploadProgress, setUploadProgress] = useState(0)

  const { data: kbList, isLoading } = useQuery({
    queryKey: ['kb-list'],
    queryFn: getKBList,
  })

  const uploadMutation = useMutation({
    mutationFn: async (file: File) => {
      setUploadProgress(0)
      const progressInterval = setInterval(() => {
        setUploadProgress((prev) => {
          if (prev >= 90) {
            clearInterval(progressInterval)
            return 90
          }
          return prev + 10
        })
      }, 200)

      const result = await uploadKBPDF(file)
      setUploadProgress(100)
      clearInterval(progressInterval)
      return result
    },
    onSuccess: () => {
      toast({
        title: '上传成功',
        description: 'PDF已上传到知识库',
      })
      setSelectedFile(null)
      setUploadProgress(0)
      queryClient.invalidateQueries({ queryKey: ['kb-list'] })
    },
    onError: (error) => {
      toast({
        title: '上传失败',
        description: error instanceof Error ? error.message : '未知错误',
        variant: 'destructive',
      })
      setUploadProgress(0)
    },
  })

  const buildMutation = useMutation({
    mutationFn: buildKnowledgeBase,
    onSuccess: (data) => {
      toast({
        title: '构建成功',
        description: `已构建 ${data.total_chunks} 个chunks，来自 ${data.total_pdfs} 个PDF`,
      })
      queryClient.invalidateQueries({ queryKey: ['kb-list'] })
    },
    onError: (error) => {
      toast({
        title: '构建失败',
        description: error instanceof Error ? error.message : '未知错误',
        variant: 'destructive',
      })
    },
  })

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      if (file.type !== 'application/pdf') {
        toast({
          title: '文件格式错误',
          description: '请上传PDF文件',
          variant: 'destructive',
        })
        return
      }
      setSelectedFile(file)
    }
  }

  const handleUpload = () => {
    if (!selectedFile) {
      toast({
        title: '请选择文件',
        description: '请先选择一个PDF文件',
        variant: 'destructive',
      })
      return
    }
    uploadMutation.mutate(selectedFile)
  }

  const handleBuild = () => {
    if (!kbList || kbList.total === 0) {
      toast({
        title: '无法构建',
        description: '知识库中没有PDF文件',
        variant: 'destructive',
      })
      return
    }
    buildMutation.mutate()
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div>
        <h1 className="text-3xl font-bold">知识库管理</h1>
        <p className="text-muted-foreground mt-2">上传政策PDF并构建知识库索引</p>
      </div>

      {/* 上传区域 */}
      <Card>
        <CardHeader>
          <CardTitle>上传PDF</CardTitle>
          <CardDescription>上传风险操作手册、政策文档等PDF文件</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="border-2 border-dashed rounded-lg p-8 text-center">
            <Database className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
            <Label htmlFor="kb-file-upload" className="cursor-pointer">
              <Input
                id="kb-file-upload"
                type="file"
                accept=".pdf"
                onChange={handleFileSelect}
                className="hidden"
                disabled={uploadMutation.isPending}
              />
              <Button variant="outline" asChild disabled={uploadMutation.isPending}>
                <span>选择PDF文件</span>
              </Button>
            </Label>
            {selectedFile && (
              <p className="mt-4 text-sm text-muted-foreground">
                已选择: {selectedFile.name}
              </p>
            )}
          </div>

          {uploadProgress > 0 && (
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>上传进度</span>
                <span>{uploadProgress}%</span>
              </div>
              <Progress value={uploadProgress} />
            </div>
          )}

          <Button
            onClick={handleUpload}
            disabled={!selectedFile || uploadMutation.isPending}
            className="w-full"
          >
            {uploadMutation.isPending ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                上传中...
              </>
            ) : (
              <>
                <Upload className="mr-2 h-4 w-4" />
                上传PDF
              </>
            )}
          </Button>
        </CardContent>
      </Card>

      {/* PDF列表 */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>知识库PDF列表</CardTitle>
              <CardDescription>
                共 {kbList?.total || 0} 个PDF文件
              </CardDescription>
            </div>
            <Button
              onClick={handleBuild}
              disabled={buildMutation.isPending || !kbList || kbList.total === 0}
            >
              {buildMutation.isPending ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  构建中...
                </>
              ) : (
                <>
                  <RefreshCw className="mr-2 h-4 w-4" />
                  重建知识库
                </>
              )}
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="space-y-4">
              <Skeleton className="h-12 w-full" />
              <Skeleton className="h-12 w-full" />
              <Skeleton className="h-12 w-full" />
            </div>
          ) : !kbList || kbList.pdfs.length === 0 ? (
            <div className="text-center py-12 text-muted-foreground">
              <FileText className="h-12 w-12 mx-auto mb-4 opacity-50" />
              <p>暂无PDF文件，请先上传</p>
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>PDF名称</TableHead>
                  <TableHead>Chunk数量</TableHead>
                  <TableHead>上传时间</TableHead>
                  <TableHead>状态</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {kbList.pdfs.map((pdf) => (
                  <TableRow key={pdf.pdf_id}>
                    <TableCell className="font-medium">{pdf.pdf_name}</TableCell>
                    <TableCell>
                      <Badge variant="outline">{pdf.chunk_count} chunks</Badge>
                    </TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {formatDate(pdf.uploaded_at)}
                    </TableCell>
                    <TableCell>
                      <Badge
                        variant={pdf.chunk_count > 0 ? 'default' : 'secondary'}
                      >
                        {pdf.chunk_count > 0 ? '已索引' : '未索引'}
                      </Badge>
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

