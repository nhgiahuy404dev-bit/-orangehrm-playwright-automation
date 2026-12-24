@echo off
chcp 65001 >nul
echo =======================================================================
echo   SAUCEDEMO 14 TEST CASES - EXPLORATORY & INTELLIGENCE TEST RUNNER
echo =======================================================================
cd /d D:\Workspace\AI_Agents
git fetch origin
git checkout feature/saucedemo-intelligence-14tcs
git pull origin feature/saucedemo-intelligence-14tcs
python auto_chat_bridge.py
pause
