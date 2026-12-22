@echo off
echo ========================================================
echo Running OrangeHRM Real Browser E2E Tests (15 Test Cases)
echo ========================================================
git pull origin feat/orangehrm-e2e-real-user-workflows
python auto_chat_bridge.py
pause
