; Inno Setup: Setup für Kornverteilung aus dist\Kornverteilung (PyInstaller).
; Wird von installer\build.py aufgerufen:  ISCC /DAppVersion=x.y.z kornverteilung.iss

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#ifndef AppFileVersion
  #define AppFileVersion AppVersion
#endif
#define AppName "Kornverteilung"
#define AppExe "Kornverteilung.exe"
#define ProgId "Kornverteilung.Projekt"

[Setup]
AppId={{6C1B7E52-3F0A-4B8E-9D5C-2A7F41E0C9B3}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
VersionInfoVersion={#AppFileVersion}
VersionInfoProductName={#AppName}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
; ohne Administratorrechte für den eigenen Benutzer; wer Rechte hat, kann im Dialog "für alle" wählen
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ChangesAssociations=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=Kornverteilung-Setup-{#AppVersion}
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
; Protokoll in %TEMP%\Setup Log <Datum> #nnn.txt (auch beim stillen Update aus der App)
SetupLogging=yes

[Languages]
Name: "german"; MessagesFile: "compiler:Languages\German.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
german.AssocTask=.korn-Projektdateien mit {#AppName} öffnen
english.AssocTask=Open .korn project files with {#AppName}
german.FileTypeName=Kornverteilung-Projekt
english.FileTypeName=Grain size distribution project

[Tasks]
Name: "assoc"; Description: "{cm:AssocTask}"
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\Kornverteilung\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Registry]
; HKA = HKCU bei Installation für den eigenen Benutzer, HKLM bei Installation für alle
Root: HKA; Subkey: "Software\Classes\.korn"; ValueType: string; ValueName: ""; ValueData: "{#ProgId}"; Flags: uninsdeletevalue uninsdeletekeyifempty; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\.korn\OpenWithProgids"; ValueType: string; ValueName: "{#ProgId}"; ValueData: ""; Flags: uninsdeletevalue uninsdeletekeyifempty; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\{#ProgId}"; ValueType: string; ValueName: ""; ValueData: "{cm:FileTypeName}"; Flags: uninsdeletekey; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\{#ProgId}\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\{#AppExe},0"; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\{#ProgId}\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#AppExe}"" ""%1"""; Tasks: assoc
Root: HKA; Subkey: "Software\Classes\Applications\{#AppExe}"; ValueType: string; ValueName: "FriendlyAppName"; ValueData: "{#AppName}"; Flags: uninsdeletekey
Root: HKA; Subkey: "Software\Classes\Applications\{#AppExe}\SupportedTypes"; ValueType: string; ValueName: ".korn"; ValueData: ""

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent
; Update aus der App (Setup mit /SILENT /UPDATE=1): App danach wieder starten
Filename: "{app}\{#AppExe}"; Flags: nowait runasoriginaluser; Check: IsAppUpdate

[Code]
function IsAppUpdate: Boolean;
begin
  Result := ExpandConstant('{param:UPDATE|0}') = '1';
end;

{ Der MCP-Server (Kornverteilung-MCP.exe) läuft ohne Fenster, gestartet von KI-Clients wie Claude.
  Der Restart Manager (/CLOSEAPPLICATIONS) kann ihn nicht schließen, seine DLLs in _internal\
  bleiben gesperrt, und mit /SUPPRESSMSGBOXES bricht das stille Update dann ab. Deshalb beenden;
  der KI-Client startet ihn beim nächsten Aufruf neu (in Claude Code: /mcp, reconnect). }
procedure StopMcpServer;
var
  ResultCode: Integer;
begin
  if Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM Kornverteilung-MCP.exe', '', SW_HIDE,
          ewWaitUntilTerminated, ResultCode) then
  begin
    Log(Format('taskkill Kornverteilung-MCP.exe: Exitcode %d (128 = lief nicht)', [ResultCode]));
    if ResultCode = 0 then
      Sleep(1000);   { Windows gibt die Dateisperren kurz nach Prozessende frei }
  end
  else
    Log('taskkill konnte nicht gestartet werden: ' + SysErrorMessage(ResultCode));
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  StopMcpServer;
  Result := '';
end;

function InitializeUninstall: Boolean;
begin
  StopMcpServer;
  Result := True;
end;
