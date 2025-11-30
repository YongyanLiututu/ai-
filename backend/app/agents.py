"""
多Agent协作模块：定义各个Agent函数
实现敏感词匹配、技术风险分析、政策对齐、领域规则、批判性检查、报告生成等Agent
"""
from typing import List, Dict, Any, Optional
from app.rules import get_rule_matcher
from app.retrieval import get_retriever
from app.config import settings


class LLMModel:
    """
    LLM模型封装（当前为dummy实现）
    预留：替换为真实HuggingFace本地模型调用
    """
    
    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.LLM_MODEL
        self.model = None
        # TODO: 加载真实模型
        # from transformers import pipeline
        # self.model = pipeline("text-generation", model=self.model_name)
    
    def generate(self, prompt: str, max_length: int = 512) -> str:
        """
        生成文本（当前为dummy实现）
        
        Args:
            prompt: 输入提示
            max_length: 最大生成长度
        
        Returns:
            生成的文本
        """
        # TODO: 替换为真实模型推理
        # return self.model(prompt, max_length=max_length)[0]["generated_text"]
        
        # Dummy实现
        return f"[Dummy LLM Response] Based on the provided evidence, I would analyze: {prompt[:100]}..."
    
    def analyze(self, prompt: str) -> Dict[str, Any]:
        """
        分析任务：返回结构化结果
        
        Args:
            prompt: 分析提示
        
        Returns:
            Dict: 结构化分析结果
        """
        response = self.generate(prompt)
        # TODO: 解析LLM响应为结构化JSON
        return {
            "risk_level": "medium",
            "reasoning": response,
            "evidence_cited": True
        }


# 全局LLM实例
_llm_model = None


def get_llm_model() -> LLMModel:
    """获取全局LLM模型实例"""
    global _llm_model
    if _llm_model is None:
        _llm_model = LLMModel()
    return _llm_model


# ==================== Agent函数定义 ====================

