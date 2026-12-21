import json
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AgentDefinition:
    model_id: str
    name: str
    instruction_file: Path
    prompt_file: Path
    librechat_agent_id: str
    skills: tuple[str, ...]


def load_agent_definitions(root: Path) -> dict[str, AgentDefinition]:
    config = json.loads((root / "config" / "agent_config.json").read_text(encoding="utf-8"))
    mapping = config["librechat_agents"]
    skills = {
        "MODEL_01": ("qa-skill-files/gen-tests.md",),
        "MODEL_02": ("qa-skill-files/gen-tests.md",),
        "MODEL_03": ("qa-skill-files/gen-tests.md", "qa-skill-files/heal-ci.md"),
        "MODEL_04": ("qa-skill-files/test-healer.md",),
        "MODEL_05": ("qa-skill-files/README.md",),
    }
    names = {
        "MODEL_01": "QA Request Analyzer",
        "MODEL_02": "GitHub Workflow Manager",
        "MODEL_03": "Playwright Automation Engineer",
        "MODEL_04": "Code Reviewer & Release Manager",
        "MODEL_05": "QA Orchestrator & Workflow Controller",
    }
    result = {}
    for model_id in names:
        model_number = model_id[-1].zfill(2)
        instruction = root / "instructions" / f"instruction_{model_number}.md"
        prompt = root / "prompts" / f"agent_{model_number}.md"
        result[model_id] = AgentDefinition(
            model_id=model_id,
            name=names[model_id],
            instruction_file=instruction,
            prompt_file=prompt,
            librechat_agent_id=mapping[model_id],
            skills=skills[model_id],
        )
    return result
