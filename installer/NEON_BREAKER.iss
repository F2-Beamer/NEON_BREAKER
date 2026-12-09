; Inno-Setup-Skript fuer NEON BREAKER. Bauen mit .\build_installer.ps1 (setzt AppVersion).

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#define AppName "NEON BREAKER"
#define AppExe "NEON_BREAKER.exe"

[Setup]
; Die AppId darf sich nie aendern: daran erkennt Windows Updates und die Deinstallation.
AppId={{113E22BE-7213-42F0-B585-39D7D8B55711}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=F2-Beamer
AppPublisherURL=https://github.com/F2-Beamer/NEON_BREAKER
AppSupportURL=https://github.com/F2-Beamer/NEON_BREAKER/issues
VersionInfoVersion={#AppVersion}
; Installation nur fuer den aktuellen Benutzer: keine Admin-Rechte noetig und der
; Programmordner bleibt beschreibbar (highscore.json und options.json liegen neben der exe).
PrivilegesRequired=lowest
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=NEON_BREAKER_Setup_{#AppVersion}
SetupIconFile=..\assets\neon_breaker.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes

[Languages]
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; DestName: "LIESMICH.md"; Flags: ignoreversion
Source: "..\RELEASE_NOTES.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autoprograms}\{#AppName} deinstallieren"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: files; Name: "{app}\selftest_result.txt"
Type: files; Name: "{app}\*.tmp"

[Code]
// Highscores und Optionen gehoeren dem Spieler: beim Deinstallieren nachfragen, statt sie
// stillschweigend zu loeschen. Bei stiller Deinstallation bleiben sie erhalten.
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Dir: String;
begin
  if CurUninstallStep <> usPostUninstall then
    Exit;
  Dir := ExpandConstant('{app}');
  if (FileExists(Dir + '\highscore.json') or FileExists(Dir + '\options.json'))
     and not UninstallSilent then
  begin
    if MsgBox('Sollen auch die Highscores und gespeicherten Optionen gelöscht werden?',
              mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
    begin
      DeleteFile(Dir + '\highscore.json');
      DeleteFile(Dir + '\options.json');
    end;
  end;
  RemoveDir(Dir);  // entfernt den Ordner nur, wenn er leer ist
end;
