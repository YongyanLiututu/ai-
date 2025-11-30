"""
决策融合层：融合RAG相关性得分、Agent风险评分、规则匹配触发数
输出最终风险等级和排序后的风险项列表
"""
from typing import List, Dict, Any
from app.config import settings


def fuse_decisions(
    rag_scores: List[float],
    agent_outputs: List[Dict[str, Any]],
    rule_score: float
) -> Dict[str, Any]:
    """
    融合多个决策源的结果
    
    Args:
        rag_scores: RAG检索的相关性得分列表
        agent_outputs: 所有Agent的输出列表
        rule_score: 规则匹配分数
    
    Returns:
        {
            "final_risk_level": "high" | "medium" | "low",
            "final_score": float,
            "risk_items": List[Dict],  # 排序后的风险项
            "fusion_details": Dict  # 融合过程详情
        }
    """
    # 1. 计算RAG平均得分
    avg_rag_score = sum(rag_scores) / len(rag_scores) if rag_scores else 0.0
    
    # 2. 计算Agent平均风险得分
    agent_scores = []
    risk_levels = []
    for agent_out in agent_outputs:
        score = agent_out.get("score", 0.0)
        risk_level = agent_out.get("risk_level", "low")
        agent_scores.append(score)
        risk_levels.append(risk_level)
    
    avg_agent_score = sum(agent_scores) / len(agent_scores) if agent_scores else 0.0
    
    # 风险等级转换为数值（用于加权）
    risk_level_values = {
        "high": 1.0,
        "medium": 0.6,
        "low": 0.2
    }
    avg_risk_level_value = sum(
        risk_level_values.get(rl, 0.2) for rl in risk_levels
    ) / len(risk_levels) if risk_levels else 0.2
    
    # 3. 加权融合（可调参数）
    final_score = (
        settings.FUSION_RAG_WEIGHT * avg_rag_score +
        settings.FUSION_AGENT_WEIGHT * avg_agent_score +
        settings.FUSION_RULE_WEIGHT * rule_score
    )
    
    # 4. 确定最终风险等级
    if final_score >= 0.7:
        final_risk_level = "high"
    elif final_score >= 0.4:
        final_risk_level = "medium"
    else:
        final_risk_level = "low"
    
    # 5. 收集并排序风险项
    risk_items = _collect_risk_items(agent_outputs, rag_scores)
    risk_items = _sort_risk_items(risk_items, final_score)
    
    return {
        "final_risk_level": final_risk_level,
        "final_score": final_score,
        "risk_items": risk_items,
        "fusion_details": {
            "rag_score": avg_rag_score,
            "agent_score": avg_agent_score,
            "rule_score": rule_score,
            "weights": {
                "rag": settings.FUSION_RAG_WEIGHT,
                "agent": settings.FUSION_AGENT_WEIGHT,
                "rule": settings.FUSION_RULE_WEIGHT
            }
        }
    }


def _collect_risk_items(
    agent_outputs: List[Dict[str, Any]],
    rag_scores: List[float]
) -> List[Dict[str, Any]]:
    """收集所有风险项"""
    risk_items = []
    
    for agent_out in agent_outputs:
        agent_name = agent_out.get("agent_name", "")
        risk_level = agent_out.get("risk_level", "low")
        score = agent_out.get("score", 0.0)
        
        # 从不同Agent提取风险项
        if agent_name == "sensitive":
            matches = agent_out.get("matches", [])
            for match in matches:
                risk_items.append({
                    "type": "sensitive_keyword",
                    "source": "sensitive_agent",
                    "risk_level": match.get("severity", risk_level),
                    "description": match.get("description", ""),
                    "matched_text": match.get("matched_text", ""),
                    "score": match.get("score", score),
                    "agent_score": score
                })
        
        elif agent_name == "tech_risk":
            risk_points = agent_out.get("risk_points", [])
            for risk_point in risk_points:
                risk_items.append({
                    "type": "tech_risk",
                    "source": "tech_risk_agent",
                    "risk_level": risk_level,
                    "description": risk_point,
                    "score": score,
                    "agent_score": score
                })
        
        elif agent_name == "policy_align":
            violations = agent_out.get("violations", [])
            for viol in violations:
                risk_items.append({
                    "type": "policy_violation",
                    "source": "policy_align_agent",
                    "risk_level": risk_level,
                    "description": viol.get("violation", ""),
                    "evidence": viol.get("evidence", ""),
                    "suggestion": viol.get("suggestion", ""),
                    "score": score,
                    "agent_score": score
                })
        
        elif agent_name == "domain":
            domain_issues = agent_out.get("domain_issues", [])
            for issue in domain_issues:
                risk_items.append({
                    "type": "domain_rule",
                    "source": "domain_agent",
                    "risk_level": risk_level,
                    "description": issue.get("issue", ""),
                    "domain": issue.get("domain", ""),
                    "score": score,
                    "agent_score": score
                })
    
    return risk_items


def _sort_risk_items(
    risk_items: List[Dict[str, Any]],
    final_score: float
) -> List[Dict[str, Any]]:
    """对风险项进行排序"""
    # 风险等级权重
    risk_level_weights = {
        "high": 3.0,
        "medium": 2.0,
        "low": 1.0
    }
    
    # 计算每个风险项的排序分数
    for item in risk_items:
        risk_level = item.get("risk_level", "low")
        base_score = item.get("score", 0.0)
        agent_score = item.get("agent_score", 0.0)
        
        # 综合排序分数
        sort_score = (
            risk_level_weights.get(risk_level, 1.0) * 0.4 +
            base_score * 0.3 +
            agent_score * 0.3
        )
        item["sort_score"] = sort_score
    
    # 按排序分数降序排列
    sorted_items = sorted(risk_items, key=lambda x: x.get("sort_score", 0.0), reverse=True)
    
    return sorted_items

