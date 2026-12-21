import argparse
import sys
from pathlib import Path

from orchestrator.engine import QAOrchestrator


ROOT = Path(__file__).resolve().parent


def _print_state_summary(state: dict) -> None:
    print(f"Request ID: {state['request_id']}")
    print(f"Trạng thái: {state['status']}")
    print(f"Giai đoạn hiện tại: {state['current_stage']}")
    print("\nTrạng thái từng Model:")
    for model_id in ("MODEL_01", "MODEL_02", "MODEL_03", "MODEL_04", "MODEL_05"):
        status = state.get("stage_statuses", {}).get(model_id, "NOT_RUN")
        read_info = state.get("model_reads", {}).get(model_id)
        if model_id == "MODEL_05":
            print(f"- {model_id}: {status}")
        else:
            read_status = read_info["status"] if read_info else "NOT_READ"
            artifact = state.get("artifacts", {}).get(model_id, "")
            print(f"- {model_id}: {status} | MODEL_05 read: {read_status} | artifact: {artifact}")
    print("\nCác bước tiếp theo:")
    for item in state["history"][-1]["pending_steps"] if state["history"] else []:
        print(f"- {item}")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="AI QA Agent System")
    parser.add_argument("--resume", help="Request ID cần tiếp tục chạy qua MODEL_05")
    parser.add_argument("--status", help="Request ID chỉ xem trạng thái đã lưu")
    args = parser.parse_args()

    engine = QAOrchestrator(ROOT)
    if args.status:
        try:
            state = engine.state.load(args.status)
        except FileNotFoundError as exc:
            print(exc)
            return 2
        _print_state_summary(state)
        return 0

    if args.resume:
        try:
            state = engine.resume(args.resume)
        except FileNotFoundError as exc:
            print(exc)
            return 2
        _print_state_summary(state)
        print(f"\nState file: {engine.state.path(state['request_id'])}")
        return 0

    print("MULTI-AGENT QA AUTOMATION SYSTEM (MODEL_05 CONTROLLER)")
    print("Nhập tính năng/URL cần test (Enter để dùng OrangeHRM Login demo):")
    request = input(">> ").strip()
    if not request:
        request = (
            "Phân tích và kiểm thử tính năng Đăng nhập OrangeHRM tại "
            "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login "
            "gồm happy path, sai mật khẩu, để trống form và bảo vệ route."
        )

    state = engine.start(request)
    _print_state_summary(state)
    print(f"\nState file: {engine.state.path(state['request_id'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
