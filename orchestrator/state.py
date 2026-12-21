import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class WorkflowState:
    def __init__(self, root: Path):
        self.root = root
        self.state_dir = root / "workspace" / "workflow_state"
        self.state_dir.mkdir(parents=True, exist_ok=True)

    def ensure_schema(self, state: dict[str, Any]) -> dict[str, Any]:
        state.setdefault("history", [])
        state.setdefault("outputs", {})
        state.setdefault("approvals", {})
        state.setdefault("errors", [])
        state.setdefault("model_reads", {})
        state.setdefault("artifacts", {})
        state.setdefault("stage_statuses", {})
        state.setdefault("metadata", {})
        return state

    def create(self, request: str) -> dict[str, Any]:
        now = _utc_now()
        request_id = f"REQ-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
        state = {
            "request_id": request_id,
            "request": request,
            "status": "running",
            "current_stage": "MODEL_01",
            "created_at": now,
            "updated_at": now,
            "history": [],
            "outputs": {},
            "approvals": {},
            "errors": [],
            "model_reads": {},
            "artifacts": {},
            "stage_statuses": {},
            "metadata": {},
        }
        self.save(state)
        return state

    def path(self, request_id: str) -> Path:
        return self.state_dir / f"{request_id}.json"

    def save(self, state: dict[str, Any]) -> Path:
        self.ensure_schema(state)
        state["updated_at"] = _utc_now()
        path = self.path(state["request_id"])
        temporary = path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(state, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        os.replace(temporary, path)
        return path

    def load(self, request_id: str) -> dict[str, Any]:
        path = self.path(request_id)
        if not path.exists():
            raise FileNotFoundError(f"Không tìm thấy workflow: {request_id}")
        data = json.loads(path.read_text(encoding="utf-8"))
        return self.ensure_schema(data)

    def list_recent(self, limit: int = 10) -> list[dict[str, Any]]:
        paths = sorted(self.state_dir.glob("REQ-*.json"), reverse=True)
        return [
            self.ensure_schema(json.loads(path.read_text(encoding="utf-8")))
            for path in paths[:limit]
        ]

    def record(
        self,
        state: dict[str, Any],
        model: str,
        stage: str,
        status: str,
        output: str,
        completed_steps: list[str],
        pending_steps: list[str],
        errors: list[str] | None = None,
    ) -> None:
        self.ensure_schema(state)
        state["history"].append(
            {
                "model": model,
                "stage": stage,
                "status": status,
                "output": output,
                "completed_steps": completed_steps,
                "pending_steps": pending_steps,
                "errors": errors or [],
                "timestamp": _utc_now(),
            }
        )
        state["outputs"][stage] = output
        state["stage_statuses"][stage] = status
        state["current_stage"] = stage
        if errors:
            state["errors"].extend(errors)
        self.save(state)

    def record_read(
        self,
        state: dict[str, Any],
        source_model: str,
        read_status: str,
        artifact_path: str,
        read_chars: int,
        checks: dict[str, Any],
        audit_output: str,
        audit_artifact_path: str = "",
        errors: list[str] | None = None,
    ) -> None:
        self.ensure_schema(state)
        timestamp = _utc_now()
        entry = {
            "controller": "MODEL_05",
            "source_model": source_model,
            "status": read_status,
            "artifact_path": artifact_path,
            "audit_artifact_path": audit_artifact_path,
            "read_chars": read_chars,
            "checks": checks,
            "audit_output": audit_output,
            "errors": errors or [],
            "timestamp": timestamp,
        }
        state["model_reads"][source_model] = entry
        state["history"].append(
            {
                "model": "MODEL_05",
                "stage": f"READ_{source_model}",
                "status": read_status.lower(),
                "output": audit_output,
                "completed_steps": [
                    f"Đọc artifact của {source_model}",
                    f"Kiểm tra cấu trúc & bằng chứng {source_model}",
                ],
                "pending_steps": [] if read_status != "BLOCKED" else [f"Khắc phục lỗi {source_model}"],
                "errors": errors or [],
                "timestamp": timestamp,
            }
        )
        if errors:
            state["errors"].extend(errors)
        self.save(state)

    def record_artifact(self, state: dict[str, Any], key: str, path: str) -> None:
        self.ensure_schema(state)
        state["artifacts"][key] = path
        self.save(state)
