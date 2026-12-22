; Inno Setup installer definition
[Setup]
AppId={{A8D39C5E-82F4-4F80-9DA7-MLGPT0000001}
AppName=mlGPT
AppVersion=1.0.0
AppPublisher=mlGPT
DefaultDirName={autopf}\mlGPT
DefaultGroupName=mlGPT
OutputDir=installer
OutputBaseFilename=mlGPT-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\mlGPT.exe

[Files]
Source: "dist\mlGPT.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\mlGPT"; Filename: "{app}\mlGPT.exe"
Name: "{autodesktop}\mlGPT"; Filename: "{app}\mlGPT.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"; GroupDescription: "Дополнительные задачи:"

[Run]
Filename: "{app}\mlGPT.exe"; Description: "Запустить mlGPT"; Flags: postinstall nowait skipifsilent
