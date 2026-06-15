Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

' 获取脚本所在目录
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
startPy = fso.BuildPath(scriptDir, "start.py")
pythonExe = "C:\Users\lenovo\.workbuddy\binaries\python\envs\leads-agent\Scripts\python.exe"

' 静默启动，不显示命令行窗口
WshShell.Run """" & pythonExe & """ """ & startPy & """", 0, False
