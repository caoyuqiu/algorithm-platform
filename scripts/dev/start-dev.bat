@echo off
chcp 65001 >nul
title AlgoJudge - 启动开发服务
node "%~dp0dev.mjs" start
echo.
pause
