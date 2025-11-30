/**
 * 用户相关API
 */
import { postFormData, post, get } from './client'

export interface Document {
  doc_id: string
  user_id: string
  doc_name: string
  doc_type: 'pdf' | 'qa'
  file_path?: string
  qa_data?: unknown
  status: string
  uploaded_at: string
  reviewed_at?: string
}

export interface UploadResponse {
  doc_id: string
  status: string
  message: string
}

export interface ReviewTaskResponse {
  task_id: string
  status: string
  message: string
}

export interface TaskProgress {
  task_id: string
  stage: string
  progress: number
  status: string
  message: string
}

export interface Report {
  report_id: string
  doc_id: string
  task_id: string
  doc_name: string
  doc_type: string
  overall_risk_level: 'high' | 'medium' | 'low'
  total_chunks: number
  total_risk_items: number
  total_issues: number
  risk_items: RiskItem[]
  chunk_reports: unknown[]
  generated_at: string
  summary: {
    high_risk_count: number
    medium_risk_count: number
    low_risk_count: number
  }
}

export interface RiskItem {
  type: string
  source: string
  risk_level: 'high' | 'medium' | 'low'
  description: string
  matched_text?: string
  evidence?: string
  suggestion?: string
  score?: number
}

// 上传PDF文档
export async function uploadPDF(file: File): Promise<UploadResponse> {
  const formData = new FormData()
  formData.append('file', file)
  return postFormData<UploadResponse>('/user/docs/upload', formData)
}

// 上传QA模板
export async function uploadQA(qaData: { title: string; questions: Array<{ q: string; a: string }> }): Promise<UploadResponse> {
  const formData = new FormData()
  formData.append('qa_data', JSON.stringify(qaData))
  return postFormData<UploadResponse>('/user/docs/upload', formData)
}

// 开始审理
export async function startReview(docId: string): Promise<ReviewTaskResponse> {
  return post<ReviewTaskResponse>(`/user/docs/${docId}/review`)
}

// 获取文档列表
export async function getDocuments(): Promise<{ docs: Document[]; total: number }> {
  return get<{ docs: Document[]; total: number }>('/user/docs')
}

// 获取审理报告
export async function getReport(docId: string): Promise<Report> {
  return get<Report>(`/user/docs/${docId}/report`)
}

// 获取历史记录
export async function getHistory(): Promise<{ reports: Report[]; total: number }> {
  return get<{ reports: Report[]; total: number }>('/user/history')
}

