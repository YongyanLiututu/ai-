"""
规则匹配模块：敏感词/风险模式匹配
支持keyword、regex、Pattern-LM（embedding相似度）
"""
import re
import numpy as np
from typing import List, Dict, Any, Tuple
from app.storage_utils import load_rules
from app.embedding import get_embedding_model


class RuleMatcher:
    """规则匹配器"""
    
    def __init__(self):
        self.rules = load_rules()
        self.embedding_model = get_embedding_model()
        self._compile_patterns()
    
    def _compile_patterns(self):
        """编译正则表达式模式"""
        self.compiled_regex = []
        for pattern_info in self.rules.get("regex_patterns", []):
            pattern = pattern_info.get("pattern", "")
            try:
                compiled = re.compile(pattern, re.IGNORECASE)
                self.compiled_regex.append({
                    "pattern": compiled,
                    "description": pattern_info.get("description", ""),
                    "severity": pattern_info.get("severity", "medium")
                })
            except re.error:
                print(f"Warning: Invalid regex pattern: {pattern}")
    
    def match_chunk(self, chunk_text: str) -> List[Dict[str, Any]]:
        """
        对单个chunk进行规则匹配
        
        Args:
            chunk_text: chunk文本
        
        Returns:
            List[Dict]: 匹配到的规则项，每个包含：
                - rule_type: "keyword" | "regex" | "pattern_lm"
                - matched_text: 匹配到的文本片段
                - severity: "high" | "medium" | "low"
                - description: 规则描述
                - score: 匹配分数
        """
        matches = []
        
        # 1. 关键词匹配
        keyword_matches = self._match_keywords(chunk_text)
        matches.extend(keyword_matches)
        
        # 2. 正则表达式匹配
        regex_matches = self._match_regex(chunk_text)
        matches.extend(regex_matches)
        
        # 3. Pattern-LM匹配（可选，基于embedding相似度）
        pattern_lm_matches = self._match_pattern_lm(chunk_text)
        matches.extend(pattern_lm_matches)
        
        return matches
    
    def _match_keywords(self, text: str) -> List[Dict[str, Any]]:
        """关键词匹配"""
        matches = []
        keywords = self.rules.get("sensitive_keywords", [])
        
        for keyword_info in keywords:
            pattern = keyword_info.get("pattern", "")
            severity = keyword_info.get("severity", "medium")
            
            # 简单包含匹配（可扩展为更复杂的匹配）
            if pattern.lower() in text.lower():
                # 找到所有匹配位置
                import re
                for match in re.finditer(re.escape(pattern), text, re.IGNORECASE):
                    matches.append({
                        "rule_type": "keyword",
                        "matched_text": match.group(),
                        "severity": severity,
                        "description": f"敏感关键词: {pattern}",
                        "score": 1.0,
                        "start_pos": match.start(),
                        "end_pos": match.end()
                    })
        
        return matches
    
    def _match_regex(self, text: str) -> List[Dict[str, Any]]:
        """正则表达式匹配"""
        matches = []
        
        for regex_info in self.compiled_regex:
            pattern = regex_info["pattern"]
            description = regex_info["description"]
            severity = regex_info["severity"]
            
            for match in pattern.finditer(text):
                matches.append({
                    "rule_type": "regex",
                    "matched_text": match.group(),
                    "severity": severity,
                    "description": description,
                    "score": 1.0,
                    "start_pos": match.start(),
                    "end_pos": match.end()
                })
        
        return matches
    
    def _match_pattern_lm(self, text: str) -> List[Dict[str, Any]]:
        """
        Pattern-LM匹配：基于embedding相似度
        将规则模式转换为embedding，与文本chunk比较相似度
        """
        matches = []
        
        # 获取领域规则的模式文本
        domain_rules = self.rules.get("domain_rules", {})
        threshold = 0.7  # 相似度阈值
        
        # 对文本chunk进行embedding
        chunk_embedding = self.embedding_model.encode_single(text)
        
        # 检查每个领域规则
        for domain, rule_keywords in domain_rules.items():
            for keyword in rule_keywords:
                # 将关键词转换为embedding
                keyword_embedding = self.embedding_model.encode_single(keyword)
                
                # 计算余弦相似度
                similarity = np.dot(chunk_embedding, keyword_embedding) / (
                    np.linalg.norm(chunk_embedding) * np.linalg.norm(keyword_embedding) + 1e-8
                )
                
                if similarity >= threshold:
                    matches.append({
                        "rule_type": "pattern_lm",
                        "matched_text": keyword,
                        "severity": "medium",  # 可根据领域调整
                        "description": f"领域规则匹配 ({domain}): {keyword}",
                        "score": float(similarity),
                        "start_pos": -1,  # Pattern-LM不提供精确位置
                        "end_pos": -1
                    })
        
        return matches
    
    def get_rule_score(self, matches: List[Dict[str, Any]]) -> float:
        """
        根据匹配结果计算规则分数
        
        Args:
            matches: 匹配结果列表
        
        Returns:
            float: 规则分数 (0-1)
        """
        if not matches:
            return 0.0
        
        # 根据severity加权
        severity_weights = {
            "high": 1.0,
            "medium": 0.6,
            "low": 0.3
        }
        
        total_score = 0.0
        for match in matches:
            severity = match.get("severity", "medium")
            score = match.get("score", 0.5)
            weight = severity_weights.get(severity, 0.5)
            total_score += score * weight
        
        # 归一化到0-1
        max_possible_score = len(matches) * 1.0
        if max_possible_score > 0:
            normalized_score = min(total_score / max_possible_score, 1.0)
        else:
            normalized_score = 0.0
        
        return normalized_score


# 全局规则匹配器实例
_rule_matcher = None


def get_rule_matcher() -> RuleMatcher:
    """获取全局规则匹配器实例"""
    global _rule_matcher
    if _rule_matcher is None:
        _rule_matcher = RuleMatcher()
    return _rule_matcher

