import subprocess
import sys
import os

def run_e2e_tests():
    print("=" * 70)
    print("ORANGEHRM REAL BROWSER PLAYWRIGHT TEST EXECUTION")
    print("Branch: feat/orangehrm-e2e-real-user-workflows")
    print("=" * 70)
    
    os.makedirs("evidence", exist_ok=True)
    
    cmd = [
        sys.executable, "-m", "pytest",
        "suites/test_orangehrm_e2e_full_suite.py",
        "-v", "-s",
        "--junitxml=evidence/results.xml"
    ]
    
    print(f"Executing command: {' '.join(cmd)}")
    log_file_path = os.path.join("evidence", "latest_terminal_log.txt")
    
    with open(log_file_path, "w", encoding="utf-8") as log_file:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            sys.stdout.write(line)
            log_file.write(line)
        proc.wait()

    print("\nExecution finished with exit code:", proc.returncode)
    print(f"Log written to: {log_file_path}")
    return proc.returncode

if __name__ == "__main__":
    exit_code = run_e2e_tests()
    sys.exit(exit_code)
