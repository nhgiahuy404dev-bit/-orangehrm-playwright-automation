import json
from pathlib import Path

from orchestrator.agent_definitions import load_agent_definitions
from orchestrator.state import WorkflowState
from orchestrator.git_manager import GitManager


ROOT = Path(__file__).resolve().parents[1]


def test_agent_mapping_is_complete():
    definitions = load_agent_definitions(ROOT)
    assert set(definitions) == {
        "MODEL_01",
        "MODEL_02",
        "MODEL_03",
        "MODEL_04",
        "MODEL_05",
    }
    for model_id, definition in definitions.items():
        assert definition.librechat_agent_id.startswith("agent_")
        assert definition.instruction_file.exists()
        assert definition.prompt_file.exists()


def test_configuration_json_is_valid():
    for name in ("agent_config.json", "environment.json", "approval_gate.json"):
        json.loads((ROOT / "config" / name).read_text(encoding="utf-8"))


def test_model_03_is_linked_to_real_project_files():
    config = json.loads(
        (ROOT / "config" / "agent_config.json").read_text(encoding="utf-8")
    )["model_03_project"]
    for relative_path in (
        config["test_plan"],
        *config["source_files"],
        *config["test_files"],
    ):
        assert (ROOT / relative_path).is_file(), relative_path


def test_workflow_state_round_trip(tmp_path):
    state_store = WorkflowState(tmp_path)
    state = state_store.create("Safe verification request")
    state_store.record(
        state,
        "MODEL_01",
        "MODEL_01",
        "completed",
        "result",
        ["analyzed"],
        ["approval"],
    )
    loaded = state_store.load(state["request_id"])
    assert loaded["request"] == "Safe verification request"
    assert loaded["outputs"]["MODEL_01"] == "result"
    assert loaded["history"][0]["model"] == "MODEL_01"


def test_git_guard_detects_no_repository(tmp_path):
    git_non_repo = GitManager(tmp_path)
    assert git_non_repo.is_repository() is False
    assert isinstance(GitManager(ROOT).is_repository(), bool)
