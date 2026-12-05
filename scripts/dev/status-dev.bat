@echo off
chcp 65001 >nul
title AlgoJudge - 查看服务状态
node "%~dp0dev.mjs" status
echo.
pause
