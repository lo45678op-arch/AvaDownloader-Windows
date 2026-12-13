; Inno Setup script for AvaDownloader Windows v2.0
[Setup]
AppId={{8F7B2D3E-4C19-4A7A-B102-9E4A11C7D201}
AppName=آوا دانلودر
AppVersion=2.0.0
AppPublisher=AvaDownloader
DefaultDirName={localappdata}\Programs\AvaDownloader
DefaultGroupName=آوا دانلودر
PrivilegesRequired=lowest
OutputDir=output
OutputBaseFilename=AvaDownloader-Setup
SetupIconFile=ava_icon.ico
UninstallDisplayIcon={app}\AvaDownloader.exe
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "ساخت میان‌بُر «آوا دانلودر» روی دسکتاپ (Desktop)"; GroupDescription: "آیکون‌ها:"

[Files]
Source: "dist\AvaDownloader\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\آوا دانلودر"; Filename: "{app}\AvaDownloader.exe"; IconFilename: "{app}\ava_icon.ico"
Name: "{userdesktop}\آوا دانلودر"; Filename: "{app}\AvaDownloader.exe"; IconFilename: "{app}\ava_icon.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\AvaDownloader.exe"; Description: "اجرای آوا دانلودر بلافاصله پس از نصب"; Flags: nowait postinstall skipifsilent