def agent_sensitive(
    chunk: Dict[str, Any],
    rules: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Agent 1: 敏感词/规则匹配Agent
    
    Args:
        chunk: 用户文档chunk
        rules: 规则配置
    
    Returns:
        {
            "agent_name": "sensitive",
            "risk_level": "high" | "medium" | "low",
            "matches": List[Dict],  # 匹配到的规则项
            "score": float,
            "reasoning": str
        }
    """
    chunk_text = chunk.get("text", "")
    rule_matcher = get_rule_matcher()
    matches = rule_matcher.match_chunk(chunk_text)
    rule_score = rule_matcher.get_rule_score(matches)
    
    # 根据匹配结果确定风险等级
    if rule_score >= 0.7:
        risk_level = "high"
    elif rule_score >= 0.4:
        risk_level = "medium"
    else:
        risk_level = "low"
    
    reasoning = f"检测到 {len(matches)} 个规则匹配项，规则分数: {rule_score:.2f}"
    
    return {
        "agent_name": "sensitive",
        "risk_level": risk_level,
        "matches": matches,
        "score": rule_score,
        "reasoning": reasoning
    }


def agent_tech_risk(
    chunk: Dict[str, Any],
    evidences: List[Dict[str, Any]],
    llm: Optional[LLMModel] = None
) -> Dict[str, Any]:
    """
    Agent 2: 技术风险分析Agent（端到端、不加过滤、黑盒）
    
    Args:
        chunk: 用户文档chunk
        evidences: RAG检索到的相关证据
        llm: LLM模型实例
    
    Returns:
        {
            "agent_name": "tech_risk",
            "risk_level": "high" | "medium" | "low",
            "risk_points": List[str],
            "score": float,
            "reasoning": str
        }
    """
    if llm is None:
        llm = get_llm_model()
    
    chunk_text = chunk.get("text", "")
    evidence_texts = [e.get("text", "")[:200] for e in evidences[:3]]  # 取前3个证据
    
    prompt = f"""
你是一名技术风险评估专家。请分析以下技术文档片段，识别潜在的技术风险。

文档片段：
{chunk_text}

相关参考证据：
{chr(10).join(evidence_texts)}

请基于提供的证据（不得凭空编造）分析：
1. 观察到的风险点
2. 推理过程
3. 结论与建议

输出格式：
- 风险等级：high/medium/low
- 风险点列表
- 推理说明
"""
    
    # TODO: 使用真实LLM分析
    # analysis = llm.analyze(prompt)
    
    # Dummy实现
    risk_points = []
    if "密码" in chunk_text or "密钥" in chunk_text:
        risk_points.append("包含敏感信息存储风险")
    if "无验证" in chunk_text or "跳过" in chunk_text:
        risk_points.append("存在安全验证绕过风险")
    
    risk_level = "high" if risk_points else "medium"
    score = 0.7 if risk_points else 0.4
    
    return {
        "agent_name": "tech_risk",
        "risk_level": risk_level,
        "risk_points": risk_points,
        "score": score,
        "reasoning": f"技术风险分析：发现 {len(risk_points)} 个风险点"
    }


def agent_policy_align(
    chunk: Dict[str, Any],
    evidences: List[Dict[str, Any]],
    llm: Optional[LLMModel] = None
) -> Dict[str, Any]:
    """
    Agent 3: 政策条款匹配与违规点说明Agent
    
    Args:
        chunk: 用户文档chunk
        evidences: RAG检索到的政策条款证据
        llm: LLM模型实例
    
    Returns:
        {
            "agent_name": "policy_align",
            "risk_level": "high" | "medium" | "low",
            "violations": List[Dict],  # 违规项
            "score": float,
            "reasoning": str
        }
    """
    if llm is None:
        llm = get_llm_model()
    
    chunk_text = chunk.get("text", "")
    evidence_texts = [e.get("text", "") for e in evidences[:5]]
    
    prompt = f"""
你是一名政策合规审查专家。请分析以下文档片段是否符合相关政策条款。

文档片段：
{chunk_text}

相关政策条款（证据）：
{chr(10).join([f"[证据{i+1}] {text[:300]}" for i, text in enumerate(evidence_texts)])}

重要：只能基于提供的证据判断，不得凭空编造政策条款。

请分析：
1. 观察到的违规点
2. 推理过程（引用具体证据）
3. 结论与修改建议

输出格式：
- 风险等级：high/medium/low
- 违规项列表（每个包含：违规内容、相关证据、建议）
- 推理说明
"""
    
    # TODO: 使用真实LLM分析
    # analysis = llm.analyze(prompt)
    
    # Dummy实现：简单检查证据相关性
    violations = []
    if evidences:
        # 检查chunk与证据的相似度（简单关键词匹配）
        evidence_keywords = set()
        for ev in evidence_texts:
            words = ev.lower().split()[:10]
            evidence_keywords.update(words)
        
        chunk_words = set(chunk_text.lower().split())
        overlap = len(evidence_keywords & chunk_words)
        
        if overlap > 5:
            violations.append({
                "violation": "可能存在政策条款不符",
                "evidence": evidence_texts[0][:200],
                "suggestion": "请参考相关政策条款进行修改"
            })
    
    risk_level = "high" if violations else "low"
    score = 0.6 if violations else 0.2
    
    return {
        "agent_name": "policy_align",
        "risk_level": risk_level,
        "violations": violations,
        "score": score,
        "reasoning": f"政策对齐分析：发现 {len(violations)} 个潜在违规点"
    }


def agent_domain(
    chunk: Dict[str, Any],
    domain_rules: Dict[str, Any],
    llm: Optional[LLMModel] = None
) -> Dict[str, Any]:
    """
    Agent 4: 领域规则Agent（医疗/教育/金融等）
    
    Args:
        chunk: 用户文档chunk
        domain_rules: 领域规则配置
        llm: LLM模型实例
    
    Returns:
        {
            "agent_name": "domain",
            "risk_level": "high" | "medium" | "low",
            "domain_issues": List[Dict],
            "score": float,
            "reasoning": str
        }
    """
    if llm is None:
        llm = get_llm_model()
    
    chunk_text = chunk.get("text", "")
    
    # 检查领域规则
    domain_issues = []
    for domain, rules in domain_rules.items():
        for rule in rules:
            if rule.lower() in chunk_text.lower():
                domain_issues.append({
                    "domain": domain,
                    "rule": rule,
                    "issue": f"涉及{domain}领域规则: {rule}"
                })
    
    risk_level = "high" if domain_issues else "low"
    score = 0.5 if domain_issues else 0.1
    
    return {
        "agent_name": "domain",
        "risk_level": risk_level,
        "domain_issues": domain_issues,
        "score": score,
        "reasoning": f"领域规则检查：发现 {len(domain_issues)} 个领域相关问题"
    }


def agent_critic(
    all_agent_outputs: List[Dict[str, Any]],
    evidences: List[Dict[str, Any]],
    llm: Optional[LLMModel] = None
) -> Dict[str, Any]:
    """
    Agent 5: 批判性检查Agent（检查幻觉、逻辑矛盾、缺漏）
    
    Args:
        all_agent_outputs: 所有Agent的输出
        evidences: RAG检索到的证据
        llm: LLM模型实例
    
    Returns:
        {
            "agent_name": "critic",
            "issues": List[Dict],  # 发现的问题
            "score": float,
            "reasoning": str
        }
    """
    if llm is None:
        llm = get_llm_model()
    
    # 检查逻辑一致性
    risk_levels = [out.get("risk_level") for out in all_agent_outputs]
    high_count = risk_levels.count("high")
    medium_count = risk_levels.count("medium")
    low_count = risk_levels.count("low")
    
    issues = []
    
    # 检查矛盾：如果有些Agent说high，有些说low，可能存在矛盾
    if high_count > 0 and low_count > 0:
        issues.append({
            "type": "contradiction",
            "description": "不同Agent的风险评估存在矛盾",
            "details": f"高风险: {high_count}, 低风险: {low_count}"
        })
    
    # 检查缺漏：如果所有Agent都是low，但evidence很多，可能漏检
    if all(rl == "low" for rl in risk_levels) and len(evidences) > 5:
        issues.append({
            "type": "missing",
            "description": "可能存在风险漏检",
            "details": "所有Agent评估为低风险，但检索到大量相关证据"
        })
    
    # 检查幻觉：验证Agent是否引用了不存在的证据
    evidence_ids = {e.get("chunk_id") for e in evidences}
    for agent_out in all_agent_outputs:
        # 简单检查：如果Agent声称引用了证据，但evidence列表为空
        if "evidence" in str(agent_out).lower() and not evidences:
            issues.append({
                "type": "hallucination",
                "description": "Agent可能引用了不存在的证据",
                "agent": agent_out.get("agent_name", "unknown")
            })
    
    score = len(issues) * 0.2  # 每个问题扣0.2分
    
    return {
        "agent_name": "critic",
        "issues": issues,
        "score": min(score, 1.0),
        "reasoning": f"批判性检查：发现 {len(issues)} 个潜在问题"
    }


def agent_report(
    all_agent_outputs: List[Dict[str, Any]],
    chunk: Dict[str, Any],
    evidences: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Agent 6: 报告生成Agent（生成最终结构化报告）
    
    Args:
        all_agent_outputs: 所有Agent的输出
        chunk: 用户文档chunk
        evidences: RAG检索到的证据
    
    Returns:
        结构化的报告JSON
    """
    # 汇总所有风险点
    all_risk_points = []
    all_violations = []
    all_matches = []
    all_domain_issues = []
    
    for agent_out in all_agent_outputs:
        agent_name = agent_out.get("agent_name", "")
        
        if agent_name == "sensitive":
            all_matches.extend(agent_out.get("matches", []))
        elif agent_name == "tech_risk":
            all_risk_points.extend(agent_out.get("risk_points", []))
        elif agent_name == "policy_align":
            all_violations.extend(agent_out.get("violations", []))
        elif agent_name == "domain":
            all_domain_issues.extend(agent_out.get("domain_issues", []))
    
    # 生成报告
    report = {
        "chunk_id": chunk.get("chunk_id", ""),
        "chunk_text": chunk.get("text", "")[:500],  # 截断
        "risk_summary": {
            "total_issues": len(all_risk_points) + len(all_violations) + len(all_matches),
            "risk_level": "high" if any(
                out.get("risk_level") == "high" for out in all_agent_outputs
            ) else "medium" if any(
                out.get("risk_level") == "medium" for out in all_agent_outputs
            ) else "low"
        },
        "risk_items": [
            {
                "type": "sensitive_keyword",
                "description": match.get("description", ""),
                "severity": match.get("severity", "medium"),
                "matched_text": match.get("matched_text", "")
            }
            for match in all_matches
        ] + [
            {
                "type": "tech_risk",
                "description": risk_point,
                "severity": "high",
                "suggestion": "请进行技术风险评估"
            }
            for risk_point in all_risk_points
        ] + [
            {
                "type": "policy_violation",
                "description": viol.get("violation", ""),
                "severity": "high",
                "evidence": viol.get("evidence", ""),
                "suggestion": viol.get("suggestion", "")
            }
            for viol in all_violations
        ],
        "evidence_cited": [
            {
                "chunk_id": e.get("chunk_id", ""),
                "text": e.get("text", "")[:200],
                "pdf_name": e.get("pdf_name", ""),
                "relevance_score": e.get("score", 0.0)
            }
            for e in evidences[:5]
        ],
        "agent_outputs": all_agent_outputs
    }
    
    return report

