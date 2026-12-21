import json
import shutil
from pathlib import Path

from orchestrator.engine import QAOrchestrator


ROOT = Path(__file__).resolve().parents[1]


class FakeProvider:
    def __init__(self, responses: dict[str, list[str]] | None = None):
        self.calls: list[tuple[str, str]] = []
        self.started = False
        self.closed = False
        self._responses = responses or {}

    def start(self) -> None:
        self.started = True

    def close(self) -> None:
        self.closed = True

    def ensure_logged_in(self) -> bool:
        return True

    def run_agent(
        self,
        agent_id: str,
        prompt: str,
        timeout_seconds: int = 180,
        expected_agent_name: str = "",
    ) -> str:
        self.calls.append((agent_id, prompt))
        if agent_id in self._responses and self._responses[agent_id]:
            return self._responses[agent_id].pop(0)
        if "MODE: READ_AND_VERIFY" in prompt:
            return f"READ_AND_VERIFY OK for {agent_id}"
        if "MODE: FINAL_CONSOLIDATION" in prompt:
            return "FINAL_CONSOLIDATION REPORT"
        if "MODEL 01" in prompt:
            return "Scope: Login. Test scenario TC_AUTH_001 verified."
        if "MODEL 02" in prompt:
            return "Git repository status checked. Branch plan and commit plan ready."
        if "MODEL 03" in prompt:
            return "Playwright pytest result ready with evidence paths."
        if "MODEL 04" in prompt:
            return "Code review completed. Severity: HIGH. Approval decision: CHANGES_REQUESTED. Merge blocked."
        return f"Response from {agent_id}"


