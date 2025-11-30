import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getRules, updateRules } from '@/api/admin'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Badge } from '@/components/ui/badge'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog'
import { useToast } from '@/hooks/use-toast'
import { Settings, Plus, Edit, Trash2, Save, Loader2 } from 'lucide-react'
import { Skeleton } from '@/components/ui/skeleton'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

export default function AdminRulesPage() {
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const [editingKeyword, setEditingKeyword] = useState<{ pattern: string; severity: string } | null>(null)
  const [editingRegex, setEditingRegex] = useState<{ pattern: string; description: string; severity: string } | null>(null)
  const [isKeywordDialogOpen, setIsKeywordDialogOpen] = useState(false)
  const [isRegexDialogOpen, setIsRegexDialogOpen] = useState(false)

  const { data: rules, isLoading } = useQuery({
    queryKey: ['rules'],
    queryFn: getRules,
  })

  const updateMutation = useMutation({
    mutationFn: updateRules,
    onSuccess: () => {
      toast({
        title: '更新成功',
        description: '规则配置已保存',
      })
      queryClient.invalidateQueries({ queryKey: ['rules'] })
      setIsKeywordDialogOpen(false)
      setIsRegexDialogOpen(false)
      setEditingKeyword(null)
      setEditingRegex(null)
    },
    onError: (error) => {
      toast({
        title: '更新失败',
        description: error instanceof Error ? error.message : '未知错误',
        variant: 'destructive',
      })
    },
  })

  const handleAddKeyword = () => {
    setEditingKeyword({ pattern: '', severity: 'medium' })
    setIsKeywordDialogOpen(true)
  }

  const handleEditKeyword = (keyword: { pattern: string; severity: string }) => {
    setEditingKeyword(keyword)
    setIsKeywordDialogOpen(true)
  }

  const handleDeleteKeyword = (pattern: string) => {
    if (!rules) return
    const updated = {
      ...rules,
      sensitive_keywords: rules.sensitive_keywords.filter((k) => k.pattern !== pattern),
    }
    updateMutation.mutate(updated)
  }

  const handleSaveKeyword = () => {
    if (!rules || !editingKeyword || !editingKeyword.pattern.trim()) {
      toast({
        title: '输入错误',
        description: '请填写关键词',
        variant: 'destructive',
      })
      return
    }

    const existingIndex = rules.sensitive_keywords.findIndex(
      (k) => k.pattern === editingKeyword.pattern
    )

    const updated = {
      ...rules,
      sensitive_keywords: existingIndex >= 0
        ? rules.sensitive_keywords.map((k, i) =>
            i === existingIndex ? editingKeyword : k
          )
        : [...rules.sensitive_keywords, editingKeyword],
    }

    updateMutation.mutate(updated)
  }

  const handleAddRegex = () => {
    setEditingRegex({ pattern: '', description: '', severity: 'medium' })
    setIsRegexDialogOpen(true)
  }

  const handleEditRegex = (regex: { pattern: string; description: string; severity: string }) => {
    setEditingRegex(regex)
    setIsRegexDialogOpen(true)
  }

  const handleDeleteRegex = (pattern: string) => {
    if (!rules) return
    const updated = {
      ...rules,
      regex_patterns: rules.regex_patterns.filter((r) => r.pattern !== pattern),
    }
    updateMutation.mutate(updated)
  }

  const handleSaveRegex = () => {
    if (!rules || !editingRegex || !editingRegex.pattern.trim()) {
      toast({
        title: '输入错误',
        description: '请填写正则表达式',
        variant: 'destructive',
      })
      return
    }

    const existingIndex = rules.regex_patterns.findIndex(
      (r) => r.pattern === editingRegex.pattern
    )

    const updated = {
      ...rules,
      regex_patterns: existingIndex >= 0
        ? rules.regex_patterns.map((r, i) =>
            i === existingIndex ? editingRegex : r
          )
        : [...rules.regex_patterns, editingRegex],
    }

    updateMutation.mutate(updated)
  }

  if (isLoading) {
    return (
      <div className="max-w-6xl mx-auto space-y-6">
        <Skeleton className="h-12 w-64" />
        <Skeleton className="h-96 w-full" />
      </div>
    )
  }

  if (!rules) {
    return (
      <div className="max-w-6xl mx-auto">
        <Card>
          <CardContent className="p-6">
            <div className="text-center text-destructive">
              <p>加载规则失败</p>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div>
        <h1 className="text-3xl font-bold">规则管理</h1>
        <p className="text-muted-foreground mt-2">管理敏感词、正则表达式等规则</p>
      </div>

      {/* 敏感关键词 */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>敏感关键词</CardTitle>
              <CardDescription>配置需要检测的敏感关键词</CardDescription>
            </div>
            <Dialog open={isKeywordDialogOpen} onOpenChange={setIsKeywordDialogOpen}>
              <DialogTrigger asChild>
                <Button onClick={handleAddKeyword}>
                  <Plus className="mr-2 h-4 w-4" />
                  添加关键词
                </Button>
              </DialogTrigger>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>
                    {editingKeyword && rules.sensitive_keywords.some((k) => k.pattern === editingKeyword.pattern)
                      ? '编辑关键词'
                      : '添加关键词'}
                  </DialogTitle>
                  <DialogDescription>配置敏感关键词及其严重程度</DialogDescription>
                </DialogHeader>
                <div className="space-y-4 py-4">
                  <div className="space-y-2">
                    <Label>关键词</Label>
                    <Input
                      value={editingKeyword?.pattern || ''}
                      onChange={(e) =>
                        setEditingKeyword({
                          ...editingKeyword!,
                          pattern: e.target.value,
                        })
                      }
                      placeholder="输入关键词"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>严重程度</Label>
                    <Select
                      value={editingKeyword?.severity || 'medium'}
                      onValueChange={(value) =>
                        setEditingKeyword({
                          ...editingKeyword!,
                          severity: value,
                        })
                      }
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="high">高风险</SelectItem>
                        <SelectItem value="medium">中等风险</SelectItem>
                        <SelectItem value="low">低风险</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <DialogFooter>
                  <Button
                    variant="outline"
                    onClick={() => setIsKeywordDialogOpen(false)}
                  >
                    取消
                  </Button>
                  <Button
                    onClick={handleSaveKeyword}
                    disabled={updateMutation.isPending}
                  >
                    {updateMutation.isPending ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        保存中...
                      </>
                    ) : (
                      <>
                        <Save className="mr-2 h-4 w-4" />
                        保存
                      </>
                    )}
                  </Button>
                </DialogFooter>
              </DialogContent>
            </Dialog>
          </div>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>关键词</TableHead>
                <TableHead>严重程度</TableHead>
                <TableHead>操作</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {rules.sensitive_keywords.map((keyword, index) => (
                <TableRow key={index}>
                  <TableCell className="font-medium">{keyword.pattern}</TableCell>
                  <TableCell>
                    <Badge
                      variant={
                        keyword.severity === 'high'
                          ? 'destructive'
                          : keyword.severity === 'medium'
                          ? 'default'
                          : 'secondary'
                      }
                    >
                      {keyword.severity === 'high'
                        ? '高风险'
                        : keyword.severity === 'medium'
                        ? '中等风险'
                        : '低风险'}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center space-x-2">
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => handleEditKeyword(keyword)}
                      >
                        <Edit className="h-4 w-4" />
                      </Button>
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => handleDeleteKeyword(keyword.pattern)}
                      >
                        <Trash2 className="h-4 w-4 text-destructive" />
                      </Button>
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* 正则表达式 */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>正则表达式</CardTitle>
              <CardDescription>配置需要检测的正则表达式模式</CardDescription>
            </div>
            <Dialog open={isRegexDialogOpen} onOpenChange={setIsRegexDialogOpen}>
              <DialogTrigger asChild>
                <Button onClick={handleAddRegex}>
                  <Plus className="mr-2 h-4 w-4" />
                  添加正则
                </Button>
              </DialogTrigger>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>
                    {editingRegex && rules.regex_patterns.some((r) => r.pattern === editingRegex.pattern)
                      ? '编辑正则表达式'
                      : '添加正则表达式'}
                  </DialogTitle>
                  <DialogDescription>配置正则表达式模式及其严重程度</DialogDescription>
                </DialogHeader>
                <div className="space-y-4 py-4">
                  <div className="space-y-2">
                    <Label>正则表达式</Label>
                    <Input
                      value={editingRegex?.pattern || ''}
                      onChange={(e) =>
                        setEditingRegex({
                          ...editingRegex!,
                          pattern: e.target.value,
                        })
                      }
                      placeholder="输入正则表达式"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>描述</Label>
                    <Input
                      value={editingRegex?.description || ''}
                      onChange={(e) =>
                        setEditingRegex({
                          ...editingRegex!,
                          description: e.target.value,
                        })
                      }
                      placeholder="输入描述"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>严重程度</Label>
                    <Select
                      value={editingRegex?.severity || 'medium'}
                      onValueChange={(value) =>
                        setEditingRegex({
                          ...editingRegex!,
                          severity: value,
                        })
                      }
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="high">高风险</SelectItem>
                        <SelectItem value="medium">中等风险</SelectItem>
                        <SelectItem value="low">低风险</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <DialogFooter>
                  <Button
                    variant="outline"
                    onClick={() => setIsRegexDialogOpen(false)}
                  >
                    取消
                  </Button>
                  <Button
                    onClick={handleSaveRegex}
                    disabled={updateMutation.isPending}
                  >
                    {updateMutation.isPending ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        保存中...
                      </>
                    ) : (
                      <>
                        <Save className="mr-2 h-4 w-4" />
                        保存
                      </>
                    )}
                  </Button>
                </DialogFooter>
              </DialogContent>
            </Dialog>
          </div>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>正则表达式</TableHead>
                <TableHead>描述</TableHead>
                <TableHead>严重程度</TableHead>
                <TableHead>操作</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {rules.regex_patterns.map((regex, index) => (
                <TableRow key={index}>
                  <TableCell className="font-mono text-sm">{regex.pattern}</TableCell>
                  <TableCell>{regex.description}</TableCell>
                  <TableCell>
                    <Badge
                      variant={
                        regex.severity === 'high'
                          ? 'destructive'
                          : regex.severity === 'medium'
                          ? 'default'
                          : 'secondary'
                      }
                    >
                      {regex.severity === 'high'
                        ? '高风险'
                        : regex.severity === 'medium'
                        ? '中等风险'
                        : '低风险'}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center space-x-2">
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => handleEditRegex(regex)}
                      >
                        <Edit className="h-4 w-4" />
                      </Button>
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => handleDeleteRegex(regex.pattern)}
                      >
                        <Trash2 className="h-4 w-4 text-destructive" />
                      </Button>
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  )
}

