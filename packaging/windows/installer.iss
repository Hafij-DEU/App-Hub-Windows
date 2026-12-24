; Inno Setup script: turns "dist\App Hub\" into AppHubSetup-<version>.exe
;   ISCC.exe /DAppVersion=1.0.0 packaging\windows\installer.iss
; Installs for all users to Program Files: App Hub's administrator helper must not live in a
; folder that programs without administrator rights can change.

#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{3E8B5C21-7A4D-4F0E-B6C9-2D1A8F5E7B43}
AppName=Reefora Hub
AppVersion={#AppVersion}
AppVerName=Reefora Hub {#AppVersion}
UninstallDisplayName=Reefora Hub
AppPublisher=Md Hafijur Rahman
AppPublisherURL=https://github.com/Hafij-DEU/App-Hub-Windows
AppCopyright=© 2026 Md Hafijur Rahman
DefaultDirName={autopf}\App Hub
DefaultGroupName=App Hub
DisableProgramGroupPage=yes
PrivilegesRequired=admin
OutputDir=..\..\dist
OutputBaseFilename=AppHubSetup-{#AppVersion}
SetupIconFile=..\..\data\app-hub.ico
UninstallDisplayIcon={app}\AppHub.exe
Compression=lzma2/max
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern
MinVersion=10.0.17763
; App Hub is closed by PrepareToInstall below: GTK windows do not answer Restart Manager's request,
; so Setup would give up (exit code 5) when App Hub is open.
CloseApplications=no
RestartApplications=no

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Shortcuts:"; Flags: unchecked

; Shortcuts of the versions named App Hub: the renamed ones below replace them.
[InstallDelete]
Type: files; Name: "{group}\App Hub.lnk"
Type: files; Name: "{group}\App Hub Updates.lnk"
Type: files; Name: "{autodesktop}\App Hub.lnk"

[Files]
Source: "..\..\dist\App Hub\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\Reefora Hub"; Filename: "{app}\AppHub.exe"
Name: "{group}\Reefora Hub Updates"; Filename: "{app}\AppHub.exe"; Parameters: "--page updates"
Name: "{autodesktop}\Reefora Hub"; Filename: "{app}\AppHub.exe"; Tasks: desktopicon

; The update check at sign-in, the name and icon of its notification, and the link behind it.
[Registry]
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "Reefora Hub"; ValueData: """{app}\AppHub.exe"" --login-check"; Flags: uninsdeletevalue
Root: HKLM; Subkey: "Software\Classes\AppUserModelId\Reefora.Hub"; ValueType: string; ValueName: "DisplayName"; ValueData: "Reefora Hub"; Flags: uninsdeletekey
Root: HKLM; Subkey: "Software\Classes\AppUserModelId\Reefora.Hub"; ValueType: string; ValueName: "IconUri"; ValueData: "{app}\_internal\icons\app-hub.png"
Root: HKLM; Subkey: "Software\Classes\reefora-hub"; ValueType: string; ValueData: "URL:Reefora Hub"; Flags: uninsdeletekey
Root: HKLM; Subkey: "Software\Classes\reefora-hub"; ValueType: string; ValueName: "URL Protocol"; ValueData: ""
Root: HKLM; Subkey: "Software\Classes\reefora-hub\shell\open\command"; ValueType: string; ValueData: """{app}\AppHub.exe"" --page updates"

[Run]
Filename: "{app}\AppHub.exe"; Description: "Start Reefora Hub"; Flags: nowait postinstall skipifsilent
; App Hub updating itself passes /RELAUNCH, so it opens again after a silent update.
Filename: "{app}\AppHub.exe"; Flags: nowait runasoriginaluser; Check: ShouldRelaunch

[UninstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  rc: Integer;
begin
  { Ask App Hub to close (like clicking its close button), then end it if it is still open. }
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/IM AppHub.exe', '', SW_HIDE, ewWaitUntilTerminated, rc);
  Sleep(3000);
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/IM AppHub.exe /F', '', SW_HIDE, ewWaitUntilTerminated, rc);
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/IM app-hub.exe /F', '', SW_HIDE, ewWaitUntilTerminated, rc);
  Result := '';
end;

function ShouldRelaunch: Boolean;
var
  i: Integer;
begin
  Result := False;
  for i := 1 to ParamCount do
    if CompareText(ParamStr(i), '/RELAUNCH') = 0 then
      Result := True;
end;
