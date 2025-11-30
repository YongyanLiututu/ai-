"""
审理Pipeline总流程：解析 → 检索 → Agent分析 → 融合 → 报告生成
"""
import asyncio
from typing import Dict, Any, List
from pathlib import Path
from datetime import datetime
from app.config import settings
from app.storage_utils import (
    get_user_doc, update_user_doc, get_task, update_task,
    append_report, generate_id
)
from app.parsing import DocumentParser
from app.embedding import get_embedding_model
from app.retrieval import get_retriever, Reranker
from app.rules import get_rule_matcher
from app.agents import (
    agent_sensitive, agent_tech_risk, agent_policy_align,
    agent_domain, agent_critic, agent_report, get_llm_model
)
from app.fusion import fuse_decisions


class ReviewPipeline:
    """审理Pipeline"""
    
    def __init__(self):
        self.parser = DocumentParser()
        self.embedding_model = get_embedding_model()
        self.retriever = get_retriever()
        self.rule_matcher = get_rule_matcher()
        self.llm = get_llm_model()
        self.reranker = Reranker(self.llm)
    
    def run_review_pipeline(self, doc_id: str, task_id: str):
        """
        运行完整的审理流程
        
        Args:
            doc_id: 用户文档ID
            task_id: 任务ID
        """
        try:
            # 1. 读取用户文档
            self._update_task_status(task_id, "parsing", "开始解析文档...")
            doc = get_user_doc(doc_id)
            if not doc:
                raise ValueError(f"Document {doc_id} not found")
            
            doc_path = Path(doc.get("file_path", ""))
            doc_type = doc.get("doc_type", "pdf")
            
            # 2. 解析文档
            if doc_type == "pdf":
                parsed = self.parser.parse_pdf(doc_path)
                chunks = self.parser.chunk_text(parsed["text"], chunk_size=500, chunk_overlap=100)
            elif doc_type == "qa":
                qa_data = doc.get("qa_data", {})
                parsed = self.parser.parse_qa_template(qa_data)
                # QA模板：每个QA对作为一个chunk
                chunks = []
                for i, qa_pair in enumerate(parsed.get("qa_pairs", [])):
                    chunks.append({
                        "text": f"问题：{qa_pair.get('q', '')}\n回答：{qa_pair.get('a', '')}",
                        "chunk_index": i,
                        "start": 0,
                        "end": len(chunks)
                    })
            else:
                raise ValueError(f"Unsupported doc_type: {doc_type}")
            
            # 为每个chunk添加ID
            for i, chunk in enumerate(chunks):
                chunk["chunk_id"] = f"{doc_id}_chunk_{i}"
            
            self._update_task_status(task_id, "parsing", f"解析完成，共 {len(chunks)} 个chunks")
            
            # 3. 对每个chunk进行审理
            all_chunk_reports = []
            
            for idx, chunk in enumerate(chunks):
                self._update_task_status(
                    task_id,
                    "retrieval",
                    f"检索中... ({idx+1}/{len(chunks)})"
                )
                
                # 3.1 RAG检索
                chunk_text = chunk.get("text", "")
                retrieved = self.retriever.search(chunk_text, top_k=settings.FAISS_TOP_K)
                
                # Rerank
                reranked = self.reranker.rerank(chunk_text, retrieved, top_k=settings.RERANK_TOP_K)
                
                rag_scores = [r.get("score", 0.0) for r in reranked]
                
                self._update_task_status(
                    task_id,
                    "agent_analysis",
                    f"Agent分析中... ({idx+1}/{len(chunks)})"
                )
                
                # 3.2 规则匹配
                rule_matches = self.rule_matcher.match_chunk(chunk_text)
                rule_score = self.rule_matcher.get_rule_score(rule_matches)
                
                # 3.3 多Agent分析
                agent_outputs = []
                
                # Agent 1: 敏感词匹配
                sensitive_out = agent_sensitive(chunk, {})
                agent_outputs.append(sensitive_out)
                
                # Agent 2: 技术风险
                tech_risk_out = agent_tech_risk(chunk, reranked, self.llm)
                agent_outputs.append(tech_risk_out)
                
                # Agent 3: 政策对齐
                policy_out = agent_policy_align(chunk, reranked, self.llm)
                agent_outputs.append(policy_out)
                
                # Agent 4: 领域规则
                domain_rules = self.rule_matcher.rules.get("domain_rules", {})
                domain_out = agent_domain(chunk, domain_rules, self.llm)
                agent_outputs.append(domain_out)
                
                # Agent 5: 批判性检查（可选）
                if settings.ENABLE_CRITIC_AGENT:
                    critic_out = agent_critic(agent_outputs, reranked, self.llm)
                    agent_outputs.append(critic_out)
                
                self._update_task_status(
                    task_id,
                    "fusion",
                    f"融合决策中... ({idx+1}/{len(chunks)})"
                )
                
                # 3.4 决策融合
                fusion_result = fuse_decisions(rag_scores, agent_outputs, rule_score)
                
                # 3.5 生成chunk报告
                chunk_report = agent_report(agent_outputs, chunk, reranked)
                chunk_report["fusion_result"] = fusion_result
                chunk_report["rule_matches"] = rule_matches
                
                all_chunk_reports.append(chunk_report)
            
            # 4. 生成最终报告
            self._update_task_status(task_id, "report_generated", "生成最终报告...")
            
            final_report = self._generate_final_report(
                doc_id, doc, all_chunk_reports, task_id
            )
            
            # 5. 保存报告
            append_report(final_report)
            
            # 6. 更新文档和任务状态
            update_user_doc(doc_id, {"status": "reviewed", "reviewed_at": datetime.now().isoformat()})
            update_task(task_id, {
                "status": "completed",
                "progress": 100,
                "completed_at": datetime.now().isoformat()
            })
            
            self._update_task_status(task_id, "completed", "审理完成")
            
        except Exception as e:
            # 错误处理
            error_msg = str(e)
            update_task(task_id, {
                "status": "failed",
                "error": error_msg,
                "failed_at": datetime.now().isoformat()
            })
            raise
    
    def _update_task_status(self, task_id: str, stage: str, message: str):
        """更新任务状态（供SSE使用）"""
        task = get_task(task_id)
        if task:
            progress_map = {
                "parsing": 10,
                "retrieval": 30,
                "agent_analysis": 60,
                "fusion": 80,
                "report_generated": 95,
                "completed": 100
            }
            progress = progress_map.get(stage, 0)
            
            update_task(task_id, {
                "stage": stage,
                "message": message,
                "progress": progress,
                "updated_at": datetime.now().isoformat()
            })
    
    def _generate_final_report(
        self,
        doc_id: str,
        doc: Dict[str, Any],
        chunk_reports: List[Dict[str, Any]],
        task_id: str
    ) -> Dict[str, Any]:
        """生成最终审理报告"""
        # 汇总所有chunk的风险
        all_risk_items = []
        risk_levels = []
        total_issues = 0
        
        for chunk_report in chunk_reports:
            fusion_result = chunk_report.get("fusion_result", {})
            risk_level = fusion_result.get("final_risk_level", "low")
            risk_items = fusion_result.get("risk_items", [])
            
            risk_levels.append(risk_level)
            all_risk_items.extend(risk_items)
            total_issues += chunk_report.get("risk_summary", {}).get("total_issues", 0)
        
        # 确定整体风险等级
        if "high" in risk_levels:
            overall_risk = "high"
        elif "medium" in risk_levels:
            overall_risk = "medium"
        else:
            overall_risk = "low"
        
        # 按severity排序风险项
        severity_order = {"high": 3, "medium": 2, "low": 1}
        sorted_risk_items = sorted(
            all_risk_items,
            key=lambda x: severity_order.get(x.get("risk_level", "low"), 1),
            reverse=True
        )
        
        # 生成报告
        report = {
            "report_id": generate_id("report"),
            "doc_id": doc_id,
            "task_id": task_id,
            "doc_name": doc.get("doc_name", ""),
            "doc_type": doc.get("doc_type", ""),
            "overall_risk_level": overall_risk,
            "total_chunks": len(chunk_reports),
            "total_risk_items": len(sorted_risk_items),
            "total_issues": total_issues,
            "risk_items": sorted_risk_items[:50],  # 限制最多50个风险项
            "chunk_reports": chunk_reports,
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "high_risk_count": len([r for r in sorted_risk_items if r.get("risk_level") == "high"]),
                "medium_risk_count": len([r for r in sorted_risk_items if r.get("risk_level") == "medium"]),
                "low_risk_count": len([r for r in sorted_risk_items if r.get("risk_level") == "low"])
            }
        }
        
        return report


# 全局Pipeline实例
_pipeline = None


def get_pipeline() -> ReviewPipeline:
    """获取全局Pipeline实例"""
    global _pipeline
    if _pipeline is None:
        _pipeline = ReviewPipeline()
    return _pipeline


def run_review_async(doc_id: str, task_id: str):
    """异步运行审理Pipeline（在后台线程中）"""
    import threading
    
    def run():
        pipeline = get_pipeline()
        pipeline.run_review_pipeline(doc_id, task_id)
    
    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    return thread

