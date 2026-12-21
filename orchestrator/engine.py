import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .agent_definitions import load_agent_definitions
from .git_manager import GitManager
from .provider import LibreChatBrowserProvider
from .state import WorkflowState


class QAOrchestrator:
    DEFAULT_PIPELINE_ORDER = ("MODEL_01", "MODEL_02", "MODEL_03", "MODEL_02_PUBLISH", "MODEL_04")
    DEFAULT_STAGE_GATES = {
        "MODEL_01": (
            "GATE_1_TEST_CASES",
            "Bạn có duyệt bộ Test Case của Model 01 để chuyển sang Model 02 không?",
        ),
        "MODEL_02": (
            "GATE_2_REPOSITORY",
            "Bạn có xác nhận kế hoạch Git của Model 02 để chuyển sang Model 03 (Playwright) không?",
        ),
        "MODEL_03": (
            "GATE_3_TEST_RESULTS",
            "Bạn có xác nhận kết quả Playwright của Model 03 để quay lại Model 02 (Commit, Push & PR) không?",
        ),
        "MODEL_02_PUBLISH": (
            "GATE_4_COMMIT_AND_PR",
            "Bạn có duyệt kết quả Commit, Push và Pull Request của Model 02 để chuyển sang Model 04 (Review & Approval) không?",
        ),
        "MODEL_04": (
            "GATE_6_MERGE",
            "Bạn có ủy quyền merge thay đổi sau review của Model 04 không?",
        ),
    }

    def _base_agent_id(self, stage_id: str) -> str:
        return "MODEL_02" if stage_id == "MODEL_02_PUBLISH" else stage_id

    def __init__(
        self,
        root: Path,
        provider: Any | None = None,
        approval_callback: Callable[[str, str], bool] | None = None,
    ):
        self.root = root
        self.config = json.loads(
            (self.root / "config" / "agent_config.json").read_text(encoding="utf-8")
        )
        self.orch_config = self.config.get("model_05_orchestration", {})
        self.state = WorkflowState(root)
        self.provider = provider if provider is not None else LibreChatBrowserProvider(root)
        self.agents = load_agent_definitions(root)
        self.git = GitManager(root)
        self._approval_callback = approval_callback

    @property
    def pipeline_order(self) -> tuple[str, ...]:
        configured = self.orch_config.get("pipeline_order")
        if configured:
            return tuple(configured)
        return self.DEFAULT_PIPELINE_ORDER

    def _stage_gate(self, model_id: str) -> tuple[str, str]:
        configured = self.orch_config.get("stage_gates", {}).get(model_id)
        if configured:
            return configured["gate"], configured["question"]
        return self.DEFAULT_STAGE_GATES[model_id]

    def _max_prompt_chars(self) -> int:
        return int(self.orch_config.get("max_prompt_chars", 28000))

    def _max_handover_chars(self) -> int:
        return int(self.orch_config.get("max_output_chars_per_model_in_handover", 5000))

    def _truncate(self, text: str, limit: int) -> str:
        if len(text) <= limit:
            return text
        omitted = len(text) - limit
        return f"{text[:limit]}\n\n[... TRUNCATED {omitted} chars; xem đầy đủ trong artifact file ...]"

    def _resolve_inside_root(self, relative_path: str) -> Path:
        path = (self.root / relative_path).resolve()
        try:
            path.relative_to(self.root.resolve())
        except ValueError as exc:
            raise ValueError(f"Path escapes project root: {relative_path}") from exc
        return path

    def _relative_to_root(self, path: Path) -> str:
        return str(path.resolve().relative_to(self.root.resolve())).replace("\\", "/")

    def _run_artifacts_dir(self, request_id: str) -> Path:
        base_rel = self.orch_config.get("run_artifacts_directory", "workspace/reports/model_runs")
        base_dir = self._resolve_inside_root(base_rel)
        target = (base_dir / request_id).resolve()
        try:
            target.relative_to(self.root.resolve())
        except ValueError as exc:
            raise ValueError(f"Invalid request_id artifact directory: {request_id}") from exc
        target.mkdir(parents=True, exist_ok=True)
        return target

    def _write_stage_artifact(
        self,
        state: dict[str, Any],
        artifact_key: str,
        filename: str,
        content: str,
    ) -> Path:
        artifact_path = self._run_artifacts_dir(state["request_id"]) / filename
        artifact_path.write_text(content, encoding="utf-8")
        self.state.record_artifact(state, artifact_key, self._relative_to_root(artifact_path))
        return artifact_path

    def _read_verified_artifact(self, relative_path: str) -> tuple[bool, str, str]:
        if not relative_path:
            return False, "", "Artifact path is empty."
        try:
            path = self._resolve_inside_root(relative_path)
        except ValueError as exc:
            return False, "", str(exc)
        if not path.is_file():
            return False, "", f"Artifact file not found: {relative_path}"
        content = path.read_text(encoding="utf-8", errors="replace")
        return True, content, ""

    def print_model_status(
        self,
        model_id: str,
        stage: str,
        completed: list[str],
        pending: list[str],
        output: str = "",
        errors: list[str] | None = None,
    ) -> None:
        definition = self.agents[self._base_agent_id(model_id)]
        print(f"\n{'=' * 80}")
        print(f"MODEL: {definition.name} ({model_id})")
        print(f"STAGE: {stage}")
        print(f"Đã hoàn thành: {', '.join(completed) if completed else 'Chưa có'}")
        print(f"Đang chờ: {', '.join(pending) if pending else 'Không có'}")
        print(f"Lỗi/Blocker: {', '.join(errors) if errors else 'Không có'}")
        if output:
            print("\nKẾT QUẢ:")
            print(output[:12000])
        print(f"{'=' * 80}")

    def approval(self, gate_name: str, question: str) -> bool:
        if self._approval_callback is not None:
            return bool(self._approval_callback(gate_name, question))
        print(f"\n[APPROVAL GATE] {gate_name}")
        answer = input(f"{question} (y/n): ").strip().lower()
        return answer in {"y", "yes", "có"}

    def build_prompt(self, model_id: str, request: str, handover: str = "") -> str:
        definition = self.agents[self._base_agent_id(model_id)]
        instruction = definition.instruction_file.read_text(encoding="utf-8")
        prompt_template = definition.prompt_file.read_text(encoding="utf-8")
        max_prompt = self._max_prompt_chars()
        skill_text = "\n\n".join(
            (self.root / skill).read_text(encoding="utf-8")
            for skill in definition.skills
        )
        # Prioritize instruction, prompt template, request, and handover over verbose skill text
        fixed_parts = (
            f"{instruction}\n\n"
            f"{prompt_template}\n\n"
            f"REQUEST:\n{request}\n\n"
            f"HANDOVER:\n"
        )
        if model_id == "MODEL_05" and handover.startswith("MODE: READ_AND_VERIFY"):
            skills_block = f"SKILLS:\n{skill_text}\n\n" if skill_text else ""
            full_prompt = (
                f"{instruction}\n\n"
                f"{prompt_template}\n\n"
                f"{skills_block}"
                f"REQUEST:\n{request}\n\n"
                f"HANDOVER:\n{handover}"
            )
            if len(full_prompt) <= max_prompt:
                return full_prompt
            # Gracefully fit within max_prompt rather than failing the audit
            overhead = len(full_prompt) - len(handover)
            allowed_handover = max(2000, max_prompt - overhead - 128)
            return (
                f"{instruction}\n\n"
                f"{prompt_template}\n\n"
                f"{skills_block}"
                f"REQUEST:\n{request}\n\n"
                f"HANDOVER:\n{self._truncate(handover, allowed_handover)}"
            )

        remaining_for_handover_and_skills = max(1000, max_prompt - len(fixed_parts) - 32)
        handover_budget = int(remaining_for_handover_and_skills * 0.72)
        skill_budget = max(0, remaining_for_handover_and_skills - handover_budget)
        handover_text = self._truncate(handover, handover_budget)
        skills_block = (
            f"SKILLS:\n{self._truncate(skill_text, skill_budget)}\n\n"
            if skill_budget > 0 and skill_text
            else ""
        )
        return (
            f"{instruction}\n\n"
            f"{prompt_template}\n\n"
            f"{skills_block}"
            f"REQUEST:\n{request}\n\n"
            f"HANDOVER:\n{handover_text}"
        )

    def model_03_file_context(self) -> str:
        config = self.config["model_03_project"]
        paths = [config["test_plan"], *config["source_files"]]
        sections = [
            "MODEL 03 LOCAL PROJECT CONTEXT (read-only snapshots from configured files):",
            f"Project root: {self.root}",
            f"Approved pytest files: {', '.join(config['test_files'])}",
        ]
        for relative_path in paths:
            path = self._resolve_inside_root(relative_path)
            if not path.is_file():
                sections.append(f"\n--- {relative_path} ---\n[FILE NOT FOUND]")
                continue
            content = path.read_text(encoding="utf-8")
            sections.append(f"\n--- {relative_path} ---\n{self._truncate(content, 4000)}")
        return "\n".join(sections)

    def run_model(
        self,
        model_id: str,
        request: str,
        handover: str = "",
        state: dict[str, Any] | None = None,
    ) -> str:
        definition = self.agents[self._base_agent_id(model_id)]
        if model_id == "MODEL_03":
            handover = f"{handover}\n\n{self.model_03_file_context()}"

        use_single = bool(self.orch_config.get("use_single_agent_for_all_stages", False))
        target_model_id = (
            self.orch_config.get("single_agent_model_id", "MODEL_05")
            if use_single
            else self._base_agent_id(model_id)
        )
        target_definition = self.agents[target_model_id]

        prompt = self.build_prompt(model_id, request, handover)
        if use_single and target_model_id != model_id:
            prompt = (
                f"[SINGLE-AGENT CONTROLLER MODE: {target_model_id} executing stage {model_id} ({definition.name})]\n"
                f"Follow the {model_id} instructions below strictly for this stage.\n\n"
                f"{prompt}"
            )
        expected_name = self.config.get("librechat_agent_names", {}).get(target_model_id, "")
        try:
            try:
                return self.provider.run_agent(
                    target_definition.librechat_agent_id,
                    prompt,
                    expected_agent_name=expected_name,
                )
            except TypeError:
                return self.provider.run_agent(target_definition.librechat_agent_id, prompt)
        finally:
            conversation_url = getattr(self.provider, "conversation_url", None)
            if state is not None and conversation_url:
                state.setdefault("metadata", {})["bado_conversation_url"] = conversation_url
                self.state.save(state)

    def run_smoke_test(self, request_id: str) -> dict[str, Any]:
        config = self.config["model_03_project"]
        evidence_dir = (self._resolve_inside_root(config["evidence_directory"]) / request_id).resolve()
        report_dir = self._resolve_inside_root(config["report_directory"])
        test_paths = config["test_files"]
        for relative_path in test_paths:
            path = self._resolve_inside_root(relative_path)
            if not path.is_file():
                raise FileNotFoundError(f"Configured Model 03 test file not found: {relative_path}")

        evidence_dir.mkdir(parents=True, exist_ok=True)
        report_dir.mkdir(parents=True, exist_ok=True)
        junit_path = report_dir / f"{request_id}_model03_junit.xml"
        command = [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-ra",
            "--browser",
            "chromium",
            "--headed",
            "--screenshot=only-on-failure",
            "--tracing=retain-on-failure",
            f"--junitxml={junit_path}",
            *test_paths,
        ]
        environment = os.environ.copy()
        environment["QA_EVIDENCE_DIR"] = str(evidence_dir)
        environment["PYTHONUTF8"] = "1"
        started = time.time()
        result = subprocess.run(
            command,
            cwd=self.root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=environment,
            timeout=180,
        )
        run_log = report_dir / f"{request_id}_model03_run.log"
        duration = round(time.time() - started, 2)
        run_log.write_text(
            f"Command: {' '.join(command)}\n"
            f"Exit code: {result.returncode}\n"
            f"Duration seconds: {duration:.2f}\n\n"
            f"{result.stdout}\n{result.stderr}",
            encoding="utf-8",
        )
        report = {
            "request_id": request_id,
            "exit_code": result.returncode,
            "command": command,
            "test_files": test_paths,
            "evidence_directory": str(evidence_dir),
            "junit_xml": str(junit_path),
            "run_log": str(run_log),
            "duration_seconds": duration,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
        report_path = report_dir / f"{request_id}_model03_report.json"
        report["evidence_files"] = [
            str(path) for path in sorted(evidence_dir.glob("*"))
        ]
        report["report_path"] = str(report_path)
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return report

    def _build_stage_handover(self, state: dict[str, Any], model_id: str) -> str:
        limit = self._max_handover_chars()
        outputs = state.get("outputs", {})
        reads = state.get("model_reads", {})
        artifacts = state.get("artifacts", {})

        sections = [
            f"REQUEST_ID: {state['request_id']}",
            f"TARGET_MODEL: {model_id}",
            f"APPROVALS: {json.dumps(state.get('approvals', {}), ensure_ascii=False)}",
        ]
        if model_id == "MODEL_01":
            return "\n".join(sections)

        if model_id == "MODEL_02":
            git_status = self.git.status()
            state["metadata"]["git_status"] = git_status
            self.state.save(state)
            sections.append(f"MODEL_01_ARTIFACT: {artifacts.get('MODEL_01', '')}")
            sections.append(f"MODEL_01_OUTPUT:\n{self._truncate(outputs.get('MODEL_01', ''), limit)}")
            if "MODEL_01" in reads:
                sections.append(
                    f"MODEL_05_READ_AUDIT_01 ({reads['MODEL_01']['status']}):\n"
                    f"{self._truncate(reads['MODEL_01']['audit_output'], 1500)}"
                )
            sections.append(f"TRẠNG THÁI GIT THỰC TẾ:\n{git_status}")
            return "\n\n".join(sections)

        if model_id == "MODEL_03":
            sections.append(f"MODEL_01_ARTIFACT: {artifacts.get('MODEL_01', '')}")
            sections.append(f"MODEL_01_OUTPUT:\n{self._truncate(outputs.get('MODEL_01', ''), limit)}")
            sections.append(f"MODEL_02_ARTIFACT: {artifacts.get('MODEL_02', '')}")
            sections.append(f"MODEL_02_OUTPUT:\n{self._truncate(outputs.get('MODEL_02', ''), 2000)}")
            if "MODEL_02" in reads:
                sections.append(
                    f"MODEL_05_READ_AUDIT_02 ({reads['MODEL_02']['status']}):\n"
                    f"{self._truncate(reads['MODEL_02']['audit_output'], 1200)}"
                )
            return "\n\n".join(sections)

        if model_id == "MODEL_02_PUBLISH":
            git_status = self.git.status()
            state["metadata"]["git_status"] = git_status
            self.state.save(state)
            sections.append(
                "STAGE_ROLE: MODEL_02_PUBLISH — Return to MODEL 02 for Commit, Push & Pull Request preparation/execution after MODEL 03 Playwright results."
            )
            sections.append(f"MODEL_02_INITIAL_PLAN:\n{self._truncate(outputs.get('MODEL_02', ''), 2000)}")
            sections.append(f"MODEL_03_ARTIFACT: {artifacts.get('MODEL_03', '')}")
            sections.append(f"MODEL_03_OUTPUT:\n{self._truncate(outputs.get('MODEL_03', ''), limit)}")
            smoke_meta = state.get("metadata", {}).get("model_03_smoke")
            if smoke_meta:
                sections.append(
                    f"MODEL_03_ACTUAL_SMOKE_SUMMARY:\n{json.dumps(smoke_meta, ensure_ascii=False, indent=2)}"
                )
            sections.append(f"TRẠNG THÁI GIT THỰC TẾ:\n{git_status}")
            return "\n\n".join(sections)

        if model_id == "MODEL_04":
            git_status = state.get("metadata", {}).get("git_status") or self.git.status()
            state["metadata"]["git_status"] = git_status
            self.state.save(state)
            for dep in ("MODEL_01", "MODEL_02", "MODEL_03", "MODEL_02_PUBLISH"):
                dep_limit = 2200 if dep != "MODEL_03" else limit
                sections.append(f"{dep}_ARTIFACT: {artifacts.get(dep, '')}")
                sections.append(f"{dep}_OUTPUT:\n{self._truncate(outputs.get(dep, ''), dep_limit)}")
                if dep in reads:
                    sections.append(
                        f"MODEL_05_READ_AUDIT_{dep} ({reads[dep]['status']}):\n"
                        f"{self._truncate(reads[dep]['audit_output'], 1000)}"
                    )
            smoke_meta = state.get("metadata", {}).get("model_03_smoke")
            if smoke_meta:
                sections.append(
                    f"MODEL_03_ACTUAL_SMOKE_SUMMARY:\n{json.dumps(smoke_meta, ensure_ascii=False, indent=2)}"
                )
            sections.append(f"TRẠNG THÁI GIT THỰC TẾ:\n{git_status}")
            return "\n\n".join(sections)

        return "\n\n".join(sections)

    def read_model_output(self, state: dict[str, Any], model_id: str) -> dict[str, Any]:
        """Explicitly read back a model's saved artifact from disk and validate completeness."""
        artifact_rel = state.get("artifacts", {}).get(model_id, "")
        exists, content, read_error = self._read_verified_artifact(artifact_rel)
        stripped = content.strip()
        required_keywords = self.orch_config.get("required_keywords_by_model", {}).get(model_id, [])
        lowered = stripped.lower()
        matched_keywords = [kw for kw in required_keywords if kw.lower() in lowered]
        missing_keywords = [kw for kw in required_keywords if kw.lower() not in lowered]
        provider_error_detected = any(
            marker in stripped for marker in ("status 402", "Provider response")
        )

        errors: list[str] = []
        warnings: list[str] = []
        if not exists:
            errors.append(read_error)
        elif not stripped:
            errors.append(f"{model_id} output artifact is empty: {artifact_rel}")
        if provider_error_detected:
            errors.append(f"{model_id} response contains provider error marker.")
        if exists and stripped and missing_keywords:
            warnings.append(
                f"{model_id} thiếu từ khóa dự kiến: {', '.join(missing_keywords)}"
            )

        evidence_checks: dict[str, Any] = {}
        if model_id == "MODEL_02":
            git_status = state.get("metadata", {}).get("git_status", "")
            evidence_checks["git_status_present"] = bool(git_status.strip())
            evidence_checks["is_git_repository"] = self.git.is_repository()
            if not evidence_checks["is_git_repository"]:
                warnings.append("Workspace hiện không phải Git repository.")
        elif model_id == "MODEL_03":
            smoke = state.get("metadata", {}).get("model_03_smoke")
            evidence_checks["smoke_executed"] = bool(smoke)
            if smoke:
                evidence_checks["smoke_exit_code"] = smoke.get("exit_code")
                evidence_checks["evidence_file_count"] = len(smoke.get("evidence_files", []))
                if smoke.get("exit_code") != 0:
                    warnings.append(f"Pytest smoke test exit code khác 0: {smoke.get('exit_code')}")
            else:
                warnings.append("Chưa có dữ liệu chạy smoke test thực tế cho Model 03.")

        if errors:
            status = "BLOCKED"
        elif warnings:
            status = "VERIFIED_WITH_WARNINGS"
        else:
            status = "VERIFIED"

        return {
            "source_model": model_id,
            "artifact_path": artifact_rel,
            "exists": exists,
            "read_chars": len(content),
            "content": content,
            "status": status,
            "matched_keywords": matched_keywords,
            "missing_keywords": missing_keywords,
            "provider_error_detected": provider_error_detected,
            "evidence_checks": evidence_checks,
            "warnings": warnings,
            "errors": errors,
        }

    def model_05_read_and_verify(
        self,
        state: dict[str, Any],
        model_id: str,
        request: str,
    ) -> dict[str, Any]:
        """Run MODEL_05 in READ_AND_VERIFY mode over the saved output artifact of MODEL_0N."""
        read_result = self.read_model_output(state, model_id)
        source_definition = self.agents[self._base_agent_id(model_id)]
        source_instruction = source_definition.instruction_file.read_text(encoding="utf-8")
        source_prompt = source_definition.prompt_file.read_text(encoding="utf-8")
        checks = {
            "artifact_exists": read_result["exists"],
            "read_chars": read_result["read_chars"],
            "matched_keywords": read_result["matched_keywords"],
            "missing_keywords": read_result["missing_keywords"],
            "provider_error_detected": read_result["provider_error_detected"],
            "evidence_checks": read_result["evidence_checks"],
            "warnings": read_result["warnings"],
        }
        handover = (
            f"MODE: READ_AND_VERIFY\n"
            f"REQUEST_ID: {state['request_id']}\n"
            f"SOURCE_MODEL: {model_id}\n"
            f"SOURCE_MODEL_NAME: {source_definition.name}\n"
            f"SOURCE_INSTRUCTION_FILE: {self._relative_to_root(source_definition.instruction_file)}\n"
            f"SOURCE_INSTRUCTIONS:\n{source_instruction}\n\n"
            f"SOURCE_PROMPT_FILE: {self._relative_to_root(source_definition.prompt_file)}\n"
            f"SOURCE_PROMPT:\n{source_prompt}\n\n"
            f"ARTIFACT_PATH: {read_result['artifact_path']}\n"
            f"ARTIFACT_CHAR_COUNT: {read_result['read_chars']}\n"
            f"LOCAL_READ_STATUS: {read_result['status']}\n"
            f"LOCAL_CHECKS: {json.dumps(checks, ensure_ascii=False, indent=2)}\n"
            f"LOCAL_ERRORS: {json.dumps(read_result['errors'], ensure_ascii=False)}\n"
            f"PREVIOUS_APPROVALS: {json.dumps(state.get('approvals', {}), ensure_ascii=False)}\n\n"
            f"READ_MODEL_OUTPUT_FULL ({model_id}):\n{read_result['content']}"
        )

        audit_errors = list(read_result["errors"])
        try:
            audit_output = self.run_model("MODEL_05", request, handover, state=state)
            audit_markers = (
                f"REQUEST_ID: {state['request_id']}",
                f"SOURCE_MODEL: {model_id}",
                f"ARTIFACT_PATH: {read_result['artifact_path']}",
                f"ARTIFACT_CHAR_COUNT: {read_result['read_chars']}",
                "READ_COMPLETENESS: FULL",
                "OUTPUT_SUMMARY:",
                "EVIDENCE_AND_CLAIMS:",
                "GAPS_AND_WARNINGS:",
                "AUDIT_DECISION:",
            )
            missing_audit_markers = [
                marker for marker in audit_markers if marker not in audit_output
            ]
            checks["model05_audit_contract_complete"] = not missing_audit_markers
            checks["model05_missing_audit_markers"] = missing_audit_markers
            if missing_audit_markers and read_result["status"] != "BLOCKED":
                checks["warnings"].append(
                    "MODEL_05 audit omitted required full-read fields: "
                    + ", ".join(missing_audit_markers)
                )
                final_read_status = "VERIFIED_WITH_WARNINGS"
            else:
                final_read_status = read_result["status"]
        except Exception as exc:
            audit_errors.append(f"MODEL_05 READ_AND_VERIFY failed for {model_id}: {exc}")
            audit_output = (
                f"[MODEL_05 READ_AND_VERIFY ERROR] Không gọi được Agent MODEL_05 để thẩm định {model_id}: {exc}\n"
                f"Local read check status: {read_result['status']}"
            )
            final_read_status = "BLOCKED"

        audit_path = self._write_stage_artifact(
            state,
            f"READ_{model_id}",
            f"read_{model_id.lower()}_by_model05.md",
            audit_output,
        )
        self.state.record_read(
            state,
            source_model=model_id,
            read_status=final_read_status,
            artifact_path=read_result["artifact_path"],
            read_chars=read_result["read_chars"],
            checks=checks,
            audit_output=audit_output,
            audit_artifact_path=self._relative_to_root(audit_path),
            errors=audit_errors,
        )
        self.print_model_status(
            "MODEL_05",
            f"READ_{model_id}",
            [f"Đọc artifact {read_result['artifact_path']}", f"Thẩm định {model_id}"],
            [] if final_read_status != "BLOCKED" else [f"Khắc phục lỗi tại {model_id}"],
            audit_output,
            audit_errors,
        )
        return state["model_reads"][model_id]

    def run_model_05_final(self, state: dict[str, Any], request: str) -> str:
        """Run MODEL_05 in FINAL_CONSOLIDATION mode covering Models 1..4 and read audits."""
        stage_summary: list[dict[str, Any]] = []
        for model_id in self.pipeline_order:
            read_info = state.get("model_reads", {}).get(model_id)
            stage_summary.append(
                {
                    "model_id": model_id,
                    "stage_status": state.get("stage_statuses", {}).get(model_id, "NOT_RUN"),
                    "artifact_path": state.get("artifacts", {}).get(model_id, ""),
                    "read_audit_status": read_info["status"] if read_info else "NOT_READ",
                    "read_audit_artifact": read_info.get("audit_artifact_path", "") if read_info else "",
                    "read_chars": read_info.get("read_chars", 0) if read_info else 0,
                    "read_warnings": read_info.get("checks", {}).get("warnings", []) if read_info else [],
                    "read_errors": read_info.get("errors", []) if read_info else [],
                    "output_excerpt": self._truncate(state.get("outputs", {}).get(model_id, ""), 900),
                }
            )

        handover = (
            f"MODE: FINAL_CONSOLIDATION\n"
            f"REQUEST_ID: {state['request_id']}\n"
            f"WORKFLOW_STATUS: {state['status']}\n"
            f"CURRENT_STAGE: {state['current_stage']}\n"
            f"APPROVAL_HISTORY: {json.dumps(state.get('approvals', {}), ensure_ascii=False, indent=2)}\n"
            f"ERRORS: {json.dumps(state.get('errors', []), ensure_ascii=False)}\n"
            f"MODEL_STAGES_AND_READ_AUDITS:\n"
            f"{json.dumps(stage_summary, ensure_ascii=False, indent=2)}"
        )
        errors: list[str] = []
        try:
            final_report = self.run_model("MODEL_05", request, handover, state=state)
            record_status = "completed"
        except Exception as exc:
            errors.append(f"MODEL_05 FINAL_CONSOLIDATION failed: {exc}")
            final_report = (
                f"[MODEL_05 FINAL REPORT ERROR] Không gọi được Agent MODEL_05: {exc}\n"
                f"Workflow status: {state['status']}"
            )
            record_status = "blocked"

        final_path = self._write_stage_artifact(
            state,
            "MODEL_05_FINAL",
            "model_05_final_consolidation.md",
            final_report,
        )
        pending = (
            ["Đính kèm repository và authorization Git"]
            if state["status"] == "blocked"
            else ["Chờ user duyệt cổng tiếp theo để --resume"]
            if state["status"] == "waiting_approval"
            else []
        )
        # Preserve overall workflow status while recording Model 05's consolidation output
        saved_workflow_status = state["status"]
        self.state.record(
            state,
            "MODEL_05",
            "MODEL_05",
            record_status,
            final_report,
            ["Đọc toàn bộ audit Model 01..04", f"Lưu {self._relative_to_root(final_path)}"],
            pending,
            errors,
        )
        state["status"] = saved_workflow_status
        self.state.save(state)
        self.print_model_status(
            "MODEL_05",
            "MODEL_05_FINAL",
            ["Đọc toàn bộ audit Model 01..04", "Xuất báo cáo tổng hợp"],
            pending,
            final_report,
            errors,
        )
        return final_report

    def _next_pending_stage(self, state: dict[str, Any]) -> str | None:
        statuses = state.get("stage_statuses", {})
        reads = state.get("model_reads", {})
        approvals = state.get("approvals", {})

        for model_id in self.pipeline_order:
            stage_status = statuses.get(model_id)
            if stage_status != "completed":
                return model_id
            if self.orch_config.get("require_read_step_after_each_model", True):
                read_info = reads.get(model_id)
                if not read_info or read_info.get("status") == "BLOCKED":
                    return f"READ_{model_id}"
            gate_name, _ = self._stage_gate(model_id)
            if not approvals.get(gate_name, {}).get("approved"):
                return f"GATE_{model_id}"
        return None

    def _execute_pipeline(self, state: dict[str, Any]) -> dict[str, Any]:
        request = state["request"]
        provider_started = False
        try:
            self.provider.start()
            provider_started = True
            if not self.provider.ensure_logged_in():
                error = "Chưa đăng nhập Bado AI."
                self.state.record(
                    state,
                    "MODEL_01",
                    "MODEL_01",
                    "blocked",
                    "",
                    ["Tạo Request ID", "Load cấu hình"],
                    ["Đăng nhập"],
                    [error],
                )
                state["status"] = "blocked"
                self.state.save(state)
                return state

            saved_conversation_url = state.get("metadata", {}).get("bado_conversation_url")
            restore_conversation = getattr(self.provider, "restore_conversation", None)
            if saved_conversation_url and callable(restore_conversation):
                restore_conversation(saved_conversation_url)

            state["status"] = "running"
            self.state.save(state)

            for model_id in self.pipeline_order:
                gate_name, gate_question = self._stage_gate(model_id)
                stage_already_done = state.get("stage_statuses", {}).get(model_id) == "completed"
                read_already_done = (
                    model_id in state.get("model_reads", {})
                    and state["model_reads"][model_id].get("status") != "BLOCKED"
                )
                gate_already_approved = state.get("approvals", {}).get(gate_name, {}).get("approved", False)

                if stage_already_done and read_already_done and gate_already_approved:
                    continue

                if not stage_already_done:
                    handover = self._build_stage_handover(state, model_id)
                    stage_errors: list[str] = []
                    try:
                        output = self.run_model(model_id, request, handover, state=state)
                    except Exception as exc:
                        stage_errors.append(str(exc))
                        self.print_model_status(
                            model_id,
                            model_id,
                            ["Load instruction/prompt/skills"],
                            [f"Thực thi {model_id}"],
                            errors=stage_errors,
                        )
                        self.state.record(
                            state,
                            model_id,
                            model_id,
                            "blocked",
                            "",
                            ["Load instruction/prompt/skills"],
                            [f"Khắc phục lỗi {model_id}"],
                            stage_errors,
                        )
                        state["status"] = "blocked"
                        self.state.save(state)
                        if self.orch_config.get("run_final_summary_on_pause_or_block", True):
                            self.run_model_05_final(state, request)
                        return state

                    if model_id == "MODEL_03":
                        smoke = self.run_smoke_test(state["request_id"])
                        state["metadata"]["model_03_smoke"] = {
                            "exit_code": smoke["exit_code"],
                            "duration_seconds": smoke["duration_seconds"],
                            "junit_xml": smoke["junit_xml"],
                            "run_log": smoke["run_log"],
                            "report_path": smoke["report_path"],
                            "evidence_directory": smoke["evidence_directory"],
                            "evidence_files": smoke["evidence_files"],
                        }
                        self.state.save(state)
                        evidence = json.dumps(smoke, ensure_ascii=False, indent=2)
                        output = f"{output}\n\nKẾT QUẢ SMOKE TEST THỰC TẾ:\n{evidence}"
                        if smoke["exit_code"] != 0:
                            stage_errors.append("Có test chưa pass")

                    artifact_path = self._write_stage_artifact(
                        state,
                        model_id,
                        f"{model_id.lower()}_output.md",
                        output,
                    )
                    completed_steps = [
                        f"Chạy {model_id}",
                        f"Lưu artifact {self._relative_to_root(artifact_path)}",
                    ]
                    if model_id == "MODEL_03":
                        completed_steps.append("Chạy smoke test Playwright")
                    pending_steps = [
                        f"MODEL_05 đọc và kiểm chứng {model_id}",
                        f"Chờ duyệt {gate_name}",
                    ]
                    self.state.record(
                        state,
                        model_id,
                        model_id,
                        "completed",
                        output,
                        completed_steps,
                        pending_steps,
                        stage_errors,
                    )
                    self.print_model_status(
                        model_id,
                        model_id,
                        completed_steps,
                        pending_steps,
                        output,
                        stage_errors,
                    )

                if self.orch_config.get("require_read_step_after_each_model", True) and not read_already_done:
                    audit = self.model_05_read_and_verify(state, model_id, request)
                    if audit["status"] == "BLOCKED":
                        state["status"] = "blocked"
                        self.state.save(state)
                        if self.orch_config.get("run_final_summary_on_pause_or_block", True):
                            self.run_model_05_final(state, request)
                        return state

                if not gate_already_approved:
                    if not self.approval_gate(state, gate_name, gate_question):
                        state["status"] = "waiting_approval"
                        self.state.save(state)
                        if self.orch_config.get("run_final_summary_on_pause_or_block", True):
                            self.run_model_05_final(state, request)
                        return state

            if not self.git.is_repository():
                merge_error = "Không thực hiện merge: project hiện không phải Git repository."
                state["errors"].append(merge_error)
                state["status"] = "blocked"
                self.state.record(
                    state,
                    "MODEL_04",
                    "MODEL_04_MERGE",
                    "blocked",
                    merge_error,
                    ["Review", "Nhận ủy quyền merge"],
                    ["Khởi tạo cấu hình Git/GitHub"],
                    [merge_error],
                )
            else:
                state["status"] = "completed"
                self.state.save(state)

            self.run_model_05_final(state, request)
            return state
        finally:
            if provider_started:
                self.provider.close()

    def start(self, request: str) -> dict[str, Any]:
        state = self.state.create(request)
        return self._execute_pipeline(state)

    def resume(self, request_id: str) -> dict[str, Any]:
        state = self.state.load(request_id)
        return self._execute_pipeline(state)

    def approval_gate(self, state: dict[str, Any], gate: str, question: str) -> bool:
        approved = self.approval(gate, question)
        state["approvals"][gate] = {
            "approved": approved,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.state.save(state)
        return approved
