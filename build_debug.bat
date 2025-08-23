@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Professional\VC\Auxiliary\Build\vcvars64.bat"
set "QTPATH=C:\Users\User\Documents\GitHub\Libraries\win64\Qt-5.15.17"
set "TDESKTOP_API_ID=17349"
set "TDESKTOP_API_HASH=344583e45741c457fe1862106095a5eb"

if not exist "%~dp0out\CMakeCache.txt" (
  "C:\Program Files\Microsoft Visual Studio\2022\Professional\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe" ^
    -S "%~dp0" -B "%~dp0out" -G "Visual Studio 17 2022" -A x64 ^
    -D DESKTOP_APP_QT_MAJOR_VERSION=5 ^
    -D CMAKE_PREFIX_PATH="%QTPATH%" ^
    -D TDESKTOP_API_ID=%TDESKTOP_API_ID% ^
    -D TDESKTOP_API_HASH=%TDESKTOP_API_HASH%
)

"C:\Program Files\Microsoft Visual Studio\2022\Professional\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe" --build "%~dp0out" --config Debug --target Telegram --parallel
