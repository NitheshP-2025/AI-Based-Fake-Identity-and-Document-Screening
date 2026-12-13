"""Shared data structures used by every module."""
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List


@dataclass
class Finding:
    module: str
    name: str
    passed: bool
    severity: str = "medium"   # low | medium | high
    detail: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ModuleResult:
    module: str
    suspicion: float = 0.0     # 0.0 (clean) .. 1.0 (very suspicious)
    findings: List[Finding] = field(default_factory=list)
    extra: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "module": self.module,
            "suspicion": round(self.suspicion, 4),
            "findings": [f.to_dict() for f in self.findings],
            "extra": self.extra,
        }
