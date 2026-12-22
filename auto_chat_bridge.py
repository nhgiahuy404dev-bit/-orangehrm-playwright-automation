import subprocess
import sys
import os

def run_e2e_tests():
    print("=" * 60)
    print("ORANGEHRM REAL BROWSER PLAYWRIGHT TEST EXECUTION")
    print("Branch: feat/orangehrm-e2e-real-user-workflows")
    print("=" * 60)
    
    cmd = [
        sys.executable, "-m", "pytest",
        "suites/test_orangehrm_e2e_full_suite.py",
        "-v", "-s",
        "--junitxml=evidence/results_perf.xml"
    ]
    
    os.makedirs("evidence", exist_ok=True)
    log_path = os.path.join("evidence", "latest_terminal_log.txt")
    run_log_path = os.path.join("evidence", "run_result.log")
    
    with open(log_path, "w", encoding="utf-8") as log_file, open(run_log_path, "w", encoding="utf-8") as run_log:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            sys.stdout.write(line)
            log_file.write(line)
            run_log.write(line)
        proc.wait()

    print("\nExecution finished with exit code:", proc.returncode)
    
    evidence_files = [f for f in os.listdir("evidence") if f.endswith(".png")]
    print(f"\n[INFO] Found {len(evidence_files)} screenshot evidence files in evidence/")
    for ef in sorted(evidence_files):
        print(f"  - {ef}")
        
    return proc.returncode

if __name__ == "__main__":
    exit(run_e2e_tests())
