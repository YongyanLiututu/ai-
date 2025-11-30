/**
 * 管理员相关API
 */
import { postFormData, post, get } from './client'

export interface KBPDF {
  pdf_id: string
  pdf_name: string
  chunk_count: number
  uploaded_at: string
}

export interface UploadKBResponse {
  pdf_id: string
  pdf_name: string
  file_path: string
  uploaded_at: string
}

export interface BuildKBResponse {
  status: string
  total_pdfs: number
  total_chunks: number
  built_at: string
}

export interface Rules {
  sensitive_keywords: Array<{ pattern: string; severity: string }>
  regex_patterns: Array<{ pattern: string; description: string; severity: string }>
  domain_rules: Record<string, string[]>
}

// 上传知识库PDF
export async function uploadKBPDF(file: File): Promise<UploadKBResponse> {
  const formData = new FormData()
  formData.append('file', file)
  return postFormData<UploadKBResponse>('/admin/kb/upload', formData)
}

// 构建知识库
export async function buildKnowledgeBase(): Promise<BuildKBResponse> {
  return post<BuildKBResponse>('/admin/kb/build')
}

// 获取知识库列表
export async function getKBList(): Promise<{ pdfs: KBPDF[]; total: number }> {
  return get<{ pdfs: KBPDF[]; total: number }>('/admin/kb/list')
}

// 获取规则配置
export async function getRules(): Promise<Rules> {
  return get<Rules>('/admin/rules')
}

// 更新规则配置
export async function updateRules(rules: Rules): Promise<{ status: string; message: string }> {
  return post<{ status: string; message: string }>('/admin/rules', rules)
}

