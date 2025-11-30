import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import { uploadPDF, uploadQA, startReview } from '@/api/user'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { useToast } from '@/hooks/use-toast'
import { Upload, FileText, Loader2, Plus, X } from 'lucide-react'
import { Progress } from '@/components/ui/progress'

export default function UserUploadPage() {
  const navigate = useNavigate()
  const { toast } = useToast()
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [qaItems, setQaItems] = useState<Array<{ q: string; a: string }>>([
    { q: '', a: '' },
  ])
  const [qaTitle, setQaTitle] = useState('')

  // 上传PDF mutation
  const uploadPDFMutation = useMutation({
    mutationFn: async (file: File) => {
      setUploadProgress(0)
      // 模拟上传进度
      const progressInterval = setInterval(() => {
        setUploadProgress((prev) => {
          if (prev >= 90) {
            clearInterval(progressInterval)
            return 90
          }
          return prev + 10
        })
      }, 200)

      const result = await uploadPDF(file)
      setUploadProgress(100)
      clearInterval(progressInterval)
      return result
    },
    onSuccess: async (data) => {
      toast({
        title: '上传成功',
        description: '文档已上传，正在启动审理...',
      })
      // 自动开始审理
      try {
        const reviewResult = await startReview(data.doc_id)
        navigate(`/user/progress/${reviewResult.task_id}`)
      } catch (error) {
        toast({
          title: '启动审理失败',
          description: error instanceof Error ? error.message : '未知错误',
          variant: 'destructive',
        })
      }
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

  // 上传QA mutation
  const uploadQAMutation = useMutation({
    mutationFn: async (qaData: { title: string; questions: Array<{ q: string; a: string }> }) => {
      return uploadQA(qaData)
    },
    onSuccess: async (data) => {
      toast({
        title: '上传成功',
        description: 'QA模板已上传，正在启动审理...',
      })
      try {
        const reviewResult = await startReview(data.doc_id)
        navigate(`/user/progress/${reviewResult.task_id}`)
      } catch (error) {
        toast({
          title: '启动审理失败',
          description: error instanceof Error ? error.message : '未知错误',
          variant: 'destructive',
        })
      }
    },
    onError: (error) => {
      toast({
        title: '上传失败',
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

  const handlePDFUpload = () => {
    if (!selectedFile) {
      toast({
        title: '请选择文件',
        description: '请先选择一个PDF文件',
        variant: 'destructive',
      })
      return
    }
    uploadPDFMutation.mutate(selectedFile)
  }

  const handleQAUpload = () => {
    const validItems = qaItems.filter((item) => item.q.trim() && item.a.trim())
    if (validItems.length === 0) {
      toast({
        title: '请填写QA内容',
        description: '至少需要填写一个问题-答案对',
        variant: 'destructive',
      })
      return
    }
    uploadQAMutation.mutate({
      title: qaTitle || 'QA模板',
      questions: validItems,
    })
  }

  const addQAItem = () => {
    setQaItems([...qaItems, { q: '', a: '' }])
  }

  const removeQAItem = (index: number) => {
    setQaItems(qaItems.filter((_, i) => i !== index))
  }

  const updateQAItem = (index: number, field: 'q' | 'a', value: string) => {
    const updated = [...qaItems]
    updated[index][field] = value
    setQaItems(updated)
  }

  const isLoading = uploadPDFMutation.isPending || uploadQAMutation.isPending

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-3xl font-bold">上传文档</h1>
        <p className="text-muted-foreground mt-2">
          上传您的技术文档（PDF）或填写QA模板进行审理
        </p>
      </div>

      <Tabs defaultValue="pdf" className="w-full">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="pdf">上传PDF</TabsTrigger>
          <TabsTrigger value="qa">QA模板</TabsTrigger>
        </TabsList>

        <TabsContent value="pdf">
          <Card>
            <CardHeader>
              <CardTitle>上传PDF文档</CardTitle>
              <CardDescription>选择您的技术文档PDF文件</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="border-2 border-dashed rounded-lg p-8 text-center">
                <FileText className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
                <Label htmlFor="file-upload" className="cursor-pointer">
                  <Input
                    id="file-upload"
                    type="file"
                    accept=".pdf"
                    onChange={handleFileSelect}
                    className="hidden"
                    disabled={isLoading}
                  />
                  <Button variant="outline" asChild disabled={isLoading}>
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
                onClick={handlePDFUpload}
                disabled={!selectedFile || isLoading}
                className="w-full"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    上传中...
                  </>
                ) : (
                  <>
                    <Upload className="mr-2 h-4 w-4" />
                    上传并开始审理
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="qa">
          <Card>
            <CardHeader>
              <CardTitle>填写QA模板</CardTitle>
              <CardDescription>以问答形式提交您的文档内容</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="qa-title">标题</Label>
                <Input
                  id="qa-title"
                  placeholder="QA模板标题"
                  value={qaTitle}
                  onChange={(e) => setQaTitle(e.target.value)}
                  disabled={isLoading}
                />
              </div>

              <div className="space-y-4">
                <Label>问题与答案</Label>
                {qaItems.map((item, index) => (
                  <Card key={index} className="p-4">
                    <div className="flex justify-between items-center mb-2">
                      <span className="text-sm font-medium">问题 {index + 1}</span>
                      {qaItems.length > 1 && (
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => removeQAItem(index)}
                          disabled={isLoading}
                        >
                          <X className="h-4 w-4" />
                        </Button>
                      )}
                    </div>
                    <div className="space-y-2">
                      <Textarea
                        placeholder="请输入问题"
                        value={item.q}
                        onChange={(e) => updateQAItem(index, 'q', e.target.value)}
                        disabled={isLoading}
                      />
                      <Textarea
                        placeholder="请输入答案"
                        value={item.a}
                        onChange={(e) => updateQAItem(index, 'a', e.target.value)}
                        disabled={isLoading}
                      />
                    </div>
                  </Card>
                ))}
              </div>

              <Button
                variant="outline"
                onClick={addQAItem}
                disabled={isLoading}
                className="w-full"
              >
                <Plus className="mr-2 h-4 w-4" />
                添加问题
              </Button>

              <Button
                onClick={handleQAUpload}
                disabled={isLoading}
                className="w-full"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    提交中...
                  </>
                ) : (
                  <>
                    <Upload className="mr-2 h-4 w-4" />
                    提交并开始审理
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}

