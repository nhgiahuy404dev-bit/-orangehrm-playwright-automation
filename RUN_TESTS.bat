@echo off
echo ========================================================
echo PULLING LATEST TEST CODE & RUNNING PLAYWRIGHT TESTS
echo ========================================================
git checkout feat/orangehrm-e2e-real-user-workflows
git pull origin feat/orangehrm-e2e-real-user-workflows
python auto_chat_bridge.py
pause
