; Portable, no registry, optional install dir.
#define MyAppName "Thien Ha Kieu Hung"
#define MyAppVersion "0.1.0"
#define MyAppPublisher "Thien Ha Kieu Hung"
#define MyAppExeName "ThienHaKieuHung.exe"

[Setup]
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\ThienHaKieuHung\Game
DefaultGroupName=Thien Ha Kieu Hung
DisableDirPage=no
PrivilegesRequired=lowest
Uninstallable=no
CreateUninstall=no
ChangesAssociations=no
OutputDir=Output
OutputBaseFilename=ThienHaKieuHung-Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "..\dist\ThienHaKieuHung\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Thien Ha Kieu Hung"; Filename: "{app}\ThienHaKieuHung.exe"
Name: "{userdesktop}\Thien Ha Kieu Hung"; Filename: "{app}\ThienHaKieuHung.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Tạo shortcut Desktop"; GroupDescription: "Shortcut:"