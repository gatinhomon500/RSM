; Inno Setup 6 (https://jrsoftware.org/isinfo.php)
; Rode  build_windows.bat  primeiro; depois abra este arquivo no Inno Setup e clique em Compile.
; Resultado: instalador\RSM_Setup.exe
#define AppNome "Gerador RSM"
#define AppVersao "1.0.0"

[Setup]
AppId={{1520BF76-04B7-441F-9B45-3C9CD71CF1B2}
AppName={#AppNome}
AppVersion={#AppVersao}
AppPublisher=Francisquini
DefaultDirName={autopf}\{#AppNome}
DefaultGroupName={#AppNome}
DisableProgramGroupPage=yes
; Instala só para o usuário atual: não pede senha de administrador.
PrivilegesRequired=lowest
OutputDir=instalador
OutputBaseFilename=RSM_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName={#AppNome}

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar um atalho na área de trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "dist\RSM\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\{#AppNome}"; Filename: "{app}\RSM.exe"
Name: "{autodesktop}\{#AppNome}"; Filename: "{app}\RSM.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\RSM.exe"; Description: "Abrir o {#AppNome} agora"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
; Remove também o log criado pelo programa.
Type: filesandordirs; Name: "{localappdata}\GeradorRSM"
