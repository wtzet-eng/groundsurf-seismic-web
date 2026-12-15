Unicode true
!include "MUI2.nsh"
!include "x64.nsh"
Name "GroundSurf Seismic 2.10 RC3"
OutFile "${OUTPUT}"
InstallDir "$LOCALAPPDATA\GroundSurf\Seismic Desktop"
RequestExecutionLevel user
SetCompressor zlib
VIProductVersion "2.10.0.3"
VIAddVersionKey "ProductName" "GroundSurf Seismic"
VIAddVersionKey "FileDescription" "Offline seismic processing evaluation"
VIAddVersionKey "CompanyName" "GroundSurf"
VIAddVersionKey "FileVersion" "2.10 RC3"
VIAddVersionKey "LegalCopyright" "GroundSurf"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "This evaluation requires Windows x64."
    Abort
  ${EndIf}
  IfFileExists "$INSTDIR\*.*" 0 done
  IfFileExists "$INSTDIR\GroundSurf-Seismic.marker" done
  MessageBox MB_ICONSTOP "The target folder is not a recognised GroundSurf Seismic installation."
  Abort
  done:
FunctionEnd
Section "GroundSurf Seismic" Core
  SetShellVarContext current
  SetOutPath "$INSTDIR"
  File /r "${STAGE}/*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\GroundSurf Seismic"
  CreateShortCut "$SMPROGRAMS\GroundSurf Seismic\GroundSurf Seismic.lnk" "$INSTDIR\python\python.exe" '-I -X utf8 "$INSTDIR\launcher.py"'
  CreateShortCut "$SMPROGRAMS\GroundSurf Seismic\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\GroundSurfSeismic" "DisplayName" "GroundSurf Seismic 2.10 RC3"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\GroundSurfSeismic" "UninstallString" '$\"$INSTDIR\Uninstall.exe$\"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\GroundSurfSeismic" "Publisher" "GroundSurf"
SectionEnd
Section "Uninstall"
  SetShellVarContext current
  Delete "$SMPROGRAMS\GroundSurf Seismic\GroundSurf Seismic.lnk"
  Delete "$SMPROGRAMS\GroundSurf Seismic\Uninstall.lnk"
  RMDir "$SMPROGRAMS\GroundSurf Seismic"
  !include "${UNINSTALL_LIST}"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\GroundSurfSeismic"
SectionEnd