def _prepare_temp_root(tmp_path: Path) -> Path:
    for folder in ("config", "instructions", "prompts", "qa-skill-files"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    config = json.loads((tmp_path / "config" / "agent_config.json").read_text(encoding="utf-8"))
    test_plan = tmp_path / config["model_03_project"]["test_plan"]
    test_plan.parent.mkdir(parents=True, exist_ok=True)
    test_plan.write_text("# Stub test plan\n", encoding="utf-8")
    for rel in config["model_03_project"]["source_files"]:
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("# stub\n", encoding="utf-8")
    return tmp_path


def _fake_smoke(request_id: str, tmp_root: Path) -> dict:
    return {
        "request_id": request_id,
        "exit_code": 0,
        "duration_seconds": 1.25,
        "junit_xml": str(tmp_root / f"{request_id}.xml"),
        "run_log": str(tmp_root / f"{request_id}.log"),
        "report_path": str(tmp_root / f"{request_id}.json"),
        "evidence_directory": str(tmp_root / "evidence"),
        "evidence_files": [str(tmp_root / "evidence" / "login.png")],
    }


def test_model_05_runs_read_step_after_every_model_in_exact_order(tmp_path: Path):
    temp_root = _prepare_temp_root(tmp_path)
    provider = FakeProvider()
    engine = QAOrchestrator(
        temp_root,
        provider=provider,
        approval_callback=lambda gate, question: True,
    )
    engine.run_smoke_test = lambda request_id: _fake_smoke(request_id, temp_root)

    state = engine.start("Test OrangeHRM login")

    agent_ids = engine.config["librechat_agents"]
    # Single-agent MODEL_05 mode routes all 11 invocations:
    # (MODEL_01, MODEL_02, MODEL_03, MODEL_02_PUBLISH, MODEL_04) x (stage + read audit) + final
    expected_sequence = [agent_ids["MODEL_05"]] * 11
    assert [agent_id for agent_id, _ in provider.calls] == expected_sequence

    # Verify stage role tags were injected in exact order: 1 -> 2 -> 3 -> 2(PR) -> 4 -> final
    stage_prompts = [p for _, p in provider.calls]
    assert "[SINGLE-AGENT CONTROLLER MODE: MODEL_05 executing stage MODEL_01" in stage_prompts[0]
    assert "MODE: READ_AND_VERIFY" in stage_prompts[1]
    assert "[SINGLE-AGENT CONTROLLER MODE: MODEL_05 executing stage MODEL_02" in stage_prompts[2]
    assert "MODE: READ_AND_VERIFY" in stage_prompts[3]
    assert "[SINGLE-AGENT CONTROLLER MODE: MODEL_05 executing stage MODEL_03" in stage_prompts[4]
    assert "MODE: READ_AND_VERIFY" in stage_prompts[5]
    assert "[SINGLE-AGENT CONTROLLER MODE: MODEL_05 executing stage MODEL_02_PUBLISH" in stage_prompts[6]
    assert "MODE: READ_AND_VERIFY" in stage_prompts[7]
    assert "[SINGLE-AGENT CONTROLLER MODE: MODEL_05 executing stage MODEL_04" in stage_prompts[8]
    assert "MODE: READ_AND_VERIFY" in stage_prompts[9]
    assert "MODE: FINAL_CONSOLIDATION" in stage_prompts[10]

    # Verify every stage 1..4 (including MODEL_02_PUBLISH) has an explicit saved artifact and Model 05 read record
    for model_id in ("MODEL_01", "MODEL_02", "MODEL_03", "MODEL_02_PUBLISH", "MODEL_04"):
        assert model_id in state["artifacts"]
        assert (temp_root / state["artifacts"][model_id]).is_file()
        assert model_id in state["model_reads"]
        assert state["model_reads"][model_id]["read_chars"] > 0
        assert (temp_root / state["model_reads"][model_id]["audit_artifact_path"]).is_file()

    # Verify Model 04 received traceable handover from Model 01, Model 02, Model 03, and Model 02_PUBLISH
    model_04_prompt = provider.calls[8][1]
    assert "MODEL_01_OUTPUT:" in model_04_prompt
    assert "MODEL_02_OUTPUT:" in model_04_prompt
    assert "MODEL_03_OUTPUT:" in model_04_prompt
    assert "MODEL_02_PUBLISH_OUTPUT:" in model_04_prompt
    assert "MODEL_03_ACTUAL_SMOKE_SUMMARY:" in model_04_prompt

    # Final status must remain blocked when workspace is not a Git repository
    assert state["status"] == "blocked"
    assert state["stage_statuses"]["MODEL_05"] == "completed"
    assert provider.started and provider.closed


def test_model_05_stops_at_gate_and_resumes_without_rerunning_completed_stages(tmp_path: Path):
    temp_root = _prepare_temp_root(tmp_path)
    provider = FakeProvider()
    engine = QAOrchestrator(
        temp_root,
        provider=provider,
        approval_callback=lambda gate, question: gate != "GATE_1_TEST_CASES",
    )
    engine.run_smoke_test = lambda request_id: _fake_smoke(request_id, temp_root)

    first_state = engine.start("Test OrangeHRM login")
    agent_ids = engine.config["librechat_agents"]
    assert first_state["status"] == "waiting_approval"
    assert [agent_id for agent_id, _ in provider.calls] == [agent_ids["MODEL_05"]] * 3
    assert first_state["stage_statuses"]["MODEL_01"] == "completed"
    assert "MODEL_02" not in first_state["stage_statuses"]

    # Now approve everything and resume from saved state
    provider_resume = FakeProvider()
    resumed_engine = QAOrchestrator(
        temp_root,
        provider=provider_resume,
        approval_callback=lambda gate, question: True,
    )
    resumed_engine.run_smoke_test = lambda request_id: _fake_smoke(request_id, temp_root)

    resumed_state = resumed_engine.resume(first_state["request_id"])
    assert [agent_id for agent_id, _ in provider_resume.calls] == [agent_ids["MODEL_05"]] * 9
    assert resumed_state["model_reads"]["MODEL_01"]["status"] != "BLOCKED"
    assert resumed_state["model_reads"]["MODEL_04"]["status"] != "BLOCKED"


def test_empty_model_output_is_blocked_by_model_05_read_step(tmp_path: Path):
    temp_root = _prepare_temp_root(tmp_path)
    config = json.loads((temp_root / "config" / "agent_config.json").read_text(encoding="utf-8"))
    model_05_id = config["librechat_agents"]["MODEL_05"]
    provider = FakeProvider(responses={model_05_id: ["   "]})
    engine = QAOrchestrator(
        temp_root,
        provider=provider,
        approval_callback=lambda gate, question: True,
    )

    state = engine.start("Test empty output handling")
    assert state["status"] == "blocked"
    assert state["model_reads"]["MODEL_01"]["status"] == "BLOCKED"
    assert "MODEL_02" not in state["stage_statuses"]


def test_no_approval_gate_typo_remains():
    engine_source = (ROOT / "orchestrator" / "engine.py").read_text(encoding="utf-8")
    assert "apapproval_gate" not in engine_source
    assert "approapproval_gate" not in engine_source
