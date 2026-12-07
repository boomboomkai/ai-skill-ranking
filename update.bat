@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [1/2] 更新星數...
python scripts\update_stars.py || goto :err
echo [2/2] 產生排行榜...
python scripts\build.py || goto :err
echo 完成！
pause
exit /b 0
:err
echo 發生錯誤，請看上方訊息。
pause
exit /b 1
